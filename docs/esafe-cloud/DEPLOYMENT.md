# ESAFE CLOUD deployment

Production control panel: https://cloud.esafepos.com/cloud
Staff management: https://cloud.esafepos.com/esafe-admin

The server checks out the committed `develop` branch. Pushing code does not automatically deploy it. The control-plane bench is `/home/frappe/esafe-cloud-bench`; its dedicated framework test site is `test_esafe_cloud` with scheduling and email disabled.

## Hosting defaults

| Purpose | Release group | Bench |
| --- | --- | --- |
| Real Clients | `bench-0001` | `bench-0001-000006-cloud` |
| Testing | `bench-0002` | `bench-0002-000001-cloud` |

Both hosting benches contain Frappe 16.68.0, ERPNext 16.64.1 and ESAFE POS 8.0.48. They run separate containers and databases on the same physical server; they share CPU, memory and disk capacity.

The ESAFE ERPNext 16 catalog product assigns customer sites to Real Clients automatically. Clients provide a business-name slug for every new site; its address is `<business-name>.cloud.esafepos.com`. The client portal has no server or bench picker. Staff retain infrastructure management permissions.

A Beta release track targets Testing, and Live targets Real Clients. The internal provisioning smoke test is `esafe-smoke.cloud.esafepos.com`; its email and scheduler are disabled. It is not a customer subscription or a human acceptance-test approval.

## Catalog pricing

| Currency | Monthly | Yearly, paid upfront |
| --- | ---: | ---: |
| LKR | 8,500 | 78,000 |
| USD | 27.97 | 256.71 |

The annual LKR price is equivalent to LKR 6,500 per month. Customization and AI usage are separately quoted and charged through the ESAFE team.

USD prices were set using 1 USD = LKR 334.229723 from https://fx-rate.org/usd/lkr on 2026-12-30, multiplied by 1.10 and rounded to two decimals. Prices are stored catalog amounts, not an automatic exchange-rate feed.

## Replacement and recovery

The previous `/home/frappe/press-bench`, previous tenant runtime and archived tenant files were removed after verifying backups. Their databases were dropped. Encrypted infrastructure connection settings and existing ERP application image/release metadata were reused in a fresh control-panel database; old tenant and billing records were not imported.

Restricted backups are retained at `/root/esafe-final-backups`, including SQL dumps, files, original configuration, and compressed old runtimes. The registry and hosting agent remain necessary components of ESAFE CLOUD.

Wildcard DNS is `*.cloud.esafepos.com`, A record 5.222.171.185, DNS only. The certificate covers the dashboard and wildcard. Its renewal deploy hook updates the agent certificate and the ESAFE control-plane certificate record.

## Verification and remaining configuration

The focused ESAFE suite passes 20 tests. Public HTTPS, Administrator login, staff management, the business-name prompt, and denial of guest server API access were checked. The control plane uses Frappe 15 for compatibility with Press dependencies; the hosted ERP applications use version 16.

Public registration requires the operator's approved terms/privacy URLs and an outbound email account. Card checkout requires merchant credentials and approval; bank transfer instructions and support contact details also remain operator configuration. These values are not invented or populated with live payment credentials during deployment.