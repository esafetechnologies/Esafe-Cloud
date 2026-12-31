import frappe,os
from pathlib import Path
from press.utils import get_default_team_for_user
from press.agent import Agent
from press.api.bench import get_release_group_policy_for_bench
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
canonical=get_default_team_for_user("Administrator")
old_teams=frappe.get_all("Team",filters={"user":"Administrator","name":["!=",canonical]},pluck="name")
for dt in ["Server","Database Server","Proxy Server","Release Group","Bench","Deploy","Deploy Candidate","Deploy Candidate Build","App Source","App Release","Root Domain"]:
 if frappe.get_meta(dt).has_field("team"):
  for old in old_teams: frappe.db.set_value(dt,{"team":old},"team",canonical,update_modified=False)
for old in old_teams:
 if not frappe.db.count("Site",{"team":old}) and not frappe.db.count("ESAFE Service",{"team":old}):
  frappe.db.set_value("Team",old,"enabled",0)
server=frappe.get_doc("Server","cloud.esafepos.com")
if not Agent(server.name).ping(): raise RuntimeError("Hosting Agent unavailable")
mem_kib=int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemTotal:")))
frappe.db.set_value("Server",server.name,{"team":canonical,"public":0,"is_server_setup":1,"ram":round(mem_kib/1024,2)})
name="ESAFE ERPNext Version 16"
policy=frappe.get_doc("Release Group Policy",frappe.db.get_value("Release Group Policy",{"policy_name":name},"name")) if frappe.db.exists("Release Group Policy",{"policy_name":name}) else frappe.new_doc("Release Group Policy")
policy.update({"policy_name":name,"scope":"Frappe Version","target":"Version 16","status":"Active"})
policy.set("policies",[])
bench=frappe.get_doc("Bench","bench-0001-000006-cloud")
for row in bench.apps:
 if row.app in {"frappe","erpnext"}: policy.append("policies",{"app":row.app,"source":row.source,"release":row.release,"add_on_creation":1,"install_on_site_creation":1,"for_updates":0})
policy.save(ignore_permissions=True)
frappe.db.commit();frappe.clear_cache(user="Administrator");frappe.clear_cache()
print("Canonical team:",canonical,"server:",server.name,"Agent reachable: True")
print("Policy:",policy.name,policy.status,policy.scope,policy.target)
print("Version 16 policy API:",get_release_group_policy_for_bench("Version 16"))
print("Owned servers:",frappe.db.count("Server",{"team":canonical,"status":"Active"}),"owned bench groups:",frappe.db.count("Release Group",{"team":canonical,"enabled":1}))
frappe.destroy()