# ESAFE CLOUD deployment

## Latest verified checkpoint — 1 January 2027

Application code is deployed through `47c69e3f6` on `develop`. The active Real
Clients bench is `bench-0001-000002-cloud`; Testing is
`bench-0002-000003-cloud`. The published catalog target now uses the active
Real Clients bench. The older defaults and observations below are historical.

The isolated `bench-0003-000001-cloud` verification bench is Active with Frappe
16.69.1, EBOS/ERPNext 16.64.2 and ESAFE POS 8.0.50. Its clean internal site and
a separate client-portal trial both completed provisioning. No existing sites
were migrated to the verification bench. Progress, invoice and 46 regression
checks are recorded in [live validation](LIVE-VALIDATION-2027-01-01.md).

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
## Proxy, ownership and Version 16 policy repair

`cloud.esafepos.com` is registered in the active Proxy Server's **domains** child table. Setting only Root Domain.default_proxy_server is insufficient for the generic Add Site flow.

The canonical enabled Administrator team is `jma7ltkna6`. The imported server, both release groups, benches and related release/source records use that team. The duplicate imported Administrator team is disabled so a fresh dashboard session cannot silently select an empty owner scope.

The existing host is marked as unified and private to that internal team. Its disabled-for-purchase **ESAFE Unified Host** Server Plan records the measured 4 vCPU, 7,741 MiB RAM and 75 GiB filesystem; it does not provision another machine or replace external Hetzner billing.

The active **ESAFE ERPNext Version 16** Release Group Policy has scope **Frappe Version**, target **Version 16**. It adds Frappe and ERPNext from the installed version-16 App Sources on bench creation and installs them on site creation. It does not force updates of existing benches.

`demo.cloud.esafepos.com` is active on Real Clients with Frappe 16.68.0, ERPNext 16.64.1 and ESAFE POS 8.0.48. It uses the ESAFE app's internal resource plan and normal seven-day customer trial. ERP company setup remains a user action. Four-character business addresses such as `demo` are supported in ESAFE mode; the upstream minimum stays unchanged outside that mode.

Add Site automatically pairs a group's single owned server with that server's cluster. Three-package selector configuration from develop is preserved; its resource profiles still require approved limits before enabling the restriction.
