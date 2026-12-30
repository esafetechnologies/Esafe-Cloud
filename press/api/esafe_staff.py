import frappe

from press.esafe.access import require_enabled, require_staff


@frappe.whitelist()
def overview(start=0):
	require_enabled()
	require_staff()
	start = max(0, frappe.utils.cint(start))
	return {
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
			],
			order_by="creation desc",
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
	if (
		document.environment != "Live"
		or not document.ready_at
		or document.staff_hold
		or document.status == "Archived"
		or not frappe.db.get_value("Team", document.team, "enabled")
	):
		frappe.throw("Resolve provisioning or staff holds before retrying a live service")
	if not reason:
		frappe.throw("Enter the reason for retrying access reconciliation")
	document.operation_error = None
	document.operation_started_at = None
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
