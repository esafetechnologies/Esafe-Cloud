# ESAFE CLOUD plan book

This book records decisions, implementation status, validation and deployment.
Update it with every feature, fix, migration and release. Never label written code
as tested or deployed without the corresponding evidence.

- Product plan: https://chatgpt.com/space/page_390b4f7a905c8191927048ba2e9352e4
- Shared release tracker: https://chatgpt.com/space/page_86c346dd4644819189b9da822c5774e1
- Research: https://chatgpt.com/space/page_dc4eaec32bc88191ad231015d0cf949d
- Implementation branch: `feat/esafe-cloud`.
- Base: upstream `frappe/press` develop, `d41d7ab81`.
- Product version: `press.esafe.__version__ = 0.1.0-dev`.

## Server baseline

Read-only inspection on 2026-12-29 confirmed the existing Hetzner Press checkout
at `/home/frappe/press-bench/apps/press` runs `master` at `20f3be8`. It has
uncommitted changes in `press/api/analytics.py` and `press/overrides.py`. Preserve
and reconcile these changes during rollout; never reset or replace this checkout
blindly. The existing control site is `cloud.esafepos.com`, with Python 3.11.18.
No ESAFE changes have been deployed. No Frappe integration tests have been run.
The repository requires the user to select a test site before running tests.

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

All written features above are **unreleased and awaiting runtime validation**.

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
