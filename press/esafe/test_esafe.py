from datetime import datetime, timedelta
from unittest.mock import Mock, patch

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, now_datetime

from press.esafe.access import before_request, can_manage, owned_document
from press.esafe.dodo import validate_product
from press.esafe.operations import ai_check, monitor_check
from press.esafe.periods import money_minor, paid_period, trial_expiry
from press.esafe.releases import manifest_fingerprint
from press.press.doctype.site.test_site import create_test_site
from press.press.doctype.team.test_team import create_test_team


class TestBillingPeriods(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def test_early_payment_preserves_remaining_trial_days(self):
		confirmed = datetime(2026, 1, 1, 12)
		expiry = datetime(2026, 1, 7, 12)
		self.assertEqual(paid_period(confirmed, expiry, "Monthly"), (expiry, datetime(2026, 2, 7, 12)))

	def test_missing_monitor_configuration_is_reported_instead_of_zero_usage(self):
		result = monitor_check(frappe._dict(monitor_server=None))
		self.assertEqual(result["status"], "Missing")
		self.assertIn("Empty charts do not establish zero usage", result["detail"])

	def test_missing_ai_model_configuration_does_not_claim_ai_is_connected(self):
		result = ai_check(frappe._dict())
		self.assertEqual(result["status"], "Missing")
		self.assertIn("Configure provider", result["detail"])

	def test_late_payment_starts_fresh_period_without_charging_unpaid_gap(self):
		confirmed = datetime(2026, 2, 10, 12)
		self.assertEqual(
			paid_period(confirmed, datetime(2026, 1, 7), "Yearly"), (confirmed, datetime(2027, 2, 10, 12))
		)

	def test_month_end_and_leap_year_renewals_use_calendar_periods(self):
		self.assertEqual(paid_period(datetime(2028, 1, 31), None, "Monthly")[1], datetime(2028, 2, 29))
		self.assertEqual(paid_period(datetime(2028, 2, 29), None, "Yearly")[1], datetime(2029, 2, 28))

	def test_trial_is_exactly_seven_days_from_readiness(self):
		ready = datetime(2026, 12, 29, 23, 59)
		self.assertEqual(trial_expiry(ready) - ready, timedelta(days=7))

	def test_invalid_money_cannot_become_a_gateway_charge(self):
		for amount in (0, -1, "NaN", "Infinity", "1.005", "invalid"):
			with self.subTest(amount=amount), self.assertRaisesRegex(ValueError, "amount"):
				money_minor(amount)
		self.assertEqual(money_minor("1499.95"), 149995)

	def test_recurring_products_cannot_enable_automatic_card_debits(self):
		with self.assertRaisesRegex(frappe.ValidationError, "one-time Dodo product"):
			validate_product(frappe._dict(type="recurring_price"), frappe._dict(currency="USD", amount=10))

	def test_beta_and_live_can_share_commits_without_sharing_release_record_ids(self):
		beta = [{"app": "erpnext", "hash": "a" * 40, "release": "beta-release"}]
		live = [{"app": "erpnext", "hash": "a" * 40, "release": "live-release"}]
		self.assertEqual(manifest_fingerprint(beta), manifest_fingerprint(live))
		live[0]["hash"] = "b" * 40
		self.assertNotEqual(manifest_fingerprint(beta), manifest_fingerprint(live))


@patch("press.press.doctype.site.site._change_dns_record", new=Mock())
class TestSiteBillingIsolation(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.team = create_test_team(country="Sri Lanka")
		self.product = frappe.get_doc(
			{
				"doctype": "ESAFE App",
				"title": frappe.generate_hash(length=12),
				"runtime": "Frappe",
				"published": 0,
				"prices": [{"currency": "USD", "interval": "Monthly", "amount": 10}],
			}
		).insert()
		self.first_site = create_test_site(team=self.team.name)
		self.second_site = create_test_site(team=self.team.name, bench=self.first_site.bench)
		self.first = self.create_service(self.first_site)
		self.second = self.create_service(self.second_site)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def create_service(self, site):
		service = frappe.get_doc(
			{
				"doctype": "ESAFE Service",
				"team": self.team.name,
				"app": self.product.name,
				"site": site.name,
				"requested_name": site.subdomain,
				"currency": "USD",
				"interval": "Monthly",
				"ready_at": now_datetime(),
				"trial_ends_at": add_days(now_datetime(), 7),
				"status": "Trial",
			}
		).insert()
		frappe.db.set_value("Site", site.name, "esafe_service", service.name)
		return service

	def invoice(self, service):
		return frappe.get_doc(
			{
				"doctype": "ESAFE Invoice",
				"service": service.name,
				"site": service.site,
				"team": service.team,
				"currency": "USD",
				"interval": "Monthly",
				"amount": 10,
				"status": "Unpaid",
				"gateway_environment": "Test",
			}
		).insert()

	def test_repeated_creation_returns_existing_site_without_allocating_another_service(self):
		from press.esafe.provisioning import create_service

		before = frappe.db.count("ESAFE Service", {"team": self.team.name})
		with patch("press.esafe.provisioning.customer_team", return_value=self.team):
			result = create_service(self.product.name, self.first.requested_name, "USD", "Monthly")
		self.assertEqual(result["name"], self.first.name)
		self.assertEqual(result["site"], self.first.site)
		self.assertEqual(frappe.db.count("ESAFE Service", {"team": self.team.name}), before)

	def test_repeated_creation_cannot_change_the_existing_sites_billing_option(self):
		from press.esafe.provisioning import existing_request

		with self.assertRaisesRegex(frappe.ValidationError, "different billing option"):
			existing_request(self.team.name, self.product.name, self.first.requested_name, "LKR", "Yearly")

	def test_existing_request_lookup_does_not_disclose_another_teams_site(self):
		from press.esafe.provisioning import existing_request

		self.assertIsNone(
			existing_request("another-team", self.product.name, self.first.requested_name, "USD", "Monthly")
		)

	@patch("press.esafe.service.enqueue_sync")
	def test_payment_renews_only_its_site_and_duplicate_does_not_add_another_month(self, enqueue):
		invoice = self.invoice(self.first)
		invoice.settle("Dodo:payment-one", "Card")
		first_expiry = self.first.reload().paid_until
		invoice.reload().settle("Dodo:payment-one", "Card")
		self.assertEqual(self.first.reload().paid_until, first_expiry)
		self.assertIsNone(self.second.reload().paid_until)
		self.assertEqual(invoice.reload().status, "Paid")

	def test_submitted_bank_reference_does_not_activate_the_site(self):
		invoice = self.invoice(self.first)
		invoice.submit_transfer("bank-reference", "Receipt sent for review")
		self.assertEqual(invoice.reload().status, "Transfer Pending")
		self.assertIsNone(self.first.reload().paid_until)

	def test_nonstaff_cannot_approve_a_bank_transfer(self):
		invoice = self.invoice(self.first)
		invoice.submit_transfer("bank-reference", "")
		frappe.set_user("Guest")
		with self.assertRaisesRegex(frappe.PermissionError, "staff access"):
			invoice.approve_transfer("received-123", "Checked receipt")
		self.assertEqual(invoice.reload().status, "Transfer Pending")

	def test_invoice_amount_is_immutable_after_issue(self):
		invoice = self.invoice(self.first)
		invoice.amount = 1
		with self.assertRaisesRegex(frappe.ValidationError, "Issued invoices"):
			invoice.save()

	def test_account_invoice_list_cannot_include_another_teams_invoice(self):
		from press.esafe.portal_data import client_invoices

		invoice = self.invoice(self.first)
		other = create_test_team(country="Sri Lanka")
		with patch("press.esafe.portal_data.customer_team", return_value=other):
			result = client_invoices()
		self.assertNotIn(invoice.name, [row.name for row in result["invoices"]])

	@patch("frappe.sendmail", side_effect=frappe.OutgoingEmailError("No outgoing email account"))
	@patch("frappe.enqueue")
	def test_missing_email_does_not_rollback_readiness_or_duplicate_the_invoice(self, enqueue, sendmail):
		from press.esafe.invoicing import send_invoice_notification

		frappe.db.set_single_value("ESAFE Cloud Settings", "invoice_notice_days", 7)
		frappe.db.set_value("Site", self.first.site, "status", "Active")
		self.first.ready_at = self.first.trial_ends_at = None
		self.first.status = "Creating"
		self.first.save_state()
		self.first.synchronize()
		self.first.synchronize()
		self.assertEqual(self.first.status, "Trial")
		self.assertIsNotNone(self.first.ready_at)
		invoices = frappe.get_all("ESAFE Invoice", filters={"service": self.first.name}, pluck="name")
		self.assertEqual(len(invoices), 1)
		sendmail.assert_not_called()
		enqueue.assert_called_once_with(
			"press.esafe.invoicing.send_invoice_notification", name=invoices[0], enqueue_after_commit=True
		)
		with self.assertRaisesRegex(frappe.OutgoingEmailError, "No outgoing email account"):
			send_invoice_notification(invoices[0])
		self.assertTrue(frappe.db.exists("ESAFE Invoice", invoices[0]))

	@patch("press.esafe.service.enqueue_sync")
	def test_confirmed_payment_preserves_an_explicit_staff_hold(self, *_):
		self.first.set_staff_hold(True, "Investigating an account access issue")
		self.invoice(self.first).settle("Dodo:held-site-payment", "Card")
		self.assertEqual(self.first.reload().staff_hold, 1)
		self.assertIsNotNone(self.first.paid_until)

	@patch("press.esafe.service.CustomerService.change_site_access")
	def test_payment_cannot_start_resume_while_the_previous_pause_job_is_running(self, change_access):
		self.first.operation_started_at = now_datetime()
		self.first.status = "Pausing"
		self.first.save_state()
		get_all = frappe.get_all

		def jobs_only(doctype, *args, **kwargs):
			return (
				[frappe._dict(status="Running")]
				if doctype == "Agent Job"
				else get_all(doctype, *args, **kwargs)
			)

		with patch("press.esafe.service.frappe.get_all", side_effect=jobs_only):
			self.first.reconcile_access(frappe._dict(status="Suspended"))
		change_access.assert_not_called()
		self.assertEqual(self.first.reload().status, "Pausing")

	@patch("press.esafe.service.enqueue_sync")
	def test_staff_cannot_release_a_hold_on_a_disabled_account(self, *_):
		frappe.db.set_value("Team", self.team.name, "enabled", 0)
		with self.assertRaisesRegex(frappe.ValidationError, "Enable the account"):
			self.first.set_staff_hold(False, "Attempted release")

	def test_internal_beta_site_cannot_receive_a_customer_invoice(self):
		self.first.environment = "Beta"
		self.first.save_state()
		with self.assertRaisesRegex(frappe.ValidationError, "sandbox sites must not receive"):
			self.invoice(self.first)

	def test_customer_cannot_read_another_accounts_service(self):
		other = create_test_team(country="Sri Lanka")
		with (
			patch("press.esafe.access.customer_team", return_value=other),
			self.assertRaisesRegex(frappe.PermissionError, "does not belong"),
		):
			owned_document("ESAFE Service", self.first.name)

	def test_unready_site_has_no_trial_clock(self):
		self.first.db_set({"ready_at": None, "trial_ends_at": None, "site": None})
		self.first.synchronize()
		self.assertIsNone(self.first.reload().trial_ends_at)

	@patch("press.press.doctype.site.site.Site.archive")
	def test_suspended_esafe_sites_are_not_automatically_archived(self, archive):
		from press.press.doctype.site.site import archive_suspended_sites

		frappe.db.set_value(
			"Site",
			self.first.site,
			{
				"status": "Suspended",
				"suspended_at": add_days(now_datetime(), -40),
			},
		)
		archive_suspended_sites()
		archive.assert_not_called()
		self.assertEqual(frappe.db.get_value("Site", self.first.site, "status"), "Suspended")

	def test_single_dedicated_bench_supplies_server_and_cluster_for_site_placement(self):
		from press.api.site import _get_dedicated_server_info_for_release_group

		server_team = self.team.name
		frappe.db.set_value(
			"Server", self.first_site.server, {"team": server_team, "public": 0, "status": "Active"}
		)
		frappe.db.set_value("Bench", self.first_site.bench, "status", "Active")
		group = frappe.get_doc("Release Group", self.first_site.group)
		if not any(row.server == self.first_site.server for row in group.servers):
			group.append("servers", {"server": self.first_site.server}).db_insert()
		with patch("press.api.site.get_current_team", return_value=server_team):
			configuration = _get_dedicated_server_info_for_release_group(self.first_site.group)
		self.assertEqual(configuration["case"], "dedicated_only_single")
		server = configuration["dedicated_servers"][0]
		candidate = frappe.get_doc(
			{
				"doctype": "Site",
				"group": self.first_site.group,
				"server": server["name"],
				"cluster": server["cluster"],
			}
		)
		with patch("press.press.doctype.site.site.get_current_team", return_value=server_team):
			candidate.set_bench_for_server()
		self.assertEqual(candidate.bench, self.first_site.bench)
		self.assertEqual(candidate.cluster, self.first_site.cluster)


class TestClientEndpointBoundary(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	@patch("press.esafe.access.is_staff", return_value=False)
	@patch("frappe.get_roles", return_value=["Press Admin", "Press User"])
	def test_legacy_customer_admin_role_does_not_grant_esafe_staff_permissions(self, *_):
		self.assertFalse(can_manage())

	@patch("press.esafe.access.enabled", return_value=True)
	@patch("press.esafe.access.is_staff", return_value=False)
	def test_client_cannot_call_generic_document_or_server_creation_endpoints(self, *_):
		previous = getattr(frappe.local, "request", None)
		form = frappe.local.form_dict
		try:
			frappe.local.form_dict = frappe._dict()
			for path in (
				"/api/method/press.api.client.run_doc_method",
				"/api/method/press.api.server.new",
				"/api/resource/Site",
			):
				frappe.local.request = frappe._dict(path=path)
				with self.subTest(path=path), self.assertRaisesRegex(frappe.PermissionError, "client portal"):
					before_request()
		finally:
			frappe.local.request = previous
			frappe.local.form_dict = form


class TestSchedulerCompatibility(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def test_priority_job_uses_only_arguments_supported_by_framework(self):
		from press.overrides import scheduled_job_arguments

		def version_15(job_type):
			pass

		def version_16(job_type, scheduled_job_type=None):
			pass

		with patch("press.overrides.run_scheduled_job", version_15):
			self.assertEqual(scheduled_job_arguments("poll-job"), {})
		with patch("press.overrides.run_scheduled_job", version_16):
			self.assertEqual(scheduled_job_arguments("poll-job"), {"scheduled_job_type": "poll-job"})


class TestPortalLogin(FrappeTestCase):
	def setUp(self):
		from werkzeug.wrappers import Request

		self.request = getattr(frappe.local, "request", None)
		self.form = frappe.local.form_dict
		self.redirect = frappe.local.flags.get("redirect_location")
		frappe.local.request = Request.from_values(base_url="https://cloud.example", path="/login")
		frappe.local.form_dict = frappe._dict()

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.local.request = self.request
		frappe.local.form_dict = self.form
		frappe.local.flags.redirect_location = self.redirect
		frappe.db.rollback()

	@patch("press.esafe.access.enabled", return_value=True)
	def test_guest_can_render_framework_login_without_dashboard_redirect_loop(self, _):
		from press.www.login import get_context

		frappe.set_user("Guest")
		context = get_context(frappe._dict())
		self.assertEqual(context.title, "Login")
		self.assertEqual(context.app_name, "ESAFE CLOUD")
		self.assertTrue(context.disable_signup)
		self.assertTrue(frappe.get_template("press/www/login.html"))

	@patch("press.esafe.access.enabled", return_value=True)
	def test_logged_in_administrator_is_sent_to_esafe_management(self, _):
		from press.www.login import get_context

		frappe.set_user("Administrator")
		with self.assertRaises(frappe.Redirect):
			get_context(frappe._dict())
		self.assertEqual(frappe.local.flags.redirect_location, "/esafe-admin")

	@patch("press.esafe.access.enabled", return_value=True)
	def test_administrator_login_rejects_redirect_to_another_origin(self, _):
		from press.www.login import get_context

		frappe.set_user("Administrator")
		frappe.local.form_dict["redirect-to"] = "https://other.example/collect"
		with self.assertRaises(frappe.Redirect):
			get_context(frappe._dict())
		self.assertEqual(frappe.local.flags.redirect_location, "/esafe-admin")

	def test_staff_route_loads_controller_and_rejects_guest_access(self):
		from frappe.website.page_renderers.template_page import TemplatePage

		frappe.set_user("Guest")
		page = TemplatePage("esafe-admin")
		page.set_pymodule()
		self.assertEqual(page.pymodule_name, "press.www.esafe_admin")
		with self.assertRaisesRegex(frappe.PermissionError, "staff access"):
			page.get_html()

	def test_invoice_route_loads_ownership_checking_controller(self):
		from frappe.website.page_renderers.template_page import TemplatePage

		page = TemplatePage("cloud-invoice")
		page.set_pymodule()
		self.assertEqual(page.pymodule_name, "press.www.cloud_invoice")
