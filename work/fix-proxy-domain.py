import frappe
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
proxy=frappe.get_doc("Proxy Server","cloud.esafepos.com")
if "cloud.esafepos.com" not in {row.domain for row in proxy.domains}:
 proxy.append("domains",{"domain":"cloud.esafepos.com"});proxy.save(ignore_permissions=True);proxy.add_comment("Info","Registered cloud.esafepos.com for ESAFE customer and sandbox site routing.");frappe.db.commit()
print("Proxy:",proxy.name,proxy.status,"served domains:",[row.domain for row in proxy.domains])
frappe.clear_cache();frappe.destroy()