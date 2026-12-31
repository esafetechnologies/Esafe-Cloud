# ESAFE CLOUD plan book

## Hetzner live verification — 1 January 2027

Deployed application code through `47c69e3f6` on `develop`. Completed a real
staff app addition, Docker build, bench provisioning, clean internal site and
client-portal trial creation. Progress advanced automatically and finished with
21/21 steps and an Active bench. The portal trial and per-site invoice were
verified. All 46 focused regressions pass on `test_esafe_cloud`.

Live testing also fixed the legacy build/pipeline routing mismatch, blocked
temporary login route, stale catalog bench target and email failure rolling
back readiness. Exact resources, backup evidence, versions and limitations are
in [the live validation record](LIVE-VALIDATION-2027-01-01.md).

## Client/staff UI and deployment progress checkpoint

Implemented separate client/staff page navigation, reviewed site creation,
per-site invoice filtering, responsive client tables and configuration readiness.
Fixed direct-build event subscriptions and added progress refresh/error feedback.
Added staff recorded-step progress and an administrator app-source picker that
does not require marketplace publication. Image builds and bench provisioning
remain distinct. See [UI validation](UI-VALIDATION.md) and
[UI research](UI-RESEARCH.md) for evidence and remaining integration checks.

After the user selected `test_esafe_cloud`, all three deployment regressions and
the account invoice isolation regression passed against an isolated archive of
`131cd2cf3`. The combined branch build passed. Live deployment and end-to-end
app installation remain unverified; the running server checkout was unchanged.

This book records decisions, implementation status, validation and deployment.
Update it with every feature, fix, migration and release. Never label written code
as tested or deployed without the corresponding evidence.

- Product plan: https://chatgpt.com/space/page_390b4f7a905c8191927048ba2e9352e4
- Shared release tracker: https://chatgpt.com/space/page_86c346dd4644819189b9da822c5774e1
- Research: https://chatgpt.com/space/page_dc4eaec32bc88191ad231015d0cf949d
- Working branch: `develop` (single branch requested by the user).
- Base: upstream `frappe/press` develop, `d41d7ab81`.
- Product version: `press.esafe.__version__ = 0.1.0-dev`.

## Server baseline

**Current state:** the Hetzner deployment session has replaced the original
installation. The active control-plane path is `/home/frappe/esafe-cloud-bench`
and the dedicated Press test site is `test_esafe_cloud`. See
[PRODUCTION-STATUS.md](PRODUCTION-STATUS.md) for deployed versions, hosting benches,
catalog pricing and operator configuration. Read-only checks confirmed the new
path and running services. The observations below describe the earlier baseline.

Read-only inspection on 2026-12-29 confirmed the existing Hetzner Press checkout
at `/home/frappe/press-bench/apps/press` runs `master` at `20f3be8`. It has
uncommitted changes in `press/api/analytics.py` and `press/overrides.py`. Preserve
and reconcile these changes during rollout; never reset or replace this checkout
blindly. The existing control site is `cloud.esafepos.com`, with Python 3.11.18.
No ESAFE changes have been deployed. No Frappe integration tests have been run.
The repository requires the user to select a test site before running tests.

All feature-branch work was preserved in `develop` at `d3e504278` and pushed to
GitHub. The temporary local and remote feature branch and extra worktree were
removed at the user's request. Future work stays on `develop`; use release tags
and the change log for version history. This is source publication, not a server
deployment or a production-readiness claim.

## Agreed behavior

1. ESAFE administrators and staff use the main dashboard. Direct clients use a
   separate `/cloud` account interface, linked from ESAFEPOS.COM.
2. ESAFE staff publish an app catalog. Clients do not select server tiers or
   supply their own repositories. GitHub sources are added by ESAFE later.
3. Each site is billed separately, with one app price per monthly/yearly period
   in LKR or USD. No shared wallet or automatic card debit.
4. Each site receives a no-card seven-day trial from readiness, not submission.
5. Customers manually pay invoices through Dodo or bank transfer. Verified card
   events confirm payment; staff verify bank receipts before approval.
6. Early payment preserves remaining trial/paid days. After expiry, the next
   period starts at payment confirmation (staff approval for bank transfers).
7. Unpaid access pauses at expiry. Payment or a staff extension restores it.
   Security/administrative holds must not be cleared by payment.
8. Retain paused sites and data until an administrator explicitly deletes them.
9. Non-Frappe hosting remains in scope, with its implementation gated on review
   of representative repositories. Docker has not been chosen.
10. ESAFE ERP synchronization is deferred. Cloud billing works independently.

## Feature status

| ID | Feature | Current evidence | Remaining |
| --- | --- | --- | --- |
| EC-001 | Baseline and branch | Source/server revisions inspected; isolated worktree | Test bench, verified backup/restore |
| EC-002 | Client/staff boundary | Opt-in request guard and staff permissions written | Database/API and authentication regression tests |
| EC-003 | Simple client portal | Signup, account, catalog, sites and billing UI written | Browser and responsive validation against a running site |
| EC-004 | Managed app catalog | Catalog, four price combinations, bench/app validation written | Configure GitHub connection, real catalog and resource entitlements |
| EC-005 | Per-site trial/access | Readiness clock, expiry, extensions and job observation written | Concurrent payment/expiry and failed Agent operation tests |
| EC-006 | Site invoices | Internal immutable invoice snapshots and calendar periods written | Database tests, invoice/document and currency verification |
| EC-007 | Dodo | Official SDK integration, verified events and reconciliation written | Merchant approval, test credentials, sandbox/live currency validation |
| EC-008 | Bank payments | Submission and audited approval/rejection actions written | End-to-end staff/ownership tests and bank instructions |
| EC-009 | Retention | Scheduled archival exclusion and explicit admin deletion guard written | Scheduler/account-deletion regression tests |
| EC-010 | Non-Frappe deployment | Publication intentionally blocked until runtime review | Repository review, deploy/update/isolation/restore proof |
| EC-011 | Release reliability | This book, change log, runbook and regression suite written | Run tests; configure alerts and restore drills |
| EC-012 | ERP connector | Deferred | Reopen after initial release |
| EC-013 | ESAFE ERP Development/Beta/Live sandboxes | Track manifests, clean-site controls and promotion gates written | Configure repositories, benches and internal ownership; run validation |
| EC-014 | Reliable site creation | Live public/specific-bench query difference diagnosed | Measure stages, diagnose failed proxy job and validate catalog provisioning |
| EC-015 | Deployment history | Fixed build cutoff and empty-pipeline fallback in source | Browser and integration checks |
| EC-016 | Metrics and log Insights | Live inspection confirms no Monitor Server | Provision monitoring/log services and validate actual data |
| EC-017 | Server maintenance | Staff-only configuration report, recorded servers and failed jobs written | Remote probes, capacity, alerting and recovery validation |
| EC-018 | AI troubleshooting | Existing provider, tools and consent flow reviewed | Provider selection, encrypted credentials, prompts and permission checks |
| EC-019 | Business OS/POS delivery | Existing ERPNext/POS sources observed | Review repositories, configure GitHub and validate app installs |

The earlier foundation is installed as recorded in PRODUCTION-STATUS.md.
Current follow-up changes remain **undeployed and awaiting runtime validation**;
passing earlier tests does not validate later source changes.

## Known risks and open validation

| Risk | Required check |
| --- | --- |
| Existing server differs from development base | Review upstream changes and preserve the two local fixes before release |
| Legacy team-wide suspension/resumption | Paid site A must remain unaffected by unpaid site B |
| Legacy automatic archival and deletion jobs | Simulate expired retention windows; retained ESAFE sites must survive |
| Backup capability tied to internal plans | Configure ESAFE entitlements; restore DB, files and configuration |
| Payment/expiry races and duplicated webhooks | One payment must add exactly one period to the correct site |
| Site status can precede infrastructure completion | Track Agent jobs and expose failed access changes to staff |
| Sandbox and live payments | Never treat a sandbox validation as live merchant/currency approval |
| Old checkout sessions and late payment | Retain checkout-to-invoice mapping; review extra payments without adding periods |
| Source deployment does not configure monitoring | Verify metrics/log pipeline and alert delivery before real clients |
| Timezones | Normalize gateway timestamps; return offset-bearing dates to clients |

## Issues found during implementation

| ID | Problem | Change | Status |
| --- | --- | --- | --- |
| EC-B001 | Frappe UI searches for `/` forever on Windows | Patch filesystem-root detection using `path.dirname` | Build advanced past configuration after fix |
| EC-B002 | Dashboard imports private bench JSON at build time | Send only the socket port in boot data | Production dashboard build passed |
| EC-B003 | Default signup creates Stripe customer and legacy invoice | Isolate ESAFE signup, keep a customer marker and use ESAFE verification email | Written; runtime checks pending |
| EC-B004 | Legacy `Press Admin` is a customer role, not staff authority | Require genuine staff identity and explicit billing/system roles | Written with regression coverage; execution pending |
| EC-B005 | Deploy history hides later builds behind a fixed April 2026 cutoff and defaults to pipelines | Remove cutoff and select build history when no pipelines exist | Written; runtime validation pending |
| EC-B006 | Empty metrics and missing Grafana password | No Monitor Server exists in live records; configuration report exposes missing setup | Infrastructure provisioning pending |
| EC-B007 | Generic new-site wizard has no versions despite active bench | Plan-restricted release group excluded from public query; explicit group query succeeds | Validate ESAFE catalog route and plan entitlements |
| EC-B008 | Add User to Proxy job failed | Recorded job p25at9d04e for investigation | Diagnose redacted step output before retry |
| EC-B009 | Portal accepted 3–40 character site names but Press accepts 5–32 | Align server validation and HTML limits | Regression written; execution pending |
| EC-B010 | Fresh app install omitted ESAFE custom fields until migration | Register custom-field installation after the standard Press install | Runtime install/migration validation pending |
| EC-B011 | Direct service staff hold did not pause infrastructure | Reconcile held services through native suspension, keep holds through payment and audit explicit release | Regression written; execution pending |
| EC-B012 | Legacy customer role on a System User could bypass the client request boundary | Require System User identity plus explicit System Manager or Press Billing Manager authority | Regression written; execution pending |

## Current implementation follow-up

- EC-020: three custom hosting package slots and opt-in plan-picker filtering
  are written. Names/prices/resource limits are awaiting the user's input.
  Existing sites and historical plans are preserved. See [SITE-PACKAGES.md](SITE-PACKAGES.md).

- EC-014: customer setup progress, elapsed time, delayed/failed states and safe
  polling are written. Repeated identical creation requests return the existing
  service under the team lock. Different billing options cannot silently replace it.
- EC-017: staff can inspect server/bench/site relationships and recent backup
  metadata, and initiate a bounded Agent connectivity probe. Raw credentials,
  backup URLs and command output are excluded.
- EC-003: staff sidebar branding now follows ESAFE mode. Legacy Stripe/payment
  banners and their automatic billing requests are suppressed in ESAFE mode.
- Staff hold/release actions require a reason. Payment never clears a staff hold;
  a disabled account cannot have its hold released. Access-job observation is
  limited to relevant configuration/proxy jobs and treats cancellation as failure.
- Catalog publication now validates that its root domain is enabled; sandbox
  creation validates the prepared target's apps, plan and domain too.
- Access operations wait for pending configuration/proxy jobs before changing
  direction; retries preserve holds and refuse jobs still in flight.
- Python lint/format, JavaScript checks and the dashboard build passed for the
  recorded changes. New integration tests are written but not executed in this
  session; the test-site question remains pending.

Read-only configuration checks on the replacement control plane confirmed that
metrics/log backends, the AI model/endpoint/key, outgoing email, terms/privacy URLs
and LKR/USD bank instructions are absent; card checkout is disabled. The provider
field currently says OpenAI. The staff readiness report now exposes these actual
configuration gaps without returning secrets. Configure operator-owned values and
validate them before opening signup or payments; do not invent policy or bank data.

## ESAFE ERP sandbox decision

The expanded operational scope and live findings are recorded in
[OPERATIONS-PLAN.md](OPERATIONS-PLAN.md), including Insights, deploy history,
maintenance, AI troubleshooting and Business OS/POS/custom-app delivery.

The user added a Development → Beta → Live validation workflow for the ERPNext-
based ESAFE ERP app and selected clean demo data. See [ERP-SANDBOX.md](ERP-SANDBOX.md).
No production data is copied. Sandbox release tracks and Git branches are separate
concepts: the single-branch preference remains in place. No sandbox/server changes
have been made yet; configuring repositories and prepared benches remains required.

## Validation record

Static checks are recorded in [CHANGELOG.md](CHANGELOG.md). Frappe tests require
a specifically authorized disposable test site. Do not run tests on the control
site or claim integration coverage from syntax/lint checks.

## Next work

1. Finish static review and frontend build validation.
2. Prepare the user-selected isolated validation environment and migrate schemas.
3. Run `press.esafe.test_esafe` and affected upstream regressions; fix failures.
4. Validate customer and staff browser journeys and sandbox payment scenarios.
5. Reconcile the live `master` checkout and its local changes with the release.
6. Deploy only a tested version with a verified backup and rollback plan.
7. Review app repositories to select and implement non-Frappe hosting.

## Maintenance rules

Each release records feature IDs, source commits, upstream versions, migrations,
configuration changes, validation evidence, known issues, operator and rollback.
Each bug records affected versions, reproduction, impact, root cause, fix,
regression evidence and release. Keep secrets and customer data out of Git.
Staff actions use tracked document versions/comments and payment/job references.
No background monitoring of this book has been configured; maintain it during
active work and update the repository documents with future changes.
