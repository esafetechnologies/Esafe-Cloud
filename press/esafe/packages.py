"""Select three operator-managed hosting packages without removing legacy plans."""

import frappe

from press.esafe.access import enabled

PACKAGE_FIELDS = ("site_package_one", "site_package_two", "site_package_three")


def selected_packages(settings):
	names = [settings.get(field) for field in PACKAGE_FIELDS]
	if not all(names) or len(set(names)) != 3:
		frappe.throw("Select three different ESAFE site packages before enabling the package picker")
	return names


def validate_packages(settings):
	if not settings.get("restrict_site_packages"):
		return
	for name in selected_packages(settings):
		plan = frappe.db.get_value("Site Plan", name, ["enabled", "document_type"], as_dict=True)
		if not plan or not plan.enabled or plan.document_type != "Site":
			frappe.throw("Each selected ESAFE package must be an enabled Site Plan for sites")


def filter_site_packages(plans):
	if not enabled():
		return plans
	settings = frappe.get_cached_doc("ESAFE Cloud Settings")
	if not settings.get("restrict_site_packages"):
		return plans
	names = selected_packages(settings)
	positions = {name: index for index, name in enumerate(names)}
	return sorted((plan for plan in plans if plan.name in positions), key=lambda plan: positions[plan.name])
