# Portal and deployment progress validation

## Implementation checkpoint

The client portal separates Overview, My sites, App catalog, Invoices, Account
and Help. Staff operations separate Overview, Sites, Billing, Apps, Deployments,
Servers, Maintenance and Settings. Advanced Press operations remain available.

The classic build view failed to subscribe to build events because its pipeline
object is absent in direct-build mode. Subscriptions now handle that mode and
status transitions; a five-second refresh fallback and manual refresh expose
connection errors. A successful image build no longer marks deployment complete.

The staff deployment panel reads recorded build steps, redacted output and bench
jobs. It distinguishes image success from bench readiness. It does not fabricate
completion percentages or start infrastructure actions.

The app picker uses configured, compatible App Sources instead of requiring a
published Marketplace App. Adding a source uses existing Press permission and
source checks, records a reason and leaves deployment and site installation as
explicit subsequent operations. Only administrators can submit this action.

## Browser evidence

Local preview used actual templates and assets with synthetic API fixtures;
it performed no live provisioning or payment actions. Desktop screenshots used
1488 × 1058; mobile used a 390 × 844 requested viewport. The browser reported
equal document client and scroll widths (375 pixels), so no horizontal page
overflow was observed on the client overview.

- Client navigation, staff navigation and account/help pages rendered.
- Site review preserved values when returning to edit; synthetic create showed
  setup progress. Invoice filtering remained scoped to one site.
- Deployment progress exposed a failed request with retry and stale-data text.
- Latest deployment-page console inspection returned no errors or warnings.
- Successful live progress polling, app-source submission and remote site
  creation still need integration verification on the chosen test site.

## Reference comparison

Generated references and browser screenshots are stored in `design/`.

| Criterion | Observed result |
| --- | --- |
| Navigation | White sidebar, teal selection and separate client/staff menus retained |
| Layout | Context bar, counts, primary table and lower support panels retained |
| Typography | Desktop heading and navigation sizes increased after first comparison |
| Colour | Teal actions, slate text, light gray canvas and restrained status badges retained |
| Data and copy | Real/configured values replace illustrative domains, counts and support details |
| Responsive behaviour | Client tables become labelled cards; mobile navigation collapses |

Intentional differences: staff counts use one divided strip; staff table text is
denser than the concept; app icons are simple code-native symbols. Empty staff
queues remain empty rather than copying fictional reference incidents.

## Validation limits and release work

The final production frontend build passed (Vite 21.56 seconds, Yarn exit 0).
New Python modules pass focused Ruff checks. The user selected `test_esafe_cloud`.
An isolated archive of `131cd2cf3` was imported through `PYTHONPATH`, leaving the
running Press checkout unchanged. `press.esafe.test_deployment` passed all three
tests; the account invoice isolation regression in `press.esafe.test_esafe`
passed separately. The combined branch frontend build also passed (Yarn exit 0).
These four checks do not validate a full deployment or app installation.
This checkpoint does not certify a production deployment. Monitoring credentials,
email, payment approval, AI configuration and repository-specific app validation
remain separate launch dependencies.
