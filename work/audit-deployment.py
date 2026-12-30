import frappe,json
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/press-bench/sites")
frappe.connect()
for dt,fields in [("Site",["name","status","bench"]),("Bench",["name","status","group","candidate","build","docker_image","port_offset","staging"]),("Release Group",["name","title","team","enabled"]),("Server",["name","status","database_server","proxy_server","cluster"]),("Root Domain",["name"]),("Site Plan",["name","enabled"]),("Team",["name","user","enabled"])]:
 print(dt,json.dumps(frappe.get_all(dt,fields=fields),default=str))
frappe.destroy()