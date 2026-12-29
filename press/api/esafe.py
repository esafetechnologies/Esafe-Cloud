import frappe
from frappe.rate_limiter import rate_limit

from press.esafe.access import customer_team, owned_document, require_enabled


@frappe.whitelist(allow_guest=True)
def catalog():
	require_enabled()
	products = frappe.get_all("ESAFE App", filters={"published": 1}, fields=["name", "title", "description"])
	for product in products:
		product.prices = frappe.get_all("ESAFE App Price", filters={"parent": product.name},
			fields=["currency", "interval", "amount"])
	return products


@frappe.whitelist()
def account():
	team = customer_team()
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	return {
		"email": frappe.db.get_value("User", frappe.session.user, "email"),
		"full_name": frappe.db.get_value("User", frappe.session.user, "full_name"),
		"bank_lkr": settings.bank_lkr, "bank_usd": settings.bank_usd,
		"support_email": settings.support_email, "test_mode": settings.dodo_environment == "Test",
		"card_enabled": bool(settings.enable_card_payments),
		"services": frappe.get_all("ESAFE Service", filters={"team": team.name},
			fields=["name", "app", "site", "status", "currency", "interval", "ready_at",
				"trial_ends_at", "paid_until", "extended_until", "operation_error"], order_by="creation desc"),
	}


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=5, seconds=60 * 60)
def create_site(app, site_name, currency, interval):
	from press.esafe.provisioning import create_service

	return create_service(app, site_name, currency, interval)


@frappe.whitelist()
def invoices(service):
	service = owned_document("ESAFE Service", service)
	return frappe.get_all("ESAFE Invoice", filters={"service": service.name, "team": service.team},
		fields=["name", "site", "amount", "currency", "interval", "status", "due_at", "paid_at",
			"period_start", "period_end", "payment_method", "transfer_reference"], order_by="creation desc")


@frappe.whitelist(methods=["POST"])
def bank_transfer(invoice, reference, note=None):
	document = owned_document("ESAFE Invoice", invoice)
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	if not settings.get(f"bank_{document.currency.lower()}"):
		frappe.throw("Bank transfer instructions have not been configured for this currency")
	document.submit_transfer(reference, note)
	return {"status": document.status}


@frappe.whitelist(methods=["POST"])
def checkout(invoice):
	from press.esafe.dodo import create_checkout

	return create_checkout(owned_document("ESAFE Invoice", invoice))


@frappe.whitelist(allow_guest=True, methods=["POST"])
def dodo_webhook():
	from press.esafe.dodo import receive_webhook

	return receive_webhook()


@frappe.whitelist(methods=["POST"])
def update_profile(full_name):
	customer_team()
	if not isinstance(full_name, str) or not 1 <= len(full_name.strip()) <= 100:
		frappe.throw("Enter a name of 1 to 100 characters")
	user = frappe.get_doc("User", frappe.session.user)
	user.first_name, _, user.last_name = full_name.strip().partition(" ")
	user.save(ignore_permissions=True)
	return {"full_name": user.full_name}
