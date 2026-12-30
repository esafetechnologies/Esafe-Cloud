import re

import frappe

from press.esafe.access import customer_team
from press.esafe.context import operation_flag


def create_service(app, site_name, currency, interval):
	team = customer_team()
	frappe.db.get_value("Team", team.name, "name", for_update=True)
	existing = existing_request(team.name, app, site_name, currency, interval)
	if existing:
		return existing
	product = frappe.get_doc("ESAFE App", app)
	if not product.published:
		frappe.throw("This app is not published")
	product.validate()
	product.price_for(currency, interval)
	validate_request(team.name, site_name)
	service = frappe.get_doc(
		{
			"doctype": "ESAFE Service",
			"team": team.name,
			"app": product.name,
			"requested_name": site_name,
			"currency": currency,
			"interval": interval,
			"environment": "Live",
		}
	).insert(ignore_permissions=True)
	site = create_frappe_site(service, product)
	service.site = site.name
	service.save_state()
	return {"name": service.name, "site": site.name, "status": "Creating"}


def existing_request(team, app, site_name, currency, interval):
	if not isinstance(site_name, str):
		frappe.throw("Enter a site address")
	service = frappe.db.get_value(
		"ESAFE Service",
		{"team": team, "app": app, "requested_name": site_name, "environment": "Live"},
		["name", "site", "status", "currency", "interval"],
		as_dict=True,
	)
	if not service:
		return None
	if service.status == "Archived":
		frappe.throw("This address belongs to a retained site. Contact ESAFE support.")
	if (service.currency, service.interval) != (currency, interval):
		frappe.throw("This site already has a request with a different billing option")
	return {"name": service.name, "site": service.site, "status": service.status}


def validate_request(team, site_name):
	validate_requested_name(site_name)
	maximum = frappe.get_cached_doc("ESAFE Cloud Settings").max_sites_per_team
	if frappe.db.count("ESAFE Service", {"team": team}) >= maximum:
		frappe.throw("Your account has reached its site limit. Contact ESAFE support.")


def validate_requested_name(site_name):
	if not isinstance(site_name, str) or not re.fullmatch(r"[a-z][a-z0-9-]{3,30}[a-z0-9]", site_name):
		frappe.throw("Use 5 to 32 lowercase letters, numbers or hyphens; start with a letter")


def create_frappe_site(service, product):
	bench = frappe.get_doc("Bench", product.bench)
	if bench.status != "Active":
		frappe.throw("This app is temporarily unavailable for new sites")
	site = frappe.get_doc(
		{
			"doctype": "Site",
			"subdomain": service.requested_name,
			"domain": product.domain,
			"team": service.team,
			"bench": bench.name,
			"server": bench.server,
			"group": bench.group,
			"cluster": bench.cluster,
			"free": 0,
			"subscription_plan": product.site_plan,
			"esafe_service": service.name,
			"apps": [{"app": row.app} for row in product.apps],
		}
	)
	if service.environment in ("Development", "Beta"):
		site._update_configuration(
			{"mute_emails": True, "pause_scheduler": True, "allow_tests": True}, save=False
		)
	with operation_flag("esafe_provisioning"):
		site.insert(ignore_permissions=True)
	return site
