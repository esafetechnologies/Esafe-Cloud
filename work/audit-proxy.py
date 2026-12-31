import frappe,json
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
for dt,fields in [("Proxy Server",["name","status","domain","cluster"]),("Proxy Server Domain",["parent","domain"]),("Root Domain",["name","enabled","default_proxy_server","default_cluster"]),("Bench",["name","status","group","server","staging"]),("Server",["name","public","proxy_server"]),("ESAFE App",["name","bench","domain","site_plan","published"])]:
 print(dt,json.dumps(frappe.get_all(dt,fields=fields),default=str))
frappe.destroy()