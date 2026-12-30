import frappe,json
frappe.init(site="cloud.esafepos.com",sites_path="/home/frappe/esafe-cloud-bench/sites");frappe.connect()
print(json.dumps(frappe.get_all("Agent Job Step",filters={"agent_job":"rcq7iarsqk"},fields=["step_name","status","duration"],order_by="creation"),default=str))
frappe.destroy()