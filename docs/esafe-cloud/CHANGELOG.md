# ESAFE CLOUD changes

## 0.1.0-dev — unreleased

### Verified on Hetzner

- Real ESAFE POS source addition, image build, Active verification bench and
  clean site creation; browser-observed automatic deployment/setup progress.
- Client portal trial creation and exactly one per-site invoice; 46 focused
  regression tests pass. See `LIVE-VALIDATION-2027-01-01.md`.
- Fixed legacy deploy response routing, one-time login route access and a stale
  catalog provisioning target. Invoice mail now runs after commit so missing
  email cannot roll back site readiness or the trial clock.

### Added

- Separate responsive client/staff navigation, reviewed site creation and
  per-site invoice filtering, with researched UI references and validation log.
- Staff deployment step/output viewer and compatible GitHub App Source picker.
- Direct-build live event subscriptions, periodic refresh and visible failures.
  Image-build success no longer implies successful bench deployment.

- Three configurable ESAFE hosting package slots and optional plan-picker
  restriction; existing plans/subscriptions are preserved. Package specifications
  and live configuration remain pending.

- Customer setup-progress dialog with bounded polling, stage/job states and
  delayed-setup messaging; duplicate create requests reuse the existing service.
- Staff server/bench/site maintenance details, recent backup metadata and a
  bounded Agent connectivity probe. Staff hold/release actions record a reason.

- Opt-in ESAFE mode (`esafe_cloud_enabled` in the Press control site's config).
- Separate client portal, signup/email verification, account editing, published
  catalog, site creation/status and per-site invoice/payment views.
- Staff management entry from the main dashboard, transfer approval/rejection,
  extensions, access retries and payment review actions.
- ESAFE settings, catalog/prices/dependencies, services, invoices, payment events
  and checkout-history documents. Credentials use Frappe Password fields.
- Seven-day readiness-based trial, monthly/yearly calendar periods, early-payment
  preservation, per-site expiry and explicit staff holds.
- Dodo one-time card checkout and SDK signature verification; recurring Dodo
  products are refused. Bank references alone never confirm payment.
- Regression suite for calendar boundaries, amount validation, ownership,
  staff actions, billing isolation, idempotence and retention.
- Versioned plan book, deployment runbook and issue/release tracking rules.
- Development/Beta/Live tracks for ESAFE ERP, clean internal sandbox provisioning,
  no customer billing in sandboxes, version manifests and reviewed promotion.
- Staff configuration report for missing metric/log/AI setup, recorded server
  states and recent failed Agent jobs; expanded operations and app-delivery plan.

### Changed

- Aligned site-address input limits with Press's 5–32 character rule.
- ESAFE staff sidebar uses ESAFE branding; legacy billing banners and automatic
  team-billing requests are suppressed when ESAFE mode is enabled.
- Fresh app installation now creates ESAFE custom fields, as migration does.
- Staff identity requires explicit ESAFE management authority in addition to
  System User status; legacy customer roles do not bypass portal restrictions.
- Staff holds pause access through native Agent jobs and survive confirmed
  payments; disabled accounts cannot be released from their hold.
- Access reconciliation waits for an in-flight pause/resume before issuing the
  opposite operation. Retries refuse pending jobs and preserve staff/account holds.
- Bank approval rejects blank/invalid receipt references and blank reasons.
- Readiness checks cover policy URLs, outbound email, catalog, support, both bank
  currencies and card mode, in addition to monitoring, logs and AI settings.

- Website clients use `/cloud` when ESAFE mode is enabled. Existing staff retain
  the main dashboard and operational tools.
- ESAFE sites do not create legacy usage charges. Team invoice suspension and
  resumption paths exclude managed services where they would mix site billing.
- Managed billing-paused sites are excluded from scheduled archival. Explicit
  administrator deletion is required, including for background deletion paths.
- ESAFE signup sends branded verification mail and records its policy URLs,
  without creating Stripe customers or legacy team invoices.
- Consolidated work on `develop`; removed the temporary feature branch locally
  and remotely while preserving its commits.

### Build fixes

- Removed a fixed deployment-history cutoff and fall back to build history when
  the pipeline list is empty. Runtime browser validation remains pending.

- Corrected Frappe UI's filesystem-root search on Windows through the existing
  dependency patch, resolving an infinite configuration loop.
- Replaced the dashboard's build-time import of private bench JSON with a
  dedicated socket-port boot value.

### Validation

- Ruff static analysis and formatting applied to new Python modules.
- JavaScript syntax checks and Biome checks passed for the client modules at the
  recorded checkpoint; subsequent changes require rechecking.
- `git diff --check` passed at the recorded checkpoint.
- The dashboard production build passed after the recorded Windows/config fixes.
- The dashboard production build passed again with the deployment-history fix
  (3,280 modules); Python 3.11 syntax parsing passed for 37 ESAFE-related files.
- Earlier foundation deployment and its test evidence are recorded separately in
  PRODUCTION-STATUS.md by the Hetzner session. The new follow-up tests have **not**
  been run in this session. These follow-up changes are not deployed; Dodo sandbox
  validation and missing operator configuration remain outstanding.

### Dependencies and gates

- Adds the official `dodopayments==1.132.0` SDK.
- Requires migration to create doctypes and the `Site.esafe_service` link.
- Terms/privacy links, catalog, internal plans, bank instructions and gateway
  settings must be configured. Live card mode requires merchant verification.
- Non-Frappe publishing remains blocked until repositories and deployment
  requirements are reviewed. ERP synchronization remains deferred.
