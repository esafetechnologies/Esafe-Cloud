import json,pathlib,re,subprocess,shutil
root=pathlib.Path("/root/esafe-final-backups")
subprocess.run(["gzip","-t",str(root/"old-installation.tar.gz")],check=True)
paths=[pathlib.Path("/home/frappe/press-bench"),pathlib.Path("/home/frappe/benches/bench-0001-000005-cloud"),pathlib.Path("/home/frappe/archived")]
old_config=paths[0]/"sites/cloud.esafepos.com/site_config.json"
tenant_config=paths[1]/"sites/esafeerp.sites.esafepos.com/site_config.json"
dbs=[json.loads(p.read_text())["db_name"] for p in [old_config,tenant_config]]
protected=[json.loads(p.read_text())["db_name"] for p in pathlib.Path("/home/frappe/esafe-cloud-bench/sites").glob("*/site_config.json")]
assert not set(dbs)&set(protected)
subprocess.run(["tar","-czf",str(root/"old-active-tenant-runtime.tar.gz"),"-C","/home/frappe/benches","bench-0001-000005-cloud"],check=True)
subprocess.run(["gzip","-t",str(root/"old-active-tenant-runtime.tar.gz")],check=True)
for db in dbs:
 assert re.fullmatch(r"_[a-z0-9]+",db)
 subprocess.run(["mariadb","-e",f"DROP DATABASE `{db}`;"],check=True)
 subprocess.run(["mariadb","-e",f"DROP USER IF EXISTS '{db}'@'localhost', '{db}'@'%', '{db}'@'172.17.0.%';"],check=True)
subprocess.run(["docker","rm","bench-0001-000005-cloud"],check=True)
for path in paths:
 assert path.resolve()==path and path.is_dir()
 shutil.rmtree(path)
p=pathlib.Path("/etc/supervisor/conf.d/press-bench.conf")
if p.is_symlink() or p.exists(): p.unlink()
(root/"removed-resources.json").write_text(json.dumps({"databases":dbs,"directories":[str(p) for p in paths]},indent=2))
for p in root.glob("*.gz"): p.chmod(0o600)
print("Removed old Press runtime, old tenants and databases; verified backups retained.")