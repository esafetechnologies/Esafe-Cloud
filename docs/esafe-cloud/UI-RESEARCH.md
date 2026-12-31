# ESAFE CLOUD UI research and implementation specification

The user authorized a complete client/staff UI, with infrastructure managed by
ESAFE. These are implementation references selected for this work, not a claim
of completed customer usability testing or user approval of every visual detail.

## Research applied

| Source | Relevant pattern | ESAFE decision |
| --- | --- | --- |
| [NN/g progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/) | Defer advanced and infrequent controls | Client pages contain apps, sites, invoices, account and help; staff owns servers and deployments |
| [GOV.UK check answers](https://design-system.service.gov.uk/patterns/check-answers/) | Review entered information with a route to correction | Site creation has details and review steps; preserve inputs when returning |
| [GOV.UK task list](https://design-system.service.gov.uk/components/task-list/) | Make incomplete and complete tasks identifiable | Staff readiness separates missing setup from configured services |
| [Vercel projects](https://vercel.com/docs/projects) | Project-scoped deployments, settings and diagnostics | Keep deployment/job identifiers and resource context together for staff |

These patterns inform the UI; they do not establish one universally best design.
Validate the resulting journeys with ESAFE staff and representative customers.

## Visual system

The complete generated references are [client](design/client-concept.png),
[staff](design/staff-concept.png) and [mobile/workflow](design/workflow-concept.png).
They are design references, not runtime UI assets or production customer records.

- True white surfaces; cool-gray canvas `#f5f7f9`; slate text `#172b3a`;
  teal accent `#006b64`; borders `#dce4e8`. No decorative gradients or imagery.
- Fixed desktop sidebar, compact context bar, content header, real count strip,
  table/list sections, restrained help panel and separate task pages.
- System sans/Inter-compatible typography: 14–15px body, 13px navigation/labels,
  32–38px primary heading, 20px section headings. Native controls have explicit
  typography; visible focus rings and reduced-motion support are required.
- Spacing scale 4/8/12/16/24/32; 8px control radius, 10px section radius;
  thin borders and minimal shadow. Outline icons use consistent 18px strokes.
- Mobile navigation collapses into a Menu control; tables scroll within their
  region rather than widening the page; dialogs remain within the viewport.

## Page inventory

| Client route | Task |
| --- | --- |
| `/cloud` | Overview with real site/trial/invoice counts and recent sites |
| `/cloud/sites` | Owned sites, status, access dates, detail and setup progress |
| `/cloud/apps` | Published ESAFE catalog and create/review/provision workflow |
| `/cloud/invoices` | Paginated invoices, optional site filter, separate payments |
| `/cloud/account` | Profile and standard password/account controls |
| `/cloud/help` | Trial/payment guidance and configured ESAFE contact |

The guest `/cloud` page retains registration/email verification, with standard
Frappe login and password recovery. Signup remains disabled without policy URLs.

Staff routes are `/esafe-admin` and `/esafe-admin/{sites,billing,apps,deployments,
servers,maintenance,settings}`. These share a consistent shell and real backend
data. Existing Press/Desk pages handle detailed builds, app sources, invoice
records, server operations, settings and AI conversations. Do not recreate or
bypass their permission checks. Links must point to real routes.

## Workflow and state requirements

- Every screen has loading, empty and error feedback. Empty metrics are not
  healthy status. Counts come from records, not reference-image examples.
- Review the site address, app, currency, period and configured price before
  submission. No credit card is required; trial begins at readiness.
- Invoice actions remain per invoice/site. Do not sum different currencies into
  a misleading balance or offer recurring card debits.
- Bank approval requires verified receipt and a reason. Staff holds/extensions
  and retries keep their existing backend guards and audit records.
- Render user content with text nodes. Do not expose request payloads, API keys,
  backup URLs, server secrets or unrelated accounts through the new UI APIs.
- Direct page links and refresh must work; browser back/forward must preserve
  the page. Navigation state includes accessible current-page indicators.

## Intentional adaptations from generated references

Generated counts, domains, expiry dates, support address and release/version
strings are illustrative and are replaced by real configured/owned values.
Missing support/payment/monitoring configuration is displayed honestly. Tables
expand to real record lengths; no invented financial or uptime charts are added.
The existing E monogram remains code-native, matching the references.

Visual/browser checks and remaining fidelity differences are recorded in the
validation log after implementation. Provider-dependent or Frappe integration
checks require the appropriate running test environment and configuration.
