"""Explicit, credential-free data for client billing and staff workspace pages."""

import frappe

from press.esafe.access import customer_team, require_enabled, require_staff

WORKSPACES = {
	"apps": ("ESAFE App", ["name", "title", "runtime", "published", "bench", "domain"], ["name", "title"]),
	"deployments": (
		"Deploy Candidate Build",
		["name", "group", "status", "creation", "build_duration"],
		["name", "group"],
	),
	"pipelines": (
		"Release Pipeline",
		["name", "release_group", "status", "creation"],
		["name", "release_group"],
	),
	"servers": ("Server", ["name", "status", "cluster", "team"], ["name", "cluster"]),
	"billing": (
		"ESAFE Invoice",
		["name", "site", "team", "amount", "currency", "status", "due_at", "paid_at"],
		["name", "site"],
	),
}


def client_invoices(start=0, service=None):
	team = customer_team()
	filters = {"team": team.name}
	if service:
		from press.esafe.access import owned_document

		filters["service"] = owned_document("ESAFE Service", service).name
	rows = frappe.get_all(
		"ESAFE Invoice",
		filters=filters,
		fields=[
			"name",
			"service",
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
		],
		order_by="creation desc",
		start=page_start(start),
		page_length=51,
	)
	return {"invoices": rows[:50], "has_more": len(rows) > 50}


def staff_workspace(section, start=0, search=None):
	require_enabled()
	require_staff()
	if not isinstance(section, str) or section not in WORKSPACES:
		frappe.throw("Choose a valid ESAFE workspace page")
	doctype, fields, search_fields = WORKSPACES[section]
	rows = frappe.get_all(
		doctype,
		fields=fields,
		or_filters=search_filters(search, search_fields),
		order_by="creation desc",
		start=page_start(start),
		page_length=51,
	)
	return {"rows": rows[:50], "has_more": len(rows) > 50}


def page_start(start):
	return max(0, min(frappe.utils.cint(start), 100000))


def search_filters(search, fields):
	if search is not None and (not isinstance(search, str) or len(search) > 100):
		frappe.throw("Search must be at most 100 characters")
	return {field: ["like", f"%{search.strip()}%"] for field in fields} if search and search.strip() else None
