import frappe
from press.esafe.provisioning import create_service
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
site="demo.cloud.esafepos.com"
if frappe.db.exists("Site",site): print("Existing site:",site,frappe.db.get_value("Site",site,"status"))
else:
 result=create_service("ESAFE ERPNext 16","demo","LKR","Monthly")
 frappe.db.commit();print("Requested:",result)
 print("Resource plan:",frappe.db.get_value("Site",site,"plan"))
frappe.destroy()