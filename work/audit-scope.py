import frappe,json
from press.utils import get_default_team_for_user
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
print("Default team:",get_default_team_for_user("Administrator"))
for dt,fields in [("Team",["name","user","enabled"]),("Server",["name","team","status","is_server_setup","public","ram"]),("Release Group",["name","team","enabled","title","version"]),("App Source",["name","app","branch","team","enabled","public"]),("Release Group Policy",["name","scope","target","status"])]:
 print(dt,json.dumps(frappe.get_all(dt,fields=fields),default=str))
frappe.destroy()