import frappe

from press.esafe.access import require_staff
from press.www.cloud import get_context as cloud_context

no_cache = 1


def get_context(context):
	require_staff()
	cloud_context(context)
	context.can_admin = frappe.session.user == "Administrator" or "System Manager" in frappe.get_roles()
	return context
