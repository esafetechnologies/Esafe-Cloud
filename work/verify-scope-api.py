import requests,json,re
from pathlib import Path
c=json.loads(Path("/root/esafe-cloud-admin.json").read_text());s=requests.Session();base=c["url"]
s.post(base+"/api/method/login",data={"usr":c["username"],"pwd":c["password"]},timeout=30).raise_for_status()
r=s.get(base+"/esafe-admin",timeout=30);token=re.search(r'<meta name="csrf-token" content="([^"]+)"',r.text)[1]
for dt in ["Server","Release Group"]:
 r=s.post(base+"/api/method/press.api.client.get_list",json={"doctype":dt,"fields":["name"],"filters":{}},headers={"X-Frappe-CSRF-Token":token},timeout=30)
 print(dt,"API",r.status_code,r.json().get("message"))
r=s.get(base+"/api/method/press.api.bench.get_release_group_policy_for_bench",params={"version":"Version 16"},timeout=30)
print("Policy API",r.status_code,r.json().get("message"))