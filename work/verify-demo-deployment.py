import frappe,json,requests
from pathlib import Path
from press.api.bench import get_release_group_policy_for_bench
from press.api.site import options_for_new
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect();frappe.set_user("Administrator")
for group in ["bench-0001","bench-0002"]:
 options=options_for_new(for_bench=group)
 config=options["versions"][0]["group"]["dedicated_server_config"]
 target=config["dedicated_servers"][0]
 site=frappe.get_doc({"doctype":"Site","group":group,"server":target["name"],"cluster":target["cluster"]})
 site.set_bench_for_server()
 print("Bench placement:",group,config["case"],site.bench,target["name"],target["cluster"])
print("Version 16 policy apps:",[p["app"] for p in get_release_group_policy_for_bench("Version 16")["policies"]])
site=frappe.get_doc("Site","demo.cloud.esafepos.com")
payload={"url":"https://demo.cloud.esafepos.com","username":"Administrator","password":site.get_password("admin_password")}
p=Path("/root/esafe-demo-admin.json");p.write_text(json.dumps(payload,indent=2));p.chmod(0o600)
print("Demo:",site.name,site.status,site.plan)
frappe.destroy()
s=requests.Session();response=s.post(payload["url"]+"/api/method/login",data={"usr":payload["username"],"pwd":payload["password"]},timeout=30)
print("Demo administrator login:",response.status_code,response.json().get("message"))