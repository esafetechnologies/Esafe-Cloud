import frappe
from frappe.model.document import Document

from press.esafe.periods import money_minor


class CatalogProduct(Document):
	def validate(self):
		seen = set()
		for price in self.prices:
			key = (price.currency, price.interval)
			if key in seen:
				frappe.throw("Each currency and billing period must have only one price")
			seen.add(key)
			money_minor(price.amount)
		if self.published:
			self.validate_publication(seen)

	def validate_publication(self, prices):
		if self.runtime != "Frappe":
			frappe.throw("Non-Frappe publishing is pending repository and deployment review")
		if {("LKR", "Monthly"), ("LKR", "Yearly"), ("USD", "Monthly"), ("USD", "Yearly")} - prices:
			frappe.throw("Set monthly and yearly prices in both LKR and USD before publishing")
		self.validate_target()

	def validate_target(self):
		if not self.bench or not self.site_plan or not self.domain or not self.apps:
			frappe.throw("Set an active bench, internal site plan, root domain and required apps")
		if frappe.db.get_value("Bench", self.bench, "status") != "Active":
			frappe.throw("The selected bench must be Active")
		if not frappe.db.get_value("Site Plan", self.site_plan, "enabled"):
			frappe.throw("The internal site plan must be enabled")
		if not frappe.db.get_value("Root Domain", self.domain, "enabled"):
			frappe.throw("The site's root domain must be enabled")
		bench_apps = set(frappe.get_all("Bench App", filters={"parent": self.bench}, pluck="app"))
		if "frappe" not in {row.app for row in self.apps}:
			frappe.throw("Include frappe in the required apps")
		if {row.app for row in self.apps} - bench_apps:
			frappe.throw("All required apps must already be deployed on the selected bench")

	def price_for(self, currency, interval):
		for row in self.prices:
			if row.currency == currency and row.interval == interval:
				return row
		return frappe.throw("This currency and billing period are not available")
