import frappe,json,requests
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect()
for dt,fields in [("Bench",["name","status","group","port_offset","staging"]),("New Bench Queue",["name","status","bench"]),("Agent Job",["name","job_type","status","bench"]),("Site",["name","status"]),("ESAFE App",["name","title","published","bench","domain"])]:
 print(dt,json.dumps(frappe.get_all(dt,fields=fields,order_by="creation desc",limit=8),default=str))
frappe.destroy()