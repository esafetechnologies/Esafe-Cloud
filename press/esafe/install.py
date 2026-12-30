import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def after_migrate():
	create_custom_fields(
		{
			"Team": [
				{
					"fieldname": "esafe_customer",
					"label": "ESAFE Customer",
					"fieldtype": "Check",
					"read_only": 1,
				}
			],
			"Signup Consent": [
				{
					"fieldname": "esafe_terms_url",
					"label": "ESAFE Terms URL",
					"fieldtype": "Data",
					"read_only": 1,
				},
				{
					"fieldname": "esafe_privacy_url",
					"label": "ESAFE Privacy URL",
					"fieldtype": "Data",
					"read_only": 1,
				},
			],
			"Site": [
				{
					"fieldname": "esafe_service",
					"label": "ESAFE Service",
					"fieldtype": "Link",
					"options": "ESAFE Service",
					"read_only": 1,
					"no_copy": 1,
					"unique": 1,
				}
			],
		}
	)


def validate_site_creation(site, method=None):
	if not site.get("esafe_service"):
		return
	service = frappe.get_doc("ESAFE Service", site.esafe_service)
	if not getattr(frappe.flags, "esafe_provisioning", False) or service.team != site.team:
		frappe.throw("ESAFE sites must be created through the catalog", frappe.PermissionError)
	if not frappe.db.get_value("Team", service.team, "enabled"):
		frappe.throw("Your account is disabled", frappe.PermissionError)


def validate_site_link(site, method=None):
	previous = site.get_doc_before_save()
	if previous and previous.get("esafe_service") != site.get("esafe_service"):
		frappe.throw("The ESAFE service link cannot be changed after site creation")
