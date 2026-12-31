import frappe
from frappe.model.document import Document
from frappe.utils import add_days, get_datetime, now_datetime

from press.esafe.periods import money_minor, paid_period


class SiteInvoice(Document):
	def validate(self):
		service = frappe.get_doc("ESAFE Service", self.service)
		if service.environment != "Live":
			frappe.throw("Internal sandbox sites must not receive customer invoices")
		if (self.team, self.site, self.currency, self.interval) != (
			service.team,
			service.site,
			service.currency,
			service.interval,
		):
			frappe.throw("The invoice must match its site's account, currency and billing period")
		previous = self.get_doc_before_save()
		if not previous and self.status != "Unpaid":
			frappe.throw("New invoices must be unpaid")
		if previous and not self.flags.esafe_payment:
			for field in (
				"service",
				"team",
				"site",
				"amount",
				"currency",
				"interval",
				"status",
				"paid_at",
				"period_start",
				"period_end",
				"payment_reference",
				"payment_method",
			):
				if previous.get(field) != self.get(field):
					frappe.throw("Issued invoices can only be changed through payment actions")
		money_minor(self.amount)

	def settle(self, reference, method):
		service = frappe.get_doc("ESAFE Service", self.service).lock()
		frappe.db.get_value(self.doctype, self.name, "name", for_update=True)
		self.reload()
		if not service.ready_at:
			frappe.throw("The site is not ready for billing")
		if self.status == "Paid":
			if self.payment_reference != reference:
				frappe.throw("This invoice already has a different payment; reconcile it before proceeding")
			return
		if self.status not in ("Unpaid", "Transfer Pending") or service.status == "Archived":
			frappe.throw("This invoice cannot be paid")
		self.period_start, self.period_end = paid_period(now_datetime(), service.expiry(), self.interval)
		self.status, self.payment_method = "Paid", method
		self.payment_reference, self.paid_at = reference, now_datetime()
		self.flags.esafe_payment = True
		self.save(ignore_permissions=True)
		service.paid_until = self.period_end
		service.save_state()
		self.add_comment("Info", f"Payment confirmed by {frappe.session.user}: {method}")
		from press.esafe.service import enqueue_sync

		enqueue_sync(service.name)

	def submit_transfer(self, reference, note):
		frappe.get_doc("ESAFE Service", self.service).lock()
		frappe.db.get_value(self.doctype, self.name, "name", for_update=True)
		self.reload()
		if self.status != "Unpaid" or self.checkout_session:
			frappe.throw("This invoice already has a payment in progress")
		if not isinstance(reference, str) or not 3 <= len(reference.strip()) <= 100:
			frappe.throw("Enter your bank transfer reference (3 to 100 characters)")
		self.transfer_reference, self.transfer_note = reference.strip(), str(note or "")[:1000]
		self.status = "Transfer Pending"
		self.flags.esafe_payment = True
		self.save(ignore_permissions=True)
		self.add_comment("Info", "Customer submitted a bank reference; funds are not verified yet.")

	def approve_transfer(self, receipt_reference, reason):
		from press.esafe.access import require_staff

		require_staff()
		if (
			self.status != "Transfer Pending"
			or not isinstance(receipt_reference, str)
			or not 3 <= len(receipt_reference.strip()) <= 100
			or not isinstance(reason, str)
			or not reason.strip()
		):
			frappe.throw("Select a pending transfer and enter the verified bank receipt and approval reason")
		self.settle(f"Bank:{receipt_reference.strip()}", "Bank Transfer")
		self.add_comment("Info", f"Receipt checked by {frappe.session.user}: {reason}")


def ensure_invoice(service):
	if service.environment != "Live":
		return
	expiry = service.expiry()
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	if not expiry or expiry > add_days(now_datetime(), settings.invoice_notice_days or 7):
		return
	if frappe.db.exists(
		"ESAFE Invoice", {"service": service.name, "status": ["in", ["Unpaid", "Transfer Pending"]]}
	):
		return
	product = frappe.get_cached_doc("ESAFE App", service.app)
	price = product.price_for(service.currency, service.interval)
	invoice = frappe.get_doc(
		{
			"doctype": "ESAFE Invoice",
			"service": service.name,
			"team": service.team,
			"site": service.site,
			"amount": price.amount,
			"currency": service.currency,
			"interval": service.interval,
			"due_at": get_datetime(expiry),
			"status": "Unpaid",
			"dodo_product": price.dodo_product,
			"gateway_environment": settings.dodo_environment,
		}
	)
	invoice.insert(ignore_permissions=True)
	frappe.enqueue(
		"press.esafe.invoicing.send_invoice_notification", name=invoice.name, enqueue_after_commit=True
	)


def send_invoice_notification(name):
	invoice = frappe.get_doc("ESAFE Invoice", name)
	frappe.sendmail(
		recipients=[frappe.db.get_value("Team", invoice.team, "user")],
		subject=f"ESAFE CLOUD invoice {invoice.name}",
		message=f"Your site invoice is ready. Sign in to {frappe.utils.get_url('/cloud')} to review and pay.",
	)
