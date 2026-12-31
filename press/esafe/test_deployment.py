from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from press.esafe.deployment import deployment_progress, provisioning_status
from press.esafe.portal_data import staff_workspace


class TestDeploymentProgress(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	@patch("frappe.get_cached_value", return_value="Website User")
	def test_guest_login_link_can_reach_frappe_key_validation(self, _):
		from press.auth import validate_path

		validate_path("/api/method/frappe.www.login.login_via_key")

	@patch("press.api.bench.validate_app_hashes")
	@patch("press.api.bench.get_bench_update")
	@patch("frappe.db.get_single_value", return_value=0)
	def test_legacy_deploy_identifies_its_build_and_preserves_old_string_callers(self, _, update, __):
		from press.api.bench import deploy_and_update

		update.return_value.deploy.return_value = "verification-build"
		frappe.set_user("Administrator")
		self.assertEqual(
			deploy_and_update("verification-group", [], return_metadata=True),
			{"name": "verification-build", "doctype": "Deploy Candidate Build"},
		)
		self.assertEqual(deploy_and_update("verification-group", []), "verification-build")

	def test_a_successful_image_build_does_not_claim_missing_or_installing_benches_are_ready(self):
		self.assertEqual(provisioning_status("Success", [], True), "Pending")
		self.assertEqual(provisioning_status("Success", [frappe._dict(status="Installing")], True), "Pending")
		self.assertEqual(
			provisioning_status(
				"Success", [frappe._dict(status="Active"), frappe._dict(status="Installing")], True
			),
			"Pending",
		)

	def test_provisioning_reports_failure_and_explicit_build_only_requests(self):
		self.assertEqual(provisioning_status("Failure", [], True), "Failure")
		self.assertEqual(provisioning_status("Success", [frappe._dict(status="Broken")], True), "Failure")
		self.assertEqual(provisioning_status("Success", [], False), "Not requested")
		self.assertEqual(provisioning_status("Success", [frappe._dict(status="Active")], True), "Success")

	@patch("press.esafe.access.enabled", return_value=True)
	@patch("press.esafe.access.can_manage", return_value=False)
	@patch("frappe.get_doc")
	def test_customers_cannot_read_staff_progress_or_workspace_records(self, get_doc, *_):
		for operation in (
			lambda: deployment_progress("build", "private-build"),
			lambda: staff_workspace("servers"),
		):
			with self.assertRaisesRegex(frappe.PermissionError, "staff access is required"):
				operation()
		get_doc.assert_not_called()
