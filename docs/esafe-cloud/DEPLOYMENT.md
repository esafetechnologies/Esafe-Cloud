> Current production state and the authorized clean replacement are recorded in [PRODUCTION-STATUS.md](PRODUCTION-STATUS.md). The preservation section below describes the previous installation.

# Validation and deployment runbook

## Preserve the existing server

The inspected Hetzner checkout runs `master`, not the local feature branch. It
contains analytics and request-override edits from earlier work. Capture the
revision, Git diff and configuration securely before any rollout. Do not commit
credentials, reset the server's working tree, or overwrite those edits. Review
the difference from the development base and integrate only a validated release.

Keep an offsite backup of the Press database, site configuration and encryption
key, plus customer databases/public/private files and application configuration.
Verify a restoration into an isolated environment. Keep DNS, proxy and runtime
versions in the release record. Code rollback does not reverse database changes.

## Test environment

Use a disposable test site explicitly selected by the user, in a separate bench
or equivalent isolated environment. It must not use production Agent servers,
payment keys, mail recipients or customer data. Read `testing-guidelines.md` and
`docs/code/testing/index.md` before executing tests. Prepare test fixtures, then
run the new suite and the affected upstream site/team/client permission suites.

```sh
bench --site <approved-test-site> migrate
bench --site <approved-test-site> run-tests --app press --module press.esafe.test_esafe
```

Test migration, signup/OTP/login/password recovery, client API access boundaries,
two customers, two sites per customer, both currencies and periods, readiness,
failed creation, expired trial, expiry/payment races, bank rejection/approval,
duplicate/late gateway events, manual holds, failed Agent jobs, retry and restore.
Use the real generic dashboard request path when testing existing dashboard
document methods. Never run destructive tests on `cloud.esafepos.com`.

## Install the ESAFE release

Only after tests and backup/rollback checks pass:

1. Select the release branch/tag and record its exact commit. Resolve the two
   server-local fixes before changing the active checkout.
2. Install the declared dependencies in the bench environment.
3. Migrate the Press control site. Stop on migration errors; do not bypass them
   on the production control site.
4. Build the dashboard using `build-guidelines.md` and link the static assets.
5. Configure **ESAFE Cloud Settings** in Desk. Set company/support details,
   published HTTPS terms/privacy links, bank instructions, site limits and invoice
   notice days. Leave cards disabled until gateway validation is complete.
6. Connect GitHub through the existing staff App Source/Release Group workflow.
   Build and deploy approved app versions, then create **ESAFE App** entries with
   active benches, internal resource plans, root domains and app dependencies.
   Set monthly/yearly prices in LKR/USD before publishing. These plans are
   internal capacity/backup settings; clients do not select server tiers.
7. Set `esafe_cloud_enabled` only after validating all required client routes and
   authentication paths in staging. Keep a staff session and recovery path.
8. Restart/reload the appropriate processes, clear caches and verify scheduler,
   workers, Agent connectivity, DNS/TLS, `/cloud`, `/esafe-admin` and `/dashboard`.
9. Add the client link on ESAFEPOS.COM only when onboarding is ready.

## Dodo and document handling

Use test credentials first. Configure the webhook endpoint at
`/api/method/press.api.esafe.dodo_webhook`, with the signing secret stored in the
settings Password field. Use fixed-price **one-time** products matching each
invoice price/currency. Automatic renewal products, variable pricing, discounts
and regional adjustments are not part of the selected billing contract.

Validate tax-inclusive prices and checkout behavior for both currencies. Keep
the ESAFE service invoice/payment record distinct from Dodo's Merchant of Record
transaction document; approve the document/issuer treatment before launch.
Changing a display label does not turn Dodo into direct bank settlement.

Only enable Live after merchant acceptance, supported checkout/payout currencies
and document handling are confirmed. Do not carry sandbox paid-through dates or
sandbox invoices into live customer billing. Reconcile, void or archive disposable
test records explicitly; do not automatically rewrite their payment environment.

## Production monitoring and rollback

Configure log/metric backends: the earlier server chat reported missing monitoring
infrastructure. Confirm alert delivery for failed Agent jobs, failed backups,
restore failures, queue lag, failed expiry enforcement, payment reviews and disk
pressure. Record recovery-time and recovery-point targets before live onboarding.

Verify post-deployment customer and staff access, background jobs, one test site
creation, billing reconciliation and restoration. If release validation fails,
stop onboarding. Preserve incident evidence, revert the code/configuration using
the prepared rollback and restore data only under the reviewed recovery plan.
Turning ESAFE mode off alone is not a rollback for existing ESAFE sites: legacy
billing remains bypassed, and staff must continue managing those sites safely.