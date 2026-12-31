from unittest.mock import Mock, patch

import frappe
from frappe.tests.utils import FrappeTestCase

from press.api.bench import all_apps
from press.esafe.team_catalog import team_apps
from press.press.doctype.app.test_app import create_test_app
from press.press.doctype.app_source.app_source import AppSource
from press.press.doctype.app_source.test_app_source import create_test_app_source
from press.press.doctype.release_group.test_release_group import create_test_release_group
from press.press.doctype.team.test_team import create_test_team


@patch.object(AppSource, "validate_dependent_apps", new=Mock())
class TestTeamCatalog(FrappeTestCase):
	def setUp(self):
		super().setUp()
		frappe.set_user("Administrator")
		self.team = create_test_team()
		framework = create_test_app()
		source = create_test_app_source("Version 16", framework, team=self.team.name)
		self.group = create_test_release_group(
			[framework], user=self.team.user, frappe_version="Version 16", app_sources=[source.name]
		)
		self.app = create_test_app("catalog_" + frappe.generate_hash(length=8).lower(), "Team App")
		self.source = create_test_app_source("Version 16", self.app, team=self.team.name)
		self.catalog = frappe.get_doc(
			{
				"doctype": "Marketplace App",
				"app": self.app.name,
				"title": "Team App",
				"description": "Team-managed app",
				"team": self.team.name,
				"status": "Draft",
				"sources": [{"version": "Version 16", "source": self.source.name}],
			}
		).insert()
		self.context = patch.multiple(
			"press.esafe.team_catalog",
			enabled=Mock(return_value=True),
			can_manage=Mock(return_value=True),
			get_current_team=Mock(return_value=self.team.name),
		)
		self.context.start()

	def tearDown(self):
		self.context.stop()
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_bench_picker_includes_owned_draft_with_private_compatible_source(self):
		rows = all_apps(self.group.name)
		app = next(row for row in rows if row.app == self.app.name)
		self.assertEqual([source.name for source in app.sources], [self.source.name])
		self.assertEqual(frappe.db.get_value("Marketplace App", self.catalog.name, "status"), "Draft")

	def test_incompatible_framework_is_visible_but_has_no_installable_sources(self):
		self.group.version = "Nightly"
		self.assertEqual(team_apps(self.group)[0].sources, [])

	def test_disabled_source_cannot_be_selected(self):
		self.source.db_set("enabled", 0)
		self.assertEqual(team_apps(self.group)[0].sources, [])

	def test_stale_catalog_version_does_not_override_current_source_compatibility(self):
		frappe.db.delete("App Source Version", {"parent": self.source.name})
		self.assertEqual(team_apps(self.group)[0].sources, [])

	def test_installed_app_is_not_offered_again(self):
		self.group.append("apps", {"app": self.app.name, "source": self.source.name})
		self.assertEqual(team_apps(self.group), [])

	def test_other_team_catalog_is_not_exposed(self):
		self.catalog.db_set("team", create_test_team().name)
		self.assertEqual(team_apps(self.group), [])

	def test_non_staff_and_non_esafe_installations_get_no_team_catalog(self):
		for attribute in ("can_manage", "enabled"):
			with patch("press.esafe.team_catalog." + attribute, return_value=False):
				self.assertEqual(team_apps(self.group), [])
		with patch("press.esafe.team_catalog.get_current_team", return_value="another-team"):
			self.assertEqual(team_apps(self.group), [])

