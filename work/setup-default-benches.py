import frappe,json,os
from pathlib import Path
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
frappe.db.set_single_value("Press Settings","domain","cloud.esafepos.com")
team=frappe.db.get_value("Team",{"user":"Administrator"},"name")
frappe.db.set_single_value("ESAFE Cloud Settings",{"company_name":"ESAFE CLOUD","max_sites_per_team":3,"invoice_notice_days":7,"dodo_environment":"Test","enable_card_payments":0,"live_payments_approved":0,"sandbox_team":team})
group=frappe.get_doc("Release Group","bench-0001")
frappe.db.set_value("Release Group",group.name,{"title":"Real Clients","central_bench":1})
if not frappe.db.exists("Release Group",{"title":"Testing"}):
 test=frappe.copy_doc(group);test.title="Testing";test.central_bench=1;test.insert(ignore_permissions=True,set_name="bench-0002")
else: test=frappe.get_doc("Release Group",frappe.db.get_value("Release Group",{"title":"Testing"},"name"))
for target,candidate_name,staging in [(group,"deploy-0001-000006",0),(test,"deploy-0002-000001",1)]:
 if not frappe.db.exists("Deploy Candidate",candidate_name):
  candidate=frappe.copy_doc(frappe.get_doc("Deploy Candidate","deploy-0001-000005"));candidate.name=candidate_name;candidate.group=target.name;candidate.docstatus=0;candidate.db_insert()
  for child in candidate.get_all_children(): child.parent=candidate_name;child.docstatus=0;child.db_insert()
 if not frappe.db.exists("Deploy",{"candidate":candidate_name}):
  deploy=frappe.get_doc({"doctype":"Deploy","candidate":candidate_name,"group":target.name,"team":team,"staging":staging,"benches":[{"server":"cloud.esafepos.com"}]}).insert(ignore_permissions=True)
  print("Queued",target.title,deploy.name)
p=Path("/home/frappe/agent/nginx/hosts/*.cloud.esafepos.com")
name="*.cloud.esafepos.com"
d=frappe.get_doc("TLS Certificate",name) if frappe.db.exists("TLS Certificate",name) else frappe.new_doc("TLS Certificate")
d.update({"domain":"cloud.esafepos.com","wildcard":1,"provider":"Other","team":team,"status":"Active","rsa_key_size":"2048","certificate":(p/"cert.pem").read_text(),"full_chain":(p/"fullchain.pem").read_text(),"intermediate_chain":(p/"chain.pem").read_text(),"private_key":(p/"privkey.pem").read_text()});d.save(ignore_permissions=True)
frappe.db.commit()
print("Infrastructure ready",frappe.get_all("New Bench Queue",fields=["name","status"]))
frappe.destroy()