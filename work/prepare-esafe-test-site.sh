set -euo pipefail
umask 077
cd /home/frappe/esafe-cloud-bench
export PATH=/opt/esafe-node-24/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
runuser -u frappe -- env PATH="$PATH" bench setup supervisor --yes
python3 - <<'PY'
import pathlib,re,json,secrets,os
p=pathlib.Path('config/supervisor.conf');s=p.read_text();s=re.sub(r'autostart\s*=\s*(true|True)','autostart=false',s);p.write_text(s)
p=pathlib.Path('/root/esafe-test-credentials.json')
if not p.exists():
 p.write_text(json.dumps({'admin_password':secrets.token_urlsafe(28),'db_setup_password':secrets.token_urlsafe(28)}));p.chmod(0o600)
PY
ln -sf /home/frappe/esafe-cloud-bench/config/supervisor.conf /etc/supervisor/conf.d/esafe-cloud-bench.conf
supervisorctl reread
supervisorctl update
supervisorctl start esafe-cloud-bench-redis:
DBPASS=$(python3 -c 'import json;print(json.load(open("/root/esafe-test-credentials.json"))["db_setup_password"])')
ADMINPASS=$(python3 -c 'import json;print(json.load(open("/root/esafe-test-credentials.json"))["admin_password"])')
mariadb -e "CREATE USER IF NOT EXISTS 'esafe_setup'@'localhost' IDENTIFIED BY '$DBPASS'; GRANT ALL PRIVILEGES ON *.* TO 'esafe_setup'@'localhost' WITH GRANT OPTION;"
runuser -u frappe -- env PATH="$PATH" bench new-site test_esafe_cloud --db-root-username esafe_setup --db-root-password "$DBPASS" --admin-password "$ADMINPASS" --mariadb-user-host-login-scope localhost
mariadb -e "DROP USER 'esafe_setup'@'localhost';"
runuser -u frappe -- env PATH="$PATH" bench --site test_esafe_cloud install-app press
runuser -u frappe -- env PATH="$PATH" bench --site test_esafe_cloud set-config allow_tests true --parse
runuser -u frappe -- env PATH="$PATH" bench --site test_esafe_cloud disable-scheduler
runuser -u frappe -- env PATH="$PATH" bench use test_esafe_cloud
printf 'ESAFE_TEST_SITE_READY\n'

