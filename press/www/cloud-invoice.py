from urllib.parse import urlparse

import frappe

from press.esafe.access import owned_document

no_cache = 1


def get_context(context):
	document = owned_document("ESAFE Invoice", frappe.form_dict.invoice)
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	team = frappe.get_doc("Team", document.team)
	context.invoice = document
	context.brand = settings.company_name
	context.customer_name = frappe.get_cached_value("User", team.user, "full_name")
	context.customer_email = team.user
	context.bank_details = settings.get(f"bank_{document.currency.lower()}")
	context.gateway_document = (
		document.gateway_invoice_url
		if urlparse(document.gateway_invoice_url or "").scheme == "https"
		else None
	)
	return context
