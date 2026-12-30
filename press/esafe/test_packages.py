from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from press.esafe.packages import filter_site_packages, selected_packages


class TestSitePackageSelection(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def settings(self):
		return frappe._dict(
			restrict_site_packages=1,
			site_package_one="ESAFE Starter",
			site_package_two="ESAFE Business",
			site_package_three="ESAFE Enterprise",
		)

	def test_package_selection_rejects_missing_or_duplicate_slots(self):
		settings = self.settings()
		for value in (None, settings.site_package_one):
			settings.site_package_three = value
			with self.assertRaisesRegex(frappe.ValidationError, "three different ESAFE site packages"):
				selected_packages(settings)

	@patch("press.esafe.packages.enabled", return_value=True)
	@patch("press.esafe.packages.frappe.get_cached_doc")
	def test_picker_excludes_legacy_plans_and_preserves_the_configured_package_order(self, get_settings, *_):
		get_settings.return_value = self.settings()
		plans = [
			frappe._dict(name=name)
			for name in ("Frappe Team", "ESAFE Enterprise", "ESAFE Business", "ESAFE Starter")
		]
		self.assertEqual(
			[plan.name for plan in filter_site_packages(plans)],
			["ESAFE Starter", "ESAFE Business", "ESAFE Enterprise"],
		)
		self.assertEqual(len(plans), 4)

	@patch("press.esafe.packages.enabled", return_value=False)
	def test_non_esafe_installations_keep_the_original_plan_choices(self, *_):
		plans = [frappe._dict(name="Frappe Team")]
		self.assertIs(filter_site_packages(plans), plans)
