set -euo pipefail
umask 077
export PATH=/opt/esafe-node-24/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
cd /home/frappe/esafe-cloud-bench
DBPASS=$(python3 -c 'import json;print(json.load(open("/root/esafe-test-credentials.json"))["db_setup_password"])')
ADMINPASS=$(python3 -c 'import json;print(json.load(open("/root/esafe-test-credentials.json"))["admin_password"])')
mariadb -e "CREATE USER IF NOT EXISTS 'esafe_setup'@'localhost' IDENTIFIED BY '$DBPASS'; GRANT ALL PRIVILEGES ON *.* TO 'esafe_setup'@'localhost' WITH GRANT OPTION;"
trap 'mariadb -e "DROP USER IF EXISTS '\''esafe_setup'\''@'\''localhost'\'';"' EXIT
runuser -u frappe -- bench new-site cloud.esafepos.com --db-root-username esafe_setup --db-root-password "$DBPASS" --admin-password "$ADMINPASS" --mariadb-user-host-login-scope localhost
runuser -u frappe -- bench --site cloud.esafepos.com install-app press
runuser -u frappe -- bench --site cloud.esafepos.com execute press.esafe.install.after_migrate
runuser -u frappe -- bench --site cloud.esafepos.com disable-scheduler