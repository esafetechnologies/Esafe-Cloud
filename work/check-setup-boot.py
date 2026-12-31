import requests,json,re
from pathlib import Path
c=json.loads(Path("/root/esafe-cloud-admin.json").read_text());s=requests.Session()
r=s.post(c["url"]+"/api/method/login",data={"usr":c["username"],"pwd":c["password"]},timeout=30)
r=s.get(c["url"]+"/app/esafe-app",timeout=30)
print("Catalog response:",r.status_code,"setup markers:",re.findall(r'"setup_complete"\s*:\s*(?:true|false|0|1)',r.text))