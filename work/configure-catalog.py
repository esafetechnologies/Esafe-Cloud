import frappe,json
from pathlib import Path
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
plan_name="ESAFE Internal Hosting"
if not frappe.db.exists("Site Plan",plan_name):
 plan=frappe.copy_doc(frappe.get_doc("Site Plan","ESafe Starter"));plan.plan_title=plan_name;plan.price_usd=0;plan.price_inr=0;plan.dedicated_server_plan=1;plan.private_benches=1;plan.offsite_backups=0;plan.insert(ignore_permissions=True,set_name=plan_name)
name="ESAFE ERPNext 16"
product=frappe.get_doc("ESAFE App",name) if frappe.db.exists("ESAFE App",name) else frappe.new_doc("ESAFE App")
product.update({"title":name,"runtime":"Frappe","published":1,"description":"Managed ERPNext 16 by the ESAFE team. LKR 8,500 monthly, or LKR 78,000 billed annually (LKR 6,500 per month). Customization and AI usage are quoted and charged separately. Contact the ESAFE team for all customization and AI services.","repository_url":"https://github.com/esafetechnologies/esafeerp.git","bench":"bench-0001-000006-cloud","site_plan":plan_name,"domain":"cloud.esafepos.com","apps":[{"app":"frappe"},{"app":"erpnext"},{"app":"esafepos"}],"prices":[{"currency":"LKR","interval":"Monthly","amount":8500},{"currency":"LKR","interval":"Yearly","amount":78000},{"currency":"USD","interval":"Monthly","amount":27.97},{"currency":"USD","interval":"Yearly","amount":256.71}]})
product.save(ignore_permissions=True)
for channel,bench in [("Beta","bench-0002-000001-cloud"),("Live","bench-0001-000006-cloud")]:
 if not frappe.db.exists("ESAFE Release Track",{"app":name,"channel":channel}):
  track=frappe.get_doc({"doctype":"ESAFE Release Track","app":name,"channel":channel,"bench":bench,"source_app":"erpnext","sandbox_isolation_confirmed":int(channel=="Beta")}).insert(ignore_permissions=True)
  print("Prepared",track.name)
frappe.db.sql("INSERT INTO tabSeries (name,current) VALUES ('bench-',2) ON DUPLICATE KEY UPDATE current=GREATEST(current,2)")
product.add_comment("Info","USD prices set from 1 USD = LKR 334.229723, checked 2026-12-30 at https://fx-rate.org/usd/lkr, plus 10% markup, rounded to cents. Fixed catalog prices; not an automatic exchange-rate feed.")
frappe.db.commit()
print("Catalog published:",[(p.currency,p.interval,p.amount) for p in product.prices])
from press.esafe.releases import create_sandbox
track=frappe.db.get_value("ESAFE Release Track",{"app":name,"channel":"Beta"},"name")
if not frappe.db.get_value("ESAFE Release Track",track,"sandbox_service"):
 print("Internal test site:",create_sandbox(track,"esafe-smoke"))
frappe.db.commit();frappe.destroy()