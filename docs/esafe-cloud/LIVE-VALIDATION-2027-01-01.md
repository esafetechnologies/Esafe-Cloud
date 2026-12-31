# Hetzner deployment and end-to-end verification

Verified on 1 January 2027, Sri Lanka time. Control site:
`cloud.esafepos.com`, bench `/home/frappe/esafe-cloud-bench`.

## Deployed release

The server fast-forwarded from `96a1607` through `b0f7aa31c`, then received
the live-test fixes `828cc792a`, `76f386c56` and `47c69e3f6`. Application code
is deployed at `47c69e3f6`. The branch remains `develop`.

Control and test-site migrations completed successfully. `bench build --app
press` completed, including the corrected deploy-dialog assets. Web, Socket.IO,
scheduler and both control-plane workers were running after rollout.

The pre-rollout database/files backup is
`sites/cloud.esafepos.com/private/backups/20270101_005314-*`. Database gzip and
file archive integrity checks passed. Restricted configuration copies and
rollout logs are under `/root/esafe-rollout-b0f7aa31c`. Restoration was not
performed during this check.

## Bugs found and fixed during the live process

1. Press rejected Frappe's one-time login route before key validation. The exact
   framework route is now allowed; the single-use key is still checked by Frappe.
2. The legacy deploy API returned a build ID, but the dialog opened a Release
   Pipeline with that ID. An opt-in metadata response now identifies the actual
   record type and the dialog selects its matching route. Existing string API
   callers remain compatible.
3. The published `ESAFE ERPNext 16` catalog entry pointed at the archived
   `bench-0001-000006-cloud`. Its target was repaired to the active
   `bench-0001-000002-cloud` in the same Real Clients group. Pricing was unchanged.
4. Missing outgoing email caused inline invoice mail to roll back readiness,
   the trial timestamp and invoice creation. Notification is now queued after
   commit. Its delivery failure is a separate visible background-job failure;
   it no longer resets a working site to Creating. Successful reconciliation
   clears the specific recovered reconciliation error.

## Actual hosting workflow

An isolated **ESAFE Deployment Verification** group, `bench-0003`, was prepared
from the Testing group's Frappe/EBOS sources. Existing groups' apps and source
branches were unchanged.

The live staff app picker offered the compatible configured source
`SRC-esafepos-001` (EsafeSolutions/Esafe-NewGenPOS, main). Submitting the audited
addition succeeded, and the classic bench Apps view displayed ESAFE POS.

The dashboard started build `hpj2g96vba`, candidate `deploy-0003-000001`.
The staff progress panel advanced automatically from 18/21 to 19/21 recorded
steps, with changing app-install output, then to 21/21. Final build status is
Success; bench provisioning separately reports Success. New Bench job
`l0lrf6kqkb` succeeded and `bench-0003-000001-cloud` became Active.

The corrected direct build view displayed real steps and output, then Success.
Its fresh browser console check returned no errors or warnings. The metadata
handoff has a regression test; the initial live deployment was started before
that fix and its final direct view was verified after deployment of the fix.

### Site on the new app-addition bench

`e2e-bench-0101.cloud.esafepos.com` was created through the standard Site
controller on `bench-0003-000001-cloud`, using the existing internal resource
plan. It is an internal/free clean verification site, with email and scheduler
disabled before creation. It has no customer subscription.

New Site job `n6ramnvmn5` and Add Site to Upstream job `n6s8kco1s3` succeeded.
The site is Active and its HTTPS login returns 200. Inside the running container,
`list-apps` confirmed Frappe **16.69.1**, EBOS/ERPNext **16.64.2** and ESAFE POS
**8.0.50** installed on the site's database.

### Client portal trial

The browser selected the published app, entered `e2e-portal-0101`, reviewed
LKR/monthly pricing and submitted Create site. The request succeeded. Its live
dialog progressed from Undelivered/Pending provisioning jobs to **Ready**, with
both jobs Success. The site is Active on the existing Real Clients bench and
its HTTPS login returns 200. Email and scheduler were disabled for this clean
verification site after provisioning.

Service `kc2k1ikm4l` is Trial with no operation error. Readiness was recorded at
`2027-01-01 01:12:54.232287`; expiry is `2027-01-08 01:12:54.232287`, exactly
604800 seconds later. Invoice `EC-INV-2027-00001` exists once, is Unpaid for
LKR 8500, and is visible in the client invoice page with that site's address.
No card or bank payment was made. Its currently deployed apps remain Frappe
16.69.1, ERPNext 16.64.1 and ESAFE POS 8.0.48; this test did not migrate existing
sites to the verification bench's newer apps.

## Automated checks

The user-selected `test_esafe_cloud` site passed:

- `press.esafe.test_deployment`: 5 tests, including login-route and legacy
  response compatibility regressions.
- `press.esafe.test_catalog`: 7 tests.
- `press.esafe.test_esafe`: 34 tests, including readiness/invoice preservation
  when email is unavailable and prevention of duplicate invoices.

Total: **46 passing tests** across these focused modules. Changed Python files
passed focused Ruff checks. The public client portal returned 200; anonymous
staff API access returned 403.

Browser screenshots are in `design/live-*.jpg`, including running/completed
build stages, provisioning, readiness and the actual site invoice.

## Retained resources and remaining work

Both clean sites and the verification group/bench are retained for staff review.
They were not promoted as a validated ERP release. The portal trial will follow
the configured expiry/pause rules; no extension or payment was fabricated.

Old disposable Docker build cache and one unused failed-build image were
reclaimed; running images, tenant data and backups were preserved. Final disk
check showed approximately 11 GB free on the 75 GB filesystem. Additional
production capacity and monitoring still need operator planning.

Outgoing email, approved terms/privacy/support information and live Dodo merchant
configuration remain launch dependencies. Invoice email delivery is still
unavailable until an outgoing account is configured and failed notifications
are retried. Payment checkout, ERP business transactions, backup restoration,
failover and load testing were not validated by this hosting smoke test.
