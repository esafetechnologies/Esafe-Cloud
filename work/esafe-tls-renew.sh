#!/bin/bash
set -euo pipefail
if [ "${RENEWED_LINEAGE:-}" != /etc/letsencrypt/live/cloud.esafepos.com-wildcard ]; then exit 0; fi
target_dir='/home/frappe/agent/nginx/hosts/*.cloud.esafepos.com'
install -d -o frappe -g frappe -m 755 "$target_dir"
for cert_file in cert.pem fullchain.pem chain.pem privkey.pem; do
 install -o frappe -g frappe -m 600 "$RENEWED_LINEAGE/$cert_file" "$target_dir/$cert_file"
done
cd /home/frappe/esafe-cloud-bench/sites
runuser -u frappe -- ../env/bin/python /home/frappe/import-esafe-tls.py
nginx -t
systemctl reload nginx