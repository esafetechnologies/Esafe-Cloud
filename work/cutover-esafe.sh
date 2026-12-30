set -euo pipefail
umask 077
python3 - <<'PY'
from pathlib import Path
p=Path('/etc/nginx/conf.d/press-bench.conf')
s=p.read_text().replace('press-bench','esafe-cloud-bench').replace('127.0.0.1:8001','127.0.0.1:8002').replace('127.0.0.1:9001','127.0.0.1:9002').replace('/live/cloud.esafepos.com/','/live/cloud.esafepos.com-wildcard/')
s=s.replace('location /assets {','location = / { return 302 /cloud; }\n\n\tlocation /assets {',1)
p.with_name('esafe-cloud-bench.conf').write_text(s)
p.rename('/root/esafe-final-backups/old-control-nginx.conf')
p=Path('/home/frappe/esafe-cloud-bench/config/supervisor.conf');p.write_text(p.read_text().replace('autostart=false','autostart=true'))
PY
nginx -t
systemctl reload nginx
supervisorctl stop press-bench-web:
supervisorctl stop press-bench-redis:
supervisorctl reread
supervisorctl update
supervisorctl start esafe-cloud-bench-workers:
cd /home/frappe/esafe-cloud-bench
export PATH=/opt/esafe-node-24/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
runuser -u frappe -- bench --site cloud.esafepos.com enable-scheduler
runuser -u frappe -- bench use cloud.esafepos.com
curl -fsS -o /dev/null https://cloud.esafepos.com/cloud
printf 'ESAFE_CUTOVER_OK\n'