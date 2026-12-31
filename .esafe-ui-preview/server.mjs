import http from 'node:http'
import fs from 'node:fs'
import path from 'node:path'
const root = process.cwd()
const rendered = JSON.parse(fs.readFileSync(path.join(root, '.esafe-ui-preview/rendered.json'), 'utf8'))
const at = (days) => new Date(Date.now() + days * 86400000).toISOString()
const services = [
  { name:'demo-store',site:'sunrise-store.cloud.esafepos.com',app:'ESAFE Business OS',status:'Active',currency:'LKR',interval:'Monthly',access_until:at(30),paid_until:at(30),ready_at:at(-7),environment:'Live',team:'demo-team',staff_hold:0 },
  { name:'demo-pos',site:'sunrise-pos.cloud.esafepos.com',app:'ESAFE POS',status:'Trial',currency:'LKR',interval:'Monthly',access_until:at(7),trial_ends_at:at(7),ready_at:at(0),environment:'Live',team:'demo-team',staff_hold:0 },
]
const prices=[{currency:'LKR',interval:'Monthly',amount:8500},{currency:'LKR',interval:'Yearly',amount:78000},{currency:'USD',interval:'Monthly',amount:27.97},{currency:'USD',interval:'Yearly',amount:256.71}]
const products=[{name:'ESAFE Business OS',title:'ESAFE Business OS',description:'Business management, accounting and operations, managed by ESAFE.',domain:'cloud.esafepos.com',prices,runtime:'Frappe',published:1,bench:'demo-live'}, {name:'ESAFE POS',title:'ESAFE POS',description:'Point of sale for your store, backed by the ESAFE team.',domain:'cloud.esafepos.com',prices,runtime:'Frappe',published:1,bench:'demo-live'}]
const invoices=[{name:'EC-INV-DEMO-001',service:'demo-store',site:services[0].site,amount:8500,currency:'LKR',interval:'Monthly',status:'Unpaid',due_at:at(4),team:'demo-team'}]
const checks=[{component:'Outbound email',status:'Missing',detail:'Configure and verify an outgoing Email Account.'},{component:'Card payments',status:'Disabled',detail:'Merchant credentials and verified payment events are required.'},{component:'Metrics',status:'Missing',detail:'Configure a Monitor Server and validate actual scrape data.'},{component:'Log insights',status:'Missing',detail:'Configure the log backend and collectors.'},{component:'AI troubleshooting',status:'Missing',detail:'Configure model, credentials, prompts and consent.'}]
const json=(res,data,status=200)=>{res.writeHead(status,{'Content-Type':'application/json','Cache-Control':'no-store'});res.end(JSON.stringify(status===200?{message:data}:{exc:'PreviewError',_server_messages:JSON.stringify([JSON.stringify({message:data})])}))}
const server=http.createServer(async(req,res)=>{
 const url=new URL(req.url,'http://127.0.0.1:18765')
 try{
 if(url.pathname.startsWith('/assets/press/esafe/')){
  const name=url.pathname.slice('/assets/press/esafe/'.length)
  if(!/^[a-zA-Z0-9.-]+$/.test(name)){res.writeHead(404);res.end();return}
  const source=fs.readFileSync(path.join(root,'press/public/esafe',name))
  res.writeHead(200,{'Content-Type':name.endsWith('.css')?'text/css':'text/javascript','Cache-Control':'no-store'});res.end(source);return
 }
 if(url.pathname.startsWith('/api/method/')){
  const method=url.pathname.split('.').at(-1);let payload={};let body='';for await(const chunk of req)body+=chunk;if(body)payload=JSON.parse(body)
  const staff=url.pathname.includes('esafe_staff.')
  if(method==='account'){json(res,{full_name:'Demo workspace',email:'demo@example.test',support_email:'support@example.test',services,invoices_due:invoices.filter(x=>x.status==='Unpaid').length,test_mode:true,card_enabled:false,bank_lkr:'LOCAL PREVIEW ONLY — synthetic bank instructions',bank_usd:''});return}
  if(method==='catalog'){json(res,products);return}
  if(method==='invoice_list'){const selected=url.searchParams.get('service');json(res,{invoices:invoices.filter(x=>!selected||x.service===selected),has_more:false});return}
  if(method==='update_profile'){json(res,{full_name:payload.full_name});return}
  if(method==='create_site'){const item={name:'demo-created',site:`${payload.site_name}.cloud.esafepos.com`,app:payload.app,status:'Creating',currency:payload.currency,interval:payload.interval,environment:'Live',team:'demo-team'};services.push(item);json(res,item);return}
  if(method==='provisioning_progress'){json(res,{stage:'Provisioning',status:'Creating',ready:false,elapsed_seconds:18,jobs:[{stage:'New Site',status:'Running'}],message:'Local UI preview only: a synthetic site is being prepared. No hosting request was sent.'});return}
  if(method==='bank_transfer'){invoices[0].status='Transfer Pending';json(res,{status:'Transfer Pending'});return}
  if(staff&&method==='overview'){const query=(url.searchParams.get('search')||'').toLowerCase();json(res,{counts:{sites:services.length,transfers:invoices.filter(x=>x.status==='Transfer Pending').length,reviews:0},services:services.filter(x=>`${x.name} ${x.site} ${x.app}`.toLowerCase().includes(query)),transfers:invoices.filter(x=>x.status==='Transfer Pending'),payment_reviews:[]});return}
  if(staff&&method==='infrastructure_status'){json(res,{checks,servers:[{name:'demo-host',status:'Active',cluster:'Demo region'}],failed_jobs:[],scope:'Local synthetic configuration fixtures. Remote health is not probed.'});return}
  if(staff&&method==='workspace'){const section=url.searchParams.get('section');const rows=section==='apps'?products:section==='billing'?invoices:section==='servers'?[{name:'demo-host',status:'Active',cluster:'Demo region',team:'demo-team'}]:section==='deployments'?[{name:'demo-build',group:'demo-group',status:'Success',creation:at(-1)}]:[];json(res,{rows,has_more:false});return}
  if(staff&&method==='server_detail'){json(res,{benches:[{name:'demo-live',status:'Active',group:'demo-group'}],sites:services,recent_backups:[],limits:'Local preview data only. No remote resources were queried.'});return}
  if(staff&&method==='probe_server'){json(res,'Live Agent probes are disabled in the local UI preview.',400);return}
  json(res,'This preview does not perform live payments, account changes or infrastructure actions.',400);return
 }
 const mode=url.pathname.startsWith('/esafe-admin')?'staff':url.searchParams.get('guest')==='1'?'guest':'client'
 const html=rendered[mode].replace('</body>','<div style="position:fixed;bottom:8px;right:12px;background:#172b3a;color:#fff;padding:5px 9px;font:11px system-ui;z-index:1000;border-radius:4px">Local UI preview · synthetic data</div></body>')
 res.writeHead(200,{'Content-Type':'text/html','Cache-Control':'no-store'});res.end(html)
 }catch(error){json(res,'Local preview error: '+error.message,500)}
})
server.listen(18765,'127.0.0.1',()=>process.stdout.write(`UI preview PID ${process.pid} at http://127.0.0.1:18765/cloud\n`))
