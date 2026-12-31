import frappe
from frappe.model.document import Document
from frappe.utils import add_days, get_datetime, now_datetime

from press.esafe.context import operation_flag
from press.esafe.periods import trial_expiry

RECONCILIATION_ERROR = (
	"Reconciliation failed. Inspect the background job and retry from the staff service page."
)


class CustomerService(Document):
	def validate(self):
		previous = self.get_doc_before_save()
		if previous and not self.flags.esafe_update:
			for field in (
				"team",
				"app",
				"site",
				"currency",
				"interval",
				"ready_at",
				"trial_ends_at",
				"paid_until",
				"extended_until",
				"environment",
				"release_track",
			):
				if previous.get(field) != self.get(field):
					frappe.throw("Use the ESAFE service actions to change billing or access")

	def expiry(self):
		values = [
			get_datetime(value)
			for value in (
				self.trial_ends_at,
				self.paid_until,
				self.extended_until,
			)
			if value
		]
		return max(values) if values else None

	def save_state(self):
		self.flags.esafe_update = True
		self.save(ignore_permissions=True)

	def lock(self):
		frappe.db.get_value(self.doctype, self.name, "name", for_update=True)
		self.reload()
		return self

	def synchronize(self):
		self.lock()
		if not self.site:
			return
		site = frappe.get_doc("Site", self.site)
		if not frappe.db.get_value("Team", self.team, "enabled"):
			self.staff_hold = 1
			if site.status == "Active":
				with operation_flag("esafe_lifecycle"):
					site.suspend(reason="ESAFE account disabled")
					site.save(ignore_permissions=True)
		if site.status == "Archived":
			self.status = "Archived"
			self.save_state()
			return
		if site.status == "Active" and not self.ready_at:
			self.ready_at = now_datetime()
			if self.environment == "Live":
				self.trial_ends_at = trial_expiry(self.ready_at)
			self.save_state()
		if not self.ready_at:
			self.status = "Failed" if site.status == "Broken" else "Creating"
			self.save_state()
			return
		self.reconcile_access(site)
		from press.esafe.invoicing import ensure_invoice

		ensure_invoice(self)

	def reconcile_access(self, site):
		if self.operation_started_at:
			self.observe_operation(
				site, expired=bool(self.staff_hold or not self.expiry() or self.expiry() <= now_datetime())
			)
			if self.operation_started_at or self.operation_error:
				self.save_state()
				return
		if self.staff_hold:
			self.reconcile_hold(site)
			return
		if self.environment in ("Development", "Beta"):
			self.reconcile_sandbox(site)
			return
		expired = not self.expiry() or self.expiry() <= now_datetime()
		if expired and site.status == "Active":
			self.change_site_access(site, pause=True)
		elif not expired and site.status == "Suspended" and self.paused_by_billing:
			self.change_site_access(site, pause=False)
		elif site.status in ("Active", "Suspended"):
			self.observe_operation(site, expired)
		self.save_state()

	def reconcile_hold(self, site):
		if site.status == "Active":
			self.change_site_access(site, pause=True)
		elif site.status == "Suspended" and self.operation_started_at:
			self.observe_operation(site, expired=True)
		self.status = "Staff Hold"
		self.save_state()

	def reconcile_sandbox(self, site):
		if site.status == "Suspended" and self.paused_by_billing:
			self.change_site_access(site, pause=False)
		elif site.status == "Active":
			if self.operation_started_at:
				self.observe_operation(site, expired=False)
			if not self.operation_started_at:
				self.status = "Sandbox"
		else:
			self.status = "Maintenance"
		self.save_state()

	def set_staff_hold(self, hold, reason):
		from press.esafe.access import require_staff

		require_staff()
		self.lock()
		if self.status == "Archived" or not isinstance(reason, str) or not reason.strip():
			frappe.throw("Select a retained service and provide a reason for the staff hold action")
		if self.operation_error:
			frappe.throw("Inspect and retry the failed access operation before changing the hold")
		if not hold and not frappe.db.get_value("Team", self.team, "enabled"):
			frappe.throw("Enable the account before releasing its staff hold")
		self.staff_hold = int(hold)
		self.save_state()
		self.add_comment(
			"Info",
			f"Staff hold {'applied' if hold else 'released'} by {frappe.session.user}: {reason.strip()}",
		)
		enqueue_sync(self.name)

	def change_site_access(self, site, pause):
		if self.operation_error:
			return
		self.operation_started_at = now_datetime()
		self.paused_by_billing = int(pause)
		self.status = "Pausing" if pause else "Resuming"
		with operation_flag("esafe_lifecycle"):
			if pause:
				site.suspend(reason="ESAFE staff hold" if self.staff_hold else "ESAFE billing expiry")
			else:
				site.lift_suspension(reason="ESAFE confirmed entitlement")
			site.save(ignore_permissions=True)

	def has_pending_access_jobs(self):
		return self.operation_started_at and frappe.db.exists(
			"Agent Job",
			{
				"site": self.site,
				"creation": [">=", self.operation_started_at],
				"job_type": ["in", ["Update Site Configuration", "Update Site Status"]],
				"status": ["in", ["Undelivered", "Pending", "Running"]],
			},
		)

	def observe_operation(self, site, expired):
		if self.operation_started_at:
			jobs = frappe.get_all(
				"Agent Job",
				filters={
					"site": self.site,
					"creation": [">=", self.operation_started_at],
					"job_type": ["in", ["Update Site Configuration", "Update Site Status"]],
				},
				fields=["status"],
			)
			if any(job.status in ("Failure", "Delivery Failure", "Cancelled") for job in jobs):
				self.operation_error = "A site access job failed. Staff must inspect and retry."
				return
			if any(job.status in ("Undelivered", "Pending", "Running") for job in jobs):
				return
		paid = self.paid_until and get_datetime(self.paid_until) > now_datetime()
		self.status = "Paused" if expired or site.status == "Suspended" else ("Active" if paid else "Trial")
		self.operation_started_at = None

	def extend_trial(self, days, reason):
		from press.esafe.access import require_staff

		require_staff()
		self.lock()
		if self.environment != "Live":
			frappe.throw("Sandbox sites do not have customer trial or renewal periods")
		if not self.ready_at or self.status == "Archived":
			frappe.throw("Only a ready, retained site can receive an extension")
		if not isinstance(days, int) or isinstance(days, bool) or not 1 <= days <= 365 or not reason:
			frappe.throw("Enter an extension of 1 to 365 days and a reason")
		self.extended_until = add_days(max(self.expiry(), now_datetime()), days)
		self.add_comment("Info", f"Access extended {days} days by {frappe.session.user}: {reason}")
		self.save_state()
		enqueue_sync(self.name)


def enqueue_sync(name):
	frappe.enqueue("press.esafe.service.synchronize_service", name=name, enqueue_after_commit=True)


def synchronize_service(name):
	try:
		frappe.get_doc("ESAFE Service", name).synchronize()
		if frappe.db.get_value("ESAFE Service", name, "operation_error") == RECONCILIATION_ERROR:
			frappe.db.set_value("ESAFE Service", name, "operation_error", None)
	except Exception:
		frappe.db.rollback()
		frappe.db.set_value(
			"ESAFE Service",
			name,
			"operation_error",
			RECONCILIATION_ERROR,
		)
		frappe.db.commit()
		raise


def retry_service_operation(name):
	service = frappe.get_doc("ESAFE Service", name).lock()
	if not service.ready_at or service.status == "Archived":
		frappe.throw("Resolve provisioning issues before retrying access")
	if service.has_pending_access_jobs():
		frappe.throw("An access operation is still running; wait for its result before retrying")
	pause = bool(
		service.staff_hold
		or not frappe.db.get_value("Team", service.team, "enabled")
		or (service.environment == "Live" and (not service.expiry() or service.expiry() <= now_datetime()))
	)
	service.change_site_access(frappe.get_doc("Site", service.site), pause=pause)
	service.save_state()


def site_updated(site, method=None):
	if site.get("esafe_service") and site.status in ("Active", "Suspended", "Broken", "Archived"):
		enqueue_sync(site.esafe_service)


def reconcile_services():
	from press.esafe.access import enabled

	if not enabled():
		return
	for name in frappe.get_all(
		"ESAFE Service",
		filters={"status": ["!=", "Archived"], "operation_error": ["is", "not set"]},
		pluck="name",
	):
		enqueue_sync(name)
