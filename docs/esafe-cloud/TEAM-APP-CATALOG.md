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
| ESAFE POS | esafepos | EsafeSolutions/Esafe-NewGenPOS, main | Version 16 |

EBOS currently requires Python 3.14 and Frappe 17. ESAFE POS declares Frappe and
ERPNext versions below 17. They cannot currently be installed together on one
compatible bench. Catalog registration does not certify or deploy a build.
Framework 17 runtime dependencies must be prepared and tested before using EBOS.

The Version 16 creation policy includes only Frappe Framework. Adding an optional
app to a bench changes its release group; build and deploy that group before
installing the app on a site. A site can only install apps available on its
deployed bench, and Frappe enforces each app's dependencies.

Existing benches and sites keep their deployed releases. In particular, their
internal erpnext app is not automatically replaced by EBOS when its catalog
title changes. The legacy esafeerp source remains for those deployments but is
not offered as the EBOS catalog source.
