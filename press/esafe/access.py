import re

import frappe

STAFF_ROLES = {"System Manager", "Press Billing Manager"}
AUTH_METHODS = {
	"login",
	"logout",
	"frappe.auth.get_logged_user",
	"frappe.core.doctype.user.user.reset_password",
	"frappe.core.doctype.user.user.update_password",
	"frappe.core.doctype.user.user.test_password_strength",
	"frappe.www.login.login_via_key",
	"press.api.github.hook",
}


def enabled():
	return bool(frappe.conf.get("esafe_cloud_enabled"))


def is_staff():
	return frappe.session.user == "Administrator" or (
		frappe.session.user != "Guest"
		and frappe.get_cached_value("User", frappe.session.user, "user_type") == "System User"
		and bool(STAFF_ROLES.intersection(frappe.get_roles()))
	)


def require_staff():
	if not can_manage():
		frappe.throw("ESAFE staff access is required", frappe.PermissionError)


def can_manage():
	return is_staff()


def require_admin():
	if frappe.session.user != "Administrator" and "System Manager" not in frappe.get_roles():
		frappe.throw("An administrator must perform this action", frappe.PermissionError)


def require_enabled():
	if not enabled():
		frappe.throw("ESAFE CLOUD is not enabled", frappe.PermissionError)


def customer_team():
	from press.utils import get_current_team

	require_enabled()
	team = get_current_team(get_doc=True)
	if not team.enabled:
		frappe.throw("Your account is disabled", frappe.PermissionError)
	return team


def owned_document(doctype, name):
	team = customer_team()
	document = frappe.get_doc(doctype, name)
	if document.team != team.name:
		frappe.throw("This record does not belong to your account", frappe.PermissionError)
	return document


def before_request():
	if not enabled() or is_staff():
		return
	request = getattr(frappe.local, "request", None)
	if not request:
		return
	match = re.fullmatch(r"/api/(?:v[12]/)?method/([^/]+)/?", request.path)
	if request.path.startswith("/api/") and not match:
		frappe.throw("Use the ESAFE CLOUD client portal for this action", frappe.PermissionError)
	path_method = match.group(1) if match else None
	method = frappe.form_dict.get("cmd") or path_method
	if method and (not isinstance(method, str) or (path_method and method != path_method)):
		frappe.throw("Conflicting request method", frappe.PermissionError)
	if method and (
		method in AUTH_METHODS
		or method.startswith(("press.api.esafe.", "frappe.integrations.oauth2_logins."))
	):
		return
	if request.path.startswith("/api/") or method:
		frappe.throw("Use the ESAFE CLOUD client portal for this action", frappe.PermissionError)


def managed_site_names():
	if not frappe.db.table_exists("ESAFE Service"):
		return []
	return frappe.get_all("ESAFE Service", filters={"site": ["is", "set"]}, pluck="site")


def guard_site_archive(site):
	if site.get("esafe_service"):
		require_admin()
		if not getattr(frappe.local, "request", None) and not frappe.flags.get("esafe_manual_delete"):
			frappe.throw("ESAFE sites require an explicit administrator deletion request")
		site.add_comment("Info", f"Administrator requested site deletion: {frappe.session.user}")
