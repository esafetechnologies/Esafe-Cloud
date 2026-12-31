import frappe
from frappe.rate_limiter import rate_limit

from press.esafe.access import customer_team, owned_document, require_enabled


@frappe.whitelist(allow_guest=True)
def countries():
	require_enabled()
	return frappe.get_all("Country", pluck="name", order_by="name")


@frappe.whitelist(allow_guest=True, methods=["POST"])
def signup(email, agreed_to_terms=False):
	from press.api.account import signup as create_account_request
	from press.esafe.context import operation_flag

	require_enabled()
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	if not settings.terms_url or not settings.privacy_url:
		frappe.throw("Account registration is not open yet")
	with operation_flag("esafe_signup"):
		return create_account_request(email=email, agreed_to_terms=bool(frappe.utils.cint(agreed_to_terms)))


@frappe.whitelist(allow_guest=True, methods=["POST"])
def verify_signup(account_request, otp):
	from press.api.account import verify_otp

	require_enabled()
	request = frappe.get_doc("Account Request", account_request)
	if request.product_trial or request.invited_by:
		frappe.throw("Use the original invitation or product signup link")
	return verify_otp(account_request, otp)


@frappe.whitelist(allow_guest=True, methods=["POST"])
def complete_signup(key, first_name, last_name, password, country):
	from press.api.account import get_account_request_from_key, setup_account
	from press.esafe.context import operation_flag

	require_enabled()
	request = get_account_request_from_key(key)
	if not request or request.product_trial or request.invited_by:
		frappe.throw("Invalid signup request")
	with operation_flag("esafe_signup"):
		setup_account(key, first_name=first_name, last_name=last_name, password=password, country=country)
	return {"redirect_url": "/cloud"}


@frappe.whitelist(allow_guest=True)
def catalog():
	require_enabled()
	products = frappe.get_all(
		"ESAFE App", filters={"published": 1}, fields=["name", "title", "description", "domain"]
	)
	for product in products:
		product.prices = frappe.get_all(
			"ESAFE App Price", filters={"parent": product.name}, fields=["currency", "interval", "amount"]
		)
	return products


@frappe.whitelist()
def account():
	team = customer_team()
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	result = {
		"email": frappe.db.get_value("User", frappe.session.user, "email"),
		"full_name": frappe.db.get_value("User", frappe.session.user, "full_name"),
		"bank_lkr": settings.bank_lkr,
		"bank_usd": settings.bank_usd,
		"support_email": settings.support_email,
		"test_mode": settings.dodo_environment == "Test",
		"card_enabled": bool(settings.enable_card_payments),
		"invoices_due": frappe.db.count("ESAFE Invoice", {"team": team.name, "status": "Unpaid"}),
		"services": frappe.get_all(
			"ESAFE Service",
			filters={"team": team.name},
			fields=[
				"name",
				"app",
				"site",
				"status",
				"currency",
				"interval",
				"ready_at",
				"trial_ends_at",
				"paid_until",
				"extended_until",
				"operation_error",
				"environment",
			],
			order_by="creation desc",
		),
	}
	for service in result["services"]:
		values = [
			frappe.utils.get_datetime(service.get(key))
			for key in ("trial_ends_at", "paid_until", "extended_until")
			if service.get(key)
		]
		service.access_until = max(values) if values else None
	return public_dates(result)


def public_dates(value):
	from datetime import datetime
	from zoneinfo import ZoneInfo

	if isinstance(value, datetime):
		return value.replace(tzinfo=ZoneInfo(frappe.utils.get_system_timezone())).isoformat()
	if isinstance(value, dict):
		return {key: public_dates(item) for key, item in value.items()}
	if isinstance(value, list):
		return [public_dates(item) for item in value]
	return value


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=5, seconds=60 * 60)
def create_site(app, site_name, currency, interval):
	from press.esafe.provisioning import create_service

	return create_service(app, site_name, currency, interval)


@frappe.whitelist()
def invoices(service):
	service = owned_document("ESAFE Service", service)
	return public_dates(
		frappe.get_all(
			"ESAFE Invoice",
			filters={"service": service.name, "team": service.team},
			fields=[
				"name",
				"site",
				"amount",
				"currency",
				"interval",
				"status",
				"due_at",
				"paid_at",
				"period_start",
				"period_end",
				"payment_method",
				"transfer_reference",
			],
			order_by="creation desc",
		)
	)


@frappe.whitelist(methods=["POST"])
def bank_transfer(invoice, reference, note=None):
	from press.esafe.dodo import release_checkout_for_bank

	document = owned_document("ESAFE Invoice", invoice)
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	if not settings.get(f"bank_{document.currency.lower()}"):
		frappe.throw("Bank transfer instructions have not been configured for this currency")
	release_checkout_for_bank(document)
	if document.status == "Paid":
		return {"status": "Paid"}
	document.submit_transfer(reference, note)
	return {"status": document.status}


@frappe.whitelist()
def provisioning_progress(service):
	from press.esafe.progress import service_progress

	return public_dates(service_progress(owned_document("ESAFE Service", service)))


@frappe.whitelist()
def invoice_list(start=0, service=None):
	from press.esafe.portal_data import client_invoices

	return public_dates(client_invoices(start, service))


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
