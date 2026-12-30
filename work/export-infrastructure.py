import frappe,json,os
from pathlib import Path
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/press-bench/sites");frappe.connect()
seeds=[("Root Domain","sites.esafepos.com"),("Root Domain","esafepos.com"),("Server","cloud.esafepos.com"),("Database Server","cloud.esafepos.com"),("Proxy Server","cloud.esafepos.com"),("Release Group","bench-0001"),("Deploy Candidate","deploy-0001-000005"),("Site Plan","ESafe Starter")]
skip={"Site","Bench","Agent Job","Site Update","Deploy","New Bench Queue","Error Log","Activity Log","Communication","File","Scheduled Job Type","User","DocType","Role","Module Def","Workflow","Email Account","Notification","Server Script","Custom Field","Property Setter","Payment Gateway Account","Payment Gateway"}
docs={}
def visit(dt,name):
 if not name or dt in skip or (dt,name) in docs or not frappe.db.exists(dt,name): return
 meta=frappe.get_meta(dt)
 if not (meta.module in frappe.get_module_list("press") or dt in {"Country","Currency"}): return
 doc=frappe.get_doc(dt,name);docs[(dt,name)]=doc.as_dict()
 for part in [doc,*doc.get_all_children()]:
  for field in frappe.get_meta(part.doctype).get_link_fields():
   if field.fieldtype=="Link": visit(field.options,part.get(field.fieldname))
for dt,name in seeds: visit(dt,name)
for dt in ["Press Settings","System Settings"]:
 docs[(dt,dt)]=frappe.get_single(dt).as_dict()
auth=frappe.db.sql("select * from `__Auth` where encrypted=1",as_dict=True)
payload={"docs":list(docs.values()),"auth":auth,"encryption_key":frappe.conf.encryption_key}
p=Path("/root/esafe-infrastructure-export.json");p.write_text(json.dumps(payload,default=str));p.chmod(0o600)
print("Exported",len(docs),"infrastructure records",sorted(set(x[0] for x in docs)))
frappe.destroy()