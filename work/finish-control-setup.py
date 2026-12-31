import frappe
from frappe.desk.page.setup_wizard.setup_wizard import setup_complete
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
s=frappe.get_single("System Settings")
result=setup_complete({"country":s.country or "Sri Lanka","language":"English","timezone":s.time_zone or "Asia/Colombo","currency":s.currency or "LKR","enable_telemetry":s.enable_telemetry})
frappe.db.commit();frappe.clear_cache()
print("Setup result:",result,"complete:",frappe.is_setup_complete())
frappe.destroy()