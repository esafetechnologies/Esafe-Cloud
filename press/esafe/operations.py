"""Read-only configuration checks for the ESAFE operations dashboard."""

import frappe
from frappe.utils import now_datetime

from press.esafe.access import require_enabled, require_staff


def configuration_report():
	require_enabled()
	require_staff()
	settings = frappe.get_cached_doc("Press Settings")
	cloud = frappe.get_cached_doc("ESAFE Cloud Settings")
	return {
		"checked_at": now_datetime().isoformat(),
		"scope": "Configuration and recorded state only; remote health is not probed.",
		"checks": [monitor_check(settings), log_check(settings), ai_check(settings), *launch_checks(cloud)],
		"servers": frappe.get_all(
			"Server", fields=["name", "status", "cluster"], order_by="name", limit_page_length=100
		),
		"failed_jobs": frappe.get_all(
			"Agent Job",
			filters={"status": ["in", ["Failure", "Delivery Failure"]]},
			fields=["name", "job_type", "server", "site", "creation"],
			order_by="creation desc",
			limit_page_length=10,
		),
	}


def monitor_check(settings):
	name = settings.monitor_server
	if not name or not frappe.db.exists("Monitor Server", name):
		return issue(
			"Metrics",
			"Missing",
			"Configure and provision a Monitor Server, then link it in Press Settings. Empty charts do not establish zero usage.",
		)
	monitor = frappe.get_doc("Monitor Server", name)
	if not monitor.get_password("grafana_password", raise_exception=False):
		return issue(
			"Metrics",
			"Missing",
			"The Monitor Server has no stored Grafana password. Reconcile it with the deployed service before testing access.",
		)
	return issue(
		"Metrics",
		"Configured",
		f"Monitor {name}: {monitor.status}. Verify scrape targets, exporters and real chart data.",
	)


def log_check(settings):
	name = settings.get("log_server")
	if not name or not frappe.db.exists("Log Server", name):
		return issue(
			"Log insights",
			"Missing",
			"Configure the log backend and collectors before enabling request and slow-query insights.",
		)
	return issue(
		"Log insights",
		"Configured",
		"A log backend is linked. Verify ingestion, retention and authorized queries.",
	)


def ai_check(settings):
	fields = ("troubleshoot_provider", "troubleshoot_base_url", "troubleshoot_model")
	if not all(settings.get(field) for field in fields):
		return issue(
			"AI troubleshooting",
			"Missing",
			"Configure provider, endpoint and model in Press Settings, plus prompts, consent and usage limits in Troubleshoot Settings.",
		)
	if not settings.get_password("troubleshoot_api_key", raise_exception=False):
		return issue(
			"AI troubleshooting", "Missing", "Configure the encrypted Troubleshoot API key in Press Settings."
		)
	return issue(
		"AI troubleshooting",
		"Configured",
		"Model settings exist. Validate prompts, permissions, consent, redaction and usage limits before staff use.",
	)


def issue(component, status, detail):
	return {"component": component, "status": status, "detail": detail}


def launch_checks(settings):
	checks = [
		(
			"Registration policies",
			bool(settings.terms_url and settings.privacy_url),
			"Set approved HTTPS terms and privacy URLs in ESAFE Cloud Settings.",
		),
		(
			"LKR bank transfers",
			bool(settings.bank_lkr),
			"Set the actual LKR bank instructions in ESAFE Cloud Settings.",
		),
		(
			"USD bank transfers",
			bool(settings.bank_usd),
			"Set the actual USD bank instructions in ESAFE Cloud Settings.",
		),
		(
			"Support contact",
			bool(settings.support_email),
			"Set the ESAFE support email in ESAFE Cloud Settings.",
		),
		(
			"Outbound email",
			bool(frappe.db.exists("Email Account", {"enable_outgoing": 1})),
			"Configure and test an outgoing Email Account before opening signup.",
		),
		(
			"Customer app catalog",
			bool(frappe.db.exists("ESAFE App", {"published": 1})),
			"Publish a validated ESAFE app with prices, a prepared bench and required dependencies.",
		),
	]
	result = [
		issue(
			label,
			"Configured" if configured else "Missing",
			"Configuration exists; validate the customer flow." if configured else instruction,
		)
		for label, configured, instruction in checks
	]
	card_status = "Disabled"
	if settings.enable_card_payments:
		card_status = (
			"Live configured"
			if settings.dodo_environment == "Live" and settings.live_payments_approved
			else "Test / approval pending"
		)
	result.append(
		issue(
			"Card payments",
			card_status,
			"Dodo merchant approval, matching one-time products and verified webhook tests are required for live checkout.",
		)
	)
	return result
