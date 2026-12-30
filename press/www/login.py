# Copyright (c) 2026, Frappe and Contributors
# See license.txt

from urllib.parse import urlencode, urlparse

import frappe
from frappe.www.login import get_context as framework_login_context

no_cache = 1


def get_context(context):
	"""Render the framework login for ESAFE; retain the legacy dashboard otherwise."""
	from press.esafe.access import enabled

	if enabled():
		return esafe_login_context(context)
	redirect = same_origin_path(frappe.form_dict.get("redirect-to"))
	location = "/dashboard/login"
	if redirect:
		location += "?" + urlencode({"redirect": redirect})

	frappe.local.flags.redirect_location = location
	raise frappe.Redirect(302)


def esafe_login_context(context):
	from press.esafe.access import is_staff

	if frappe.session.user != "Guest":
		frappe.local.flags.redirect_location = (
			(same_origin_path(frappe.form_dict.get("redirect-to")) or "/esafe-admin")
			if is_staff()
			else "/cloud"
		)
		raise frappe.Redirect(302)
	context = framework_login_context(context)
	context.app_name = frappe.get_cached_doc("ESAFE Cloud Settings").company_name or "ESAFE CLOUD"
	context.disable_signup = True
	context.login_name_placeholder = "Email or Administrator"
	return context


def same_origin_path(url: str | None) -> str | None:
	"""Return `url` as a path with its query, or None if it leaves this site."""
	if not url:
		return None

	parsed = urlparse(url)
	if parsed.netloc and parsed.netloc != urlparse(frappe.request.url).netloc:
		return None
	if parsed.scheme not in ("", "http", "https"):
		return None
	if not parsed.path.startswith("/") or parsed.path.startswith(("//", "/\\")):
		return None

	return f"{parsed.path}?{parsed.query}" if parsed.query else parsed.path
