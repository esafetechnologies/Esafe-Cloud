from pathlib import Path
p=Path("/etc/nginx/conf.d/esafe-cloud-bench.conf")
s=p.read_text()
if "location ^~ /assets/press/esafe/" not in s:
 s=s.replace("location /assets {",'location ^~ /assets/press/esafe/ {\n\t\ttry_files $uri =404;\n\t\tadd_header Cache-Control "no-cache";\n\t}\n\n\tlocation /assets {',1)
 p.write_text(s)