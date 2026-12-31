import requests,json,re
from pathlib import Path
c=json.loads(Path("/root/esafe-cloud-admin.json").read_text());s=requests.Session();base=c["url"]
s.post(base+"/api/method/login",data={"usr":c["username"],"pwd":c["password"]},timeout=30).raise_for_status()
r=s.get(base+"/esafe-admin",timeout=30);r.raise_for_status()
match=re.search(r'<meta name="csrf-token" content="([^"]+)"',r.text)
valid=bool(match and "{" not in match[1]);print("Staff form token rendered:",valid)
if not valid: raise RuntimeError("Missing staff form token")
r=s.post(base+"/api/method/press.api.esafe_staff.probe_server",json={"server":"cloud.esafepos.com"},headers={"X-Frappe-CSRF-Token":match[1]},timeout=30)
print("Authenticated staff POST:",r.status_code,"Agent reachable:",r.json().get("message",{}).get("agent_reachable"))
print("Guest staff page:",requests.get(base+"/esafe-admin",timeout=30).status_code)
print("Guest login form:",requests.get(base+"/login",timeout=30).status_code)