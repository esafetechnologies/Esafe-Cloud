import frappe,pathlib
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
p=pathlib.Path("/home/frappe/agent/nginx/hosts/*.cloud.esafepos.com")
d=frappe.get_doc("TLS Certificate","*.cloud.esafepos.com")
d.update({"certificate":(p/"cert.pem").read_text(),"full_chain":(p/"fullchain.pem").read_text(),"intermediate_chain":(p/"chain.pem").read_text(),"private_key":(p/"privkey.pem").read_text()})
d.save(ignore_permissions=True);frappe.db.commit();frappe.destroy()