"""Staff maintenance reads and a bounded Agent connectivity probe."""

import frappe
from frappe.utils import now_datetime

from press.esafe.access import require_enabled, require_staff


def server_detail(name):
	require_enabled()
	require_staff()
	server = frappe.get_doc("Server", name)
	benches = frappe.get_all(
		"Bench",
		filters={"server": name, "status": ["!=", "Archived"]},
		fields=["name", "status", "group", "cluster"],
		limit_page_length=100,
	)
	sites = (
		frappe.get_all(
			"Site",
			filters={"bench": ["in", [bench.name for bench in benches]]},
			fields=["name", "status", "bench"],
			limit_page_length=200,
		)
		if benches
		else []
	)
	backups = (
		frappe.get_all(
			"Site Backup",
			filters={"site": ["in", [site.name for site in sites]]},
			fields=["name", "site", "status", "creation", "offsite"],
			order_by="creation desc",
			limit_page_length=20,
		)
		if sites
		else []
	)
	return {
		"checked_at": now_datetime().isoformat(),
		"server": {"name": server.name, "status": server.status, "cluster": server.cluster},
		"benches": benches,
		"sites": sites,
		"recent_backups": backups,
		"limits": "Shows up to 100 active benches, 200 sites and 20 recent backups. A successful backup record does not prove restore readiness.",
	}


def probe_server(name):
	require_enabled()
	require_staff()
	server = frappe.get_doc("Server", name)
	from press.agent import Agent

	result = Agent(server.name).ping()
	if not result:
		frappe.throw("The Agent did not confirm connectivity. Inspect its service and network configuration.")
	return {"server": name, "agent_reachable": True, "checked_at": now_datetime().isoformat()}
