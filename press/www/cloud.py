import frappe

from press.esafe import __version__
from press.esafe.access import is_staff, require_enabled

no_cache = 1


def get_context(context):
	require_enabled()
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	context.brand = settings.company_name or "ESAFE CLOUD"
	context.signed_in = frappe.session.user != "Guest"
	context.staff = is_staff()
	context.csrf_token = frappe.sessions.get_csrf_token()
	context.release = __version__
	context.terms_url = settings.terms_url or ""
	context.privacy_url = settings.privacy_url or ""
	frappe.db.commit()
	return context
