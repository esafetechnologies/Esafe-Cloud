from datetime import datetime, timedelta
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from press.esafe.access import is_staff
from press.esafe.maintenance import probe_server, server_detail
from press.esafe.progress import service_progress
from press.esafe.provisioning import validate_requested_name


class TestProvisioningProgress(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def service(self):
		return frappe._dict(
			name="service-one",
			site="demo.example.test",
			status="Creating",
			environment="Live",
			creation=datetime(2026, 1, 1),
			ready_at=None,
		)

	def test_site_address_limits_match_the_underlying_press_site_validator(self):
		for name in ("abc", "a" * 33, "-hello", "hello-"):
			with self.subTest(name=name), self.assertRaisesRegex(frappe.ValidationError, "4 to 32"):
				validate_requested_name(name)
		validate_requested_name("demo")
		validate_requested_name("hello")
		validate_requested_name("a" * 32)

	@patch("press.esafe.progress.now_datetime", return_value=datetime(2026, 1, 1, 0, 20))
	@patch("press.esafe.progress.frappe.get_all")
	def test_a_slow_queued_setup_reports_delay_without_starting_the_trial(self, get_all, *_):
		get_all.return_value = []
		service = self.service()
		result = service_progress(service)
		self.assertTrue(result["delayed"])
		self.assertEqual(result["stage"], "Queued")
		self.assertIn("trial has not started", result["message"])
		self.assertIsNone(service.ready_at)

	@patch("press.esafe.progress.frappe.get_all")
	def test_a_successful_retry_supersedes_an_older_failed_job_and_excludes_raw_output(self, get_all):
		get_all.return_value = [
			frappe._dict(
				name="retry",
				job_type="New Site",
				status="Success",
				creation=datetime(2026, 1, 1),
				duration=3,
				output="SECRET",
				request_data="SECRET",
			),
			frappe._dict(
				name="failed",
				job_type="New Site",
				status="Failure",
				creation=datetime(2026, 1, 1),
				duration=1,
			),
		]
		result = service_progress(self.service())
		self.assertEqual(result["stage"], "Finalizing")
		self.assertNotIn("SECRET", str(result))
		self.assertFalse(result["ready"])

	@patch("press.esafe.progress.frappe.get_all", return_value=[])
	def test_ready_setup_time_stops_at_readiness_and_sandbox_does_not_promise_a_trial(self, *_):
		service = self.service()
		service.ready_at = service.creation + timedelta(minutes=4)
		service.environment = "Beta"
		result = service_progress(service)
		self.assertEqual(result["elapsed_seconds"], 240)
		self.assertEqual(result["message"], "Your internal sandbox is ready.")


class TestMaintenanceBoundary(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	@patch("press.esafe.access.frappe.session", frappe._dict(user="customer@example.test"))
	@patch("press.esafe.access.frappe.get_cached_value", return_value="System User")
	@patch("press.esafe.access.frappe.get_roles", return_value=["Press Admin", "Press User"])
	def test_a_system_user_with_only_legacy_customer_roles_cannot_bypass_the_client_boundary(self, *_):
		self.assertFalse(is_staff())

	@patch("press.esafe.access.enabled", return_value=True)
	@patch("press.esafe.access.can_manage", return_value=False)
	@patch("press.esafe.maintenance.frappe.get_doc")
	def test_unprivileged_users_cannot_read_server_details_or_initiate_agent_probes(self, get_doc, *_):
		for operation in (server_detail, probe_server):
			with (
				self.subTest(operation=operation),
				self.assertRaisesRegex(frappe.PermissionError, "staff access is required"),
			):
				operation("server.example.test")
		get_doc.assert_not_called()

class TestDemoAddress(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def test_esafe_allows_demo_without_relaxing_other_press_installations(self):
		from press.utils import validate_subdomain

		with patch.dict(frappe.conf, {"esafe_cloud_enabled": True}):
			validate_subdomain("demo")
		with patch.dict(frappe.conf, {"esafe_cloud_enabled": False}):
			with self.assertRaisesRegex(frappe.ValidationError, "5 or more"):
				validate_subdomain("demo")