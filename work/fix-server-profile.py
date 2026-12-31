import frappe,os,shutil
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
name="ESAFE Unified Host"
plan=frappe.get_doc("Server Plan",name) if frappe.db.exists("Server Plan",name) else frappe.new_doc("Server Plan")
plan.update({"title":name,"description":"Existing unified host hardware; internal metadata only. Hetzner billing remains external.","server_type":"Server","allow_unified_server":1,"enabled":0,"ignore_machine_availability_sync":1,"price_usd":0,"price_inr":0,"vcpu":os.cpu_count(),"memory":int(frappe.db.get_value("Server","cloud.esafepos.com","ram")),"disk":round(shutil.disk_usage("/").total/(1024**3)),"platform":"x86_64","roles":[{"role":"System Manager"}]})
plan.name=name;plan.save(ignore_permissions=True)
frappe.db.set_value("Server","cloud.esafepos.com",{"plan":plan.name,"is_unified_server":1})
frappe.db.commit();frappe.clear_cache()
print("Existing host profile:",plan.vcpu,"vCPU",plan.memory,"MiB RAM",plan.disk,"GiB filesystem; no new machine provisioned")
frappe.destroy()