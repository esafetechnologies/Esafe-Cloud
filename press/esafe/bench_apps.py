"""A staff app-source picker independent of marketplace publication."""

import frappe

from press.esafe.access import require_admin, require_enabled, require_staff


def app_source_options(group=None):
	require_enabled()
	require_staff()
	groups = frappe.get_all(
		"Release Group",
		filters={"enabled": 1},
		fields=["name", "title", "version"],
		order_by="title",
		limit_page_length=100,
	)
	if not group:
		return {"groups": groups, "sources": []}
	release_group = frappe.get_doc("Release Group", group)
	if not release_group.enabled:
		frappe.throw("Select an enabled bench group")
	compatible = frappe.get_all(
		"App Source Version", filters={"version": release_group.version}, pluck="parent"
	)
	filters = {"enabled": 1, "name": ["in", compatible]}
	installed = [row.app for row in release_group.apps]
	if installed:
		filters["app"] = ["not in", installed]
	sources = (
		frappe.get_all(
			"App Source",
			filters=filters,
			or_filters={"public": 1, "team": release_group.team},
			fields=["name", "app", "repository_owner", "repository", "branch"],
			order_by="app",
			limit_page_length=200,
		)
		if compatible
		else []
	)
	return {"groups": groups, "sources": sources, "version": release_group.version}


def add_bench_app(group, source, reason):
	require_enabled()
	require_staff()
	require_admin()
	if not isinstance(reason, str) or not reason.strip() or len(reason) > 1000:
		frappe.throw("Provide a reason for adding this app (up to 1000 characters)")
	frappe.db.get_value("Release Group", group, "name", for_update=True)
	release_group = frappe.get_doc("Release Group", group)
	if not release_group.enabled or release_group.deploy_in_progress:
		frappe.throw("Wait for the current deployment to finish and use an enabled bench group")
	app_source = frappe.get_doc("App Source", source)
	if not app_source.enabled or not frappe.db.exists(
		"App Source Version", {"parent": source, "version": release_group.version}
	):
		frappe.throw("This source must be enabled and support the bench group's Frappe version")
	if any(row.app == app_source.app for row in release_group.apps):
		frappe.throw("This app is already in the bench group. Use its branch/update controls instead.")
	from press.api.bench import add_app

	add_app(name=group, source=source, app=app_source.app)
	release_group.add_comment("Info", f"ESAFE staff added {app_source.app} from {source}: {reason.strip()}")
	return {"group": group, "app": app_source.app, "deployment_required": True, "build_started": False}
