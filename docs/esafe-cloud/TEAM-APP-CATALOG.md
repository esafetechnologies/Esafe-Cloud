# ESAFE team app catalog

The team catalog contains Frappe Framework, ESAFE Business OS (EBOS), and ESAFE POS.
These are team-owned Draft Marketplace App records, not reviewed public Marketplace
listings. Staff can select compatible sources under a bench's Apps tab using Add App.
Client portal access does not grant infrastructure or app management permissions.

The current sources are:

| Product | Internal app | Repository and branch | Framework |
| --- | --- | --- | --- |
| Frappe Framework | frappe | frappe/frappe, version-16 | Version 16 |
| Frappe Framework | frappe | frappe/frappe, develop | Nightly / 17 |
| ESAFE Business OS (EBOS) | erpnext | esafetechnologies/ebos, develop | Nightly / 17 |
| ESAFE Business OS (EBOS) | erpnext | EsafeSolutions/ebos, ebos/version-16 | Version 16 |
| ESAFE POS | esafepos | EsafeSolutions/Esafe-NewGenPOS, main | Version 16 |

EBOS's `ebos/version-16` branch runs with ESAFE POS on Frappe 16. The verified
Testing deployment uses Frappe 16.68.0, EBOS 16.64.2, ESAFE POS 8.0.50, and
Python 3.14. EBOS develop still targets Frappe 17. Earlier Frappe 16 releases
have not been verified by this deployment.

Demo now runs on Testing bench `bench-0002-000003-cloud`, candidate
`deploy-0002-000003`, build `92bem9n25m`. Pinned commits are:

- Frappe: `1e59ebb8121933131de8bea83d58e8e6c80ac43b`
- EBOS: `6664fdd79955616cdb4954827c3144a29bada0af`
- ESAFE POS: `5bd8cccf34d94411f874c64983f60f1ac4063916`

Validation passed 18 EBOS tests and 13 POS shell/pricing tests. The guest-access
test uses Frappe's user context rather than mocking the session proxy, which
fails with Python 3.14. Test-runner fixtures were removed by restoring Demo's
pre-test dataset and migrating it again before creating approved demo data.

Live checks verified login, both app shells and assets, EBOS's POS launcher,
POS bootstrap, and guest access denial. The ESAFE Demo company uses Sri Lanka
and LKR, with ESAFE Demo Till and a sample service item. One LKR 1,000 cash sale
was submitted, its idempotent retry returned the same invoice, and register
closing consolidated it into a paid Sales Invoice with balanced GL entries.
The demo invoices are `ACC-PSINV-2027-00001` and `ACC-SINV-2027-00001`.

Demo is a Beta/Sandbox service with outbound email and scheduler paused.
Backups are retained under `/root/ebos-v16-backups`, with final Press backup
`tbjb0hlagu`. The Real Clients image was not upgraded or promoted.

The Version 16 creation policy includes only Frappe Framework. Adding an optional
app to a bench changes its release group; build and deploy that group before
installing the app on a site. A site can only install apps available on its
deployed bench, and Frappe enforces each app's dependencies.

Existing benches and sites keep their deployed releases. In particular, their
internal erpnext app is not automatically replaced by EBOS when its catalog
title changes. The legacy esafeerp source remains for those deployments but is
not offered as the EBOS catalog source.
