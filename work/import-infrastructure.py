import frappe,json,os
from pathlib import Path
bench=Path("/home/frappe/esafe-cloud-bench")
payload=json.loads(Path("/root/esafe-infrastructure-export.json").read_text())
config=bench/"sites/cloud.esafepos.com/site_config.json"
data=json.loads(config.read_text());data.update(encryption_key=payload["encryption_key"],esafe_cloud_enabled=True,host_name="https://cloud.esafepos.com");config.write_text(json.dumps(data,indent=2))
frappe.init(site="cloud.esafepos.com",sites_path=str(bench/"sites"));frappe.connect();frappe.set_user("Administrator")
for raw in payload["docs"]:
 dt=raw["doctype"]
 if dt in {"Press Settings","System Settings"}:
  frappe.db.set_single_value(dt,{f.fieldname:raw.get(f.fieldname) for f in frappe.get_meta(dt).fields if f.fieldtype not in ("Table","Table MultiSelect","Section Break","Column Break","Tab Break","HTML","Button","Heading")});continue
 doc=frappe.get_doc(raw)
 if frappe.db.exists(dt,doc.name):
  for f in frappe.get_meta(dt).get_table_fields(): frappe.db.delete(f.options,{"parent":doc.name,"parenttype":dt})
  doc.db_update()
 else: doc.db_insert()
 for child in doc.get_all_children(): child.db_insert()
for row in payload["auth"]:
 if (row["doctype"],row["name"]) in {(x["doctype"],x["name"]) for x in payload["docs"]}:
  frappe.db.sql("REPLACE INTO `__Auth` (doctype,name,fieldname,password,encrypted) VALUES (%s,%s,%s,%s,%s)",tuple(row[k] for k in ["doctype","name","fieldname","password","encrypted"]))
frappe.db.commit();frappe.clear_cache()
root=frappe.get_doc({"doctype":"Root Domain","name":"cloud.esafepos.com","default_cluster":"Default","default_proxy_server":"cloud.esafepos.com","dns_provider":"Generic","enabled":1})
if not frappe.db.exists("Root Domain",root.name): root.insert(ignore_permissions=True)
group=frappe.get_doc("Release Group","bench-0001");group.title="Real Clients";group.save(ignore_permissions=True)
settings=frappe.get_single("Press Settings");settings.default_root_domain="cloud.esafepos.com";settings.save(ignore_permissions=True)
frappe.db.commit()
print("Clean control panel configured; sites:",frappe.db.count("Site"),"benches:",frappe.db.count("Bench"))
frappe.destroy()
os.chown(config,1000,1000)