import json,requests
from pathlib import Path
c=json.loads(Path('/root/esafe-cloud-admin.json').read_text()); s=requests.Session(); base=c['url']
s.post(base+'/api/method/login',data={'usr':c['username'],'pwd':c['password']},timeout=30).raise_for_status()
for dt in ['Server','Database Server']:
 r=s.get(base+'/api/method/press.api.client.get',params={'doctype':dt,'name':'cloud.esafepos.com'},timeout=30)
 j=r.json(); d=j.get('message') or {}
 print(dt,r.status_code,{k:d.get(k) for k in ['name','status','is_unified_server','is_server_setup']},j.get('exception'))
