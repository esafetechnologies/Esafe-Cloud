# ESAFE CLOUD changes

## 0.1.0-dev — unreleased

### Added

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

### Changed

- Website clients use `/cloud` when ESAFE mode is enabled. Existing staff retain
  the main dashboard and operational tools.
- ESAFE sites do not create legacy usage charges. Team invoice suspension and
  resumption paths exclude managed services where they would mix site billing.
- Managed billing-paused sites are excluded from scheduled archival. Explicit
  administrator deletion is required, including for background deletion paths.

### Validation

- Ruff static analysis and formatting applied to new Python modules.
- JavaScript syntax checks passed for the initial client modules; final checks
  must be rerun after subsequent changes.
- `git diff --check` passed at the recorded checkpoint.
- Frappe integration tests, frontend/browser validation and Dodo sandbox calls
  have **not** been run. No server rollout has taken place.

### Dependencies and gates

- Adds the official `dodopayments==1.132.0` SDK.
- Requires migration to create doctypes and the `Site.esafe_service` link.
- Terms/privacy links, catalog, internal plans, bank instructions and gateway
  settings must be configured. Live card mode requires merchant verification.
- Non-Frappe publishing remains blocked until repositories and deployment
  requirements are reviewed. ERP synchronization remains deferred.
