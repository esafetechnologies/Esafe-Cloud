import frappe
from frappe.rate_limiter import rate_limit

from press.esafe.access import require_enabled, require_staff


@frappe.whitelist()
def overview(start=0, search=None):
	from press.esafe.portal_data import search_filters

	require_enabled()
	require_staff()
	start = max(0, frappe.utils.cint(start))
	return {
		"counts": {
			"sites": frappe.db.count("ESAFE Service"),
			"transfers": frappe.db.count("ESAFE Invoice", {"status": "Transfer Pending"}),
			"reviews": frappe.db.count("ESAFE Payment Event", {"status": "Review Required"}),
		},
		"services": frappe.get_all(
			"ESAFE Service",
			fields=[
				"name",
				"site",
				"app",
				"team",
				"status",
				"staff_hold",
				"trial_ends_at",
				"paid_until",
				"operation_error",
				"environment",
				"ready_at",
			],
			order_by="creation desc",
			or_filters=search_filters(search, ["name", "site", "app", "team"]),
			start=start,
			page_length=50,
		),
		"transfers": frappe.get_all(
			"ESAFE Invoice",
			filters={"status": "Transfer Pending"},
			fields=["name", "site", "amount", "currency", "transfer_reference", "transfer_note"],
			order_by="creation",
			page_length=50,
		),
		"payment_reviews": frappe.get_all(
			"ESAFE Payment Event",
			filters={"status": "Review Required"},
			fields=["name", "event_type", "invoice", "note"],
			page_length=50,
		),
	}


@frappe.whitelist(methods=["POST"])
def extend_service(service, days, reason):
	require_enabled()
	require_staff()
	try:
		days = int(days)
	except (ValueError, TypeError):
		frappe.throw("Enter a whole number of days")
	frappe.get_doc("ESAFE Service", service).extend_trial(days, reason)


@frappe.whitelist(methods=["POST"])
def set_service_hold(service, hold, reason):
	require_enabled()
	require_staff()
	if str(hold) not in ("0", "1"):
		frappe.throw("Choose whether to apply or release the hold")
	frappe.get_doc("ESAFE Service", service).set_staff_hold(bool(int(hold)), reason)


@frappe.whitelist(methods=["POST"])
def approve_transfer(invoice, receipt_reference, reason):
	require_enabled()
	require_staff()
	document = frappe.get_doc("ESAFE Invoice", invoice)
	document.approve_transfer(receipt_reference, reason)


@frappe.whitelist(methods=["POST"])
def reject_transfer(invoice, reason):
	require_enabled()
	require_staff()
	document = frappe.get_doc("ESAFE Invoice", invoice)
	frappe.db.get_value(document.doctype, document.name, "name", for_update=True)
	document.reload()
	if document.status != "Transfer Pending" or not reason:
		frappe.throw("Select a pending transfer and provide a rejection reason")
	document.status = "Unpaid"
	document.flags.esafe_payment = True
	document.save(ignore_permissions=True)
	document.add_comment("Info", f"Transfer rejected by {frappe.session.user}: {reason}")


@frappe.whitelist(methods=["POST"])
def retry_access(service, reason):
	require_enabled()
	require_staff()
	document = frappe.get_doc("ESAFE Service", service).lock()
	if not document.ready_at or document.status == "Archived":
		frappe.throw("Resolve provisioning before retrying a retained service")
	if document.has_pending_access_jobs():
		frappe.throw("An access operation is still running; wait for its result before retrying")
	if not reason:
		frappe.throw("Enter the reason for retrying access reconciliation")
	document.operation_error = None
	document.save_state()
	document.add_comment("Info", f"Access retry requested by {frappe.session.user}: {reason}")
	frappe.enqueue(
		"press.esafe.service.retry_service_operation", name=document.name, enqueue_after_commit=True
	)


@frappe.whitelist(methods=["POST"])
def retry_payment(event):
	require_enabled()
	require_staff()
	document = frappe.get_doc("ESAFE Payment Event", event)
	if not document.payment_id or document.status != "Review Required":
		frappe.throw("Select a payment requiring reconciliation")
	from press.esafe.dodo import process_event

	process_event(document)
	document.add_comment("Info", f"Payment reconciliation requested by {frappe.session.user}")
	document.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def create_sandbox(track, site_name):
	from press.esafe.releases import create_sandbox as create

	return create(track, site_name)


@frappe.whitelist()
def infrastructure_status():
	from press.esafe.operations import configuration_report

	return configuration_report()


@frappe.whitelist()
def workspace(section, start=0, search=None):
	from press.api.esafe import public_dates
	from press.esafe.portal_data import staff_workspace

	return public_dates(staff_workspace(section, start, search))


@frappe.whitelist()
def deployment_progress(kind, name):
	from press.api.esafe import public_dates
	from press.esafe.deployment import deployment_progress as progress

	return public_dates(progress(kind, name))


@frappe.whitelist()
def app_source_options(group=None):
	from press.esafe.bench_apps import app_source_options as options

	return options(group)


@frappe.whitelist(methods=["POST"])
def add_bench_app(group, source, reason):
	from press.esafe.bench_apps import add_bench_app as add

	return add(group, source, reason)


@frappe.whitelist()
def server_detail(server):
	from press.esafe.maintenance import server_detail as detail

	return detail(server)


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=20, seconds=60)
def probe_server(server):
	from press.esafe.maintenance import probe_server as probe

	return probe(server)


@frappe.whitelist(methods=["POST"])
def validate_release(track, notes):
	from press.esafe.access import require_admin

	require_enabled()
	require_admin()
	frappe.get_doc("ESAFE Release Track", track).mark_validated(notes)


@frappe.whitelist(methods=["POST"])
def promote_release(beta_track, live_track, reason):
	from press.esafe.releases import promote_release as promote

	return promote(beta_track, live_track, reason)
