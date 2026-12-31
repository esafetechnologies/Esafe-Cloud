"""Team-owned app choices, separate from reviewed public Marketplace releases."""

import frappe

from press.esafe.access import can_manage, enabled
from press.utils import get_current_team


def team_apps(group, excluded_apps=()):
	if not enabled() or not can_manage() or group.team != get_current_team():
		return []
	installed = {row.app for row in group.apps} | set(excluded_apps)
	apps = frappe.get_all(
		"Marketplace App",
		filters={"team": group.team, "status": "Draft", "app": ("not in", list(installed))},
		fields=["name", "title", "image", "app", "description"],
	)
	for app in apps:
		app.sources = compatible_sources(app.name, group)
		app.total_installs = 0
		app.team_catalog = True
	return apps


def compatible_sources(app, group):
	rows = frappe.get_all(
		"Marketplace App Version",
		filters={"parent": app, "parenttype": "Marketplace App", "version": group.version},
		pluck="source",
	)
	if not rows:
		return []
	rows = frappe.get_all(
		"App Source Version",
		filters={"parent": ("in", rows), "parenttype": "App Source", "version": group.version},
		pluck="parent",
	)
	if not rows:
		return []
	return frappe.get_all(
		"App Source",
		filters={"name": ("in", rows), "app": app, "team": group.team, "enabled": 1},
		fields=["name", "branch", "repository", "repository_owner", "app"],
	)
