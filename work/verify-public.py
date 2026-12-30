import requests,json,pathlib
base="https://cloud.esafepos.com"
cred=json.loads(pathlib.Path("/root/esafe-test-credentials.json").read_text())
s=requests.Session()
r=s.post(base+"/api/method/login",data={"usr":"Administrator","pwd":cred["admin_password"]},timeout=30)
print("Administrator login:",r.status_code,"authenticated:",r.json().get("message")=="Logged In")
r=s.get(base+"/esafe-admin",timeout=30);print("Staff management:",r.status_code)
r=s.get(base+"/cloud",timeout=30);print("Business-name prompt:","Business name for your site address" in r.text,"server selector:",'name="server"' in r.text)
r=requests.get(base+"/api/resource/Server",timeout=30);print("Guest server access:",r.status_code)
r=requests.get(base+"/",allow_redirects=False,timeout=30);print("Homepage:",r.status_code,r.headers.get("Location"))
p=pathlib.Path("/root/esafe-cloud-admin.json");p.write_text(json.dumps({"url":base,"username":"Administrator","password":cred["admin_password"]},indent=2));p.chmod(0o600)