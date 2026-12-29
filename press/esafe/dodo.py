from datetime import datetime, timezone
from urllib.parse import urlparse

import frappe
from frappe.utils import now_datetime

from press.esafe.periods import money_minor


def client():
	from dodopayments import DodoPayments

	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	return DodoPayments(
		bearer_token=settings.get_password("dodo_api_key"),
		webhook_key=settings.get_password("dodo_webhook_secret", raise_exception=False),
		environment="test_mode" if settings.dodo_environment == "Test" else "live_mode",
		timeout=15,
		max_retries=0,
	)


def validate_checkout(invoice):
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	if not settings.enable_card_payments:
		frappe.throw("Card payments are not enabled yet")
	if settings.dodo_environment == "Live" and not settings.live_payments_approved:
		frappe.throw("Live payment verification has not been completed")
	if invoice.gateway_environment != settings.dodo_environment:
		frappe.throw("The invoice payment environment differs from the configured gateway")
	if invoice.status != "Unpaid" or not invoice.dodo_product:
		frappe.throw("Card checkout is not available for this invoice")
	if frappe.db.get_value("ESAFE Service", invoice.service, "status") == "Archived":
		frappe.throw("The site has been archived. Contact ESAFE support before paying.")


def create_checkout(invoice):
	frappe.get_doc("ESAFE Service", invoice.service).lock()
	frappe.db.get_value(invoice.doctype, invoice.name, "name", for_update=True)
	invoice.reload()
	validate_checkout(invoice)
	gateway = client()
	if invoice.checkout_session:
		state = gateway.checkout_sessions.retrieve(invoice.checkout_session)
		if state.payment_status == "succeeded":
			return reconcile_existing_payment(invoice, state.payment_id)
		if state.expires_at > datetime.now(timezone.utc):
			return {"url": invoice.checkout_url}
		if state.payment_id and state.payment_status not in ("failed", "cancelled"):
			frappe.throw("A card payment is still pending. Please wait before trying another payment.")
		gateway.checkout_sessions.expire(invoice.checkout_session)
		invoice.checkout_attempt = (invoice.checkout_attempt or 0) + 1
	validate_product(gateway.products.retrieve(invoice.dodo_product).price, invoice)
	user = frappe.get_doc("User", frappe.session.user)
	session = gateway.checkout_sessions.create(
		product_cart=[{"product_id": invoice.dodo_product, "quantity": 1}],
		customer={"email": user.email, "name": user.full_name},
		billing_currency=invoice.currency,
		allowed_payment_method_types=["credit", "debit"],
		feature_flags={"allow_currency_selection": False, "allow_discount_code": False},
		metadata={"esafe_invoice": invoice.name},
		return_url=frappe.utils.get_url("/cloud"),
		idempotency_key=f"esafe-invoice-{invoice.name}-{invoice.checkout_attempt or 0}",
	)
	validate_checkout_url(session.checkout_url)
	frappe.get_doc(
		{
			"doctype": "ESAFE Checkout",
			"session_id": session.session_id,
			"invoice": invoice.name,
			"environment": invoice.gateway_environment,
		}
	).insert(ignore_permissions=True)
	invoice.checkout_session, invoice.checkout_url = session.session_id, session.checkout_url
	invoice.checkout_started_at = now_datetime()
	invoice.save(ignore_permissions=True)
	return {"url": invoice.checkout_url}


def validate_product(price, invoice):
	if price.type != "one_time_price" or price.pay_what_you_want:
		frappe.throw("Configure a fixed-price one-time Dodo product; automatic debit is not supported")
	if price.currency != invoice.currency or price.price != money_minor(invoice.amount):
		frappe.throw("The Dodo product price or currency does not match this invoice")
	if not price.tax_inclusive or price.discount or price.discount_bps or price.purchasing_power_parity:
		frappe.throw("Use tax-inclusive Dodo products without discounts or regional price adjustments")


def validate_checkout_url(url):
	parsed = urlparse(url or "")
	if parsed.scheme != "https" or parsed.hostname not in (
		"checkout.dodopayments.com",
		"test.checkout.dodopayments.com",
	):
		frappe.throw("The gateway returned an unexpected checkout URL")


def receive_webhook():
	from press.esafe.access import require_enabled

	require_enabled()
	event = client().webhooks.unwrap(
		frappe.request.get_data(as_text=True),
		headers={
			key: frappe.get_request_header(key) or ""
			for key in ("webhook-id", "webhook-signature", "webhook-timestamp")
		},
	)
	event_id = frappe.get_request_header("webhook-id")
	if frappe.db.exists("ESAFE Payment Event", event_id):
		return {"received": True}
	payment_id = getattr(event.data, "payment_id", None)
	log = frappe.get_doc(
		{
			"doctype": "ESAFE Payment Event",
			"event_id": event_id,
			"event_type": event.type,
			"payment_id": payment_id,
			"status": "Received",
		}
	).insert(ignore_permissions=True)
	if event.type == "payment.succeeded":
		process_event(log)
	elif event.type in ("payment.failed", "payment.processing"):
		log.status = "Processed"
	else:
		log.status, log.note = "Review Required", "Review this event; no automatic access change was made."
	log.save(ignore_permissions=True)
	return {"received": True}


def process_event(log):
	payment = client().payments.retrieve(log.payment_id)
	invoice_name = frappe.db.get_value("ESAFE Checkout", payment.checkout_session_id, "invoice")
	if not invoice_name:
		frappe.throw("The payment checkout has not been recorded; retry this event")
	log.invoice = invoice_name
	invoice = frappe.get_doc("ESAFE Invoice", invoice_name)
	if frappe.db.get_value("ESAFE Service", invoice.service, "status") == "Archived":
		log.status, log.note = "Review Required", "Payment arrived for an archived site. Review for refund."
		return
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	valid = (
		payment.status == "succeeded"
		and not getattr(payment, "subscription_id", None)
		and not getattr(payment, "subscription_ids", [])
		and payment.currency == invoice.currency
		and payment.total_amount == money_minor(invoice.amount)
		and payment.metadata.get("esafe_invoice") == invoice.name
		and invoice.gateway_environment == settings.dodo_environment
	)
	if not valid:
		log.status, log.note = (
			"Review Required",
			"Payment identity, amount, currency or environment did not match.",
		)
		return
	if invoice.status == "Paid" and invoice.payment_reference != f"Dodo:{payment.payment_id}":
		log.status, log.note = (
			"Review Required",
			"An additional payment arrived for an already-paid invoice. Review for refund.",
		)
		return
	invoice.settle(f"Dodo:{payment.payment_id}", "Card")
	frappe.db.set_value(
		"ESAFE Invoice", invoice.name, "gateway_invoice_url", getattr(payment, "invoice_url", None)
	)
	log.status = "Processed"


def reconcile_existing_payment(invoice, payment_id):
	name = f"reconcile-{payment_id}"
	if frappe.db.exists("ESAFE Payment Event", name):
		log = frappe.get_doc("ESAFE Payment Event", name)
	else:
		log = frappe.get_doc(
			{
				"doctype": "ESAFE Payment Event",
				"event_id": name,
				"event_type": "payment.reconciled",
				"payment_id": payment_id,
			}
		).insert(ignore_permissions=True)
	process_event(log)
	log.save(ignore_permissions=True)
	if log.status != "Processed":
		return {"review_required": True}
	return {"paid": True}


def release_checkout_for_bank(invoice):
	if not invoice.checkout_session:
		return
	frappe.get_doc("ESAFE Service", invoice.service).lock()
	frappe.db.get_value(invoice.doctype, invoice.name, "name", for_update=True)
	invoice.reload()
	state = client().checkout_sessions.expire(invoice.checkout_session)
	if state.payment_status == "succeeded":
		reconcile_existing_payment(invoice, state.payment_id)
		invoice.reload()
		return
	if state.payment_id and state.payment_status not in ("failed", "cancelled"):
		frappe.throw("A card payment is pending. Wait for confirmation before submitting a bank transfer.")
	invoice.checkout_session, invoice.checkout_url = None, None
	invoice.checkout_attempt = (invoice.checkout_attempt or 0) + 1
	invoice.save(ignore_permissions=True)
