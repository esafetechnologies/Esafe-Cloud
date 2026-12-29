import frappe,json
frappe.init(site='cloud.esafepos.com',sites_path='/home/frappe/press-bench/sites');frappe.connect()
for dt,fields in [('Site',['name','status','bench']),('Bench',['name','status','group']),('GitHub Installation',['name','account_login','enabled'])]:
 print(dt,json.dumps(frappe.get_all(dt,fields=fields,limit_page_length=15),default=str))
print('Current control-panel apps:',frappe.get_installed_apps())
s=frappe.get_single('Press Settings')
print('GitHub App:',s.github_app_public_link or 'not configured')
frappe.destroy()
