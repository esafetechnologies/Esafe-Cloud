import frappe

from press.esafe.access import require_enabled, require_staff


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
	if not reason:
		frappe.throw("Enter the reason for retrying access reconciliation")
	document.operation_error = None
	document.operation_started_at = None
	document.save_state()
	document.add_comment("Info", f"Access retry requested by {frappe.session.user}: {reason}")
	from press.esafe.service import enqueue_sync

		enqueue_sync(document.name)
