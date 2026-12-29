import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def after_migrate():
	create_custom_fields({
		"Site": [{
			"fieldname": "esafe_service", "label": "ESAFE Service", "fieldtype": "Link",
			"options": "ESAFE Service", "read_only": 1, "no_copy": 1, "unique": 1,
		}],
	})


def validate_site_creation(site, method=None):
	if not site.get("esafe_service"):
		return
	service = frappe.get_doc("ESAFE Service", site.esafe_service)
	if not getattr(frappe.flags, "esafe_provisioning", False) or service.team != site.team:
		frappe.throw("ESAFE sites must be created through the catalog", frappe.PermissionError)
