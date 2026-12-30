from urllib.parse import urlparse

import frappe
from frappe.model.document import Document


class ESAFECloudSettings(Document):
	def validate(self):
		from press.esafe.packages import validate_packages

		validate_packages(self)
		if self.max_sites_per_team < 1:
			frappe.throw("The maximum sites per account must be positive")
		if self.dodo_environment == "Live" and not self.live_payments_approved:
			frappe.throw("Confirm Dodo approval and currency/document checks before enabling live payments")
		if self.enable_card_payments and not self.get_password("dodo_api_key", raise_exception=False):
			frappe.throw("Set the Dodo API key before enabling card checkout")
		if not 1 <= self.invoice_notice_days <= 30:
			frappe.throw("Set invoice notice between 1 and 30 days")
		for field in ("terms_url", "privacy_url"):
			if self.get(field) and urlparse(self.get(field)).scheme != "https":
				frappe.throw("Terms and privacy links must use HTTPS")
