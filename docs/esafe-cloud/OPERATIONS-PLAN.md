# ESAFE CLOUD operations and app delivery

This extends the approved portal and billing plan with the user's reported
Insights, Deploys, server maintenance, AI, GitHub/catalog and slow site-creation
problems. Keep the operational staff dashboard and simplified customer portal.

## Verified baseline

Read-only Hetzner inspection following the screenshots found:

- Server `cloud.esafepos.com` and bench `bench-0001-000005-cloud` are Active.
- Recent build `n13v4p7n0d`, New Bench and Update Site Migrate jobs succeeded.
- No Monitor Server record exists. Local Prometheus and Grafana systemd services
  are inactive; this alone does not inventory containers or external services.
- `Add User to Proxy` job `p25at9d04e` failed. Inspect its redacted step output
  before retrying; do not rerun an unrelated full server setup.
- The ordinary public site-version query returns no choices. The specific
  `bench-0001` query returns Version 16 and the active bench in Default cluster.
  A Site Plan Release Group restriction references this group, excluding it from
  the generic public list. Do not remove resource/plan restrictions blindly.
- Build deployment records exist. The local UI defaults to the newer pipeline
  list and hides build history after a fixed April 2026 cutoff. The UI fix removes
  the cutoff and shows build history when no pipelines exist. Runtime verification
  against the deployed revision is still required.
- The active bench contains sources for ERPNext and ESAFE POS. Actual repository
  identities and compatibility of ESAFE Business OS still need review.

These observations supersede stale screenshot statuses; they are not a claim that
all server features work. Never change status fields merely to make them green.

## Implementation sequence and acceptance

| ID | Work | Acceptance evidence |
| --- | --- | --- |
| EC-014 | Provisioning reliability | Published ESAFE app creates a fresh site; per-stage timings, job IDs, failure and retry are visible; trial begins only at readiness |
| EC-015 | Deployment history and controls | Current builds and pipelines appear; successful and failed deployments expose their actual steps and logs |
| EC-016 | Server monitoring and Insights | Valid Monitor Server and credentials, reachable scrape targets/exporters, real CPU/RAM/disk/bench metrics; log ingestion and request/slow-query queries verified |
| EC-017 | Maintenance workspace | Server/bench/site relationships, capacity, worker/Agent status, recent failed jobs, backups and recovery checks with timestamps |
| EC-018 | AI troubleshooting | Configured provider/model/key, team roles and consent, redacted diagnostics, source/job references, usage limits and auditable actions |
| EC-019 | ESAFE app delivery | Staff connect GitHub, prepare builds for Business OS/POS/custom apps, validate in clean Beta, publish compatible installs to client catalog |

### First: restore reliable provisioning

Reconcile server-local patches before deploying the develop branch. Check workers,
Redis queues, Agent connectivity, callbacks/polling, database/proxy links, root DNS,
wildcard TLS, disk and plan entitlements. Diagnose the failed proxy job. ESAFE's
client flow must select a published catalog app with explicit prepared bench and
internal plan; it must not depend on unrestricted legacy public bench discovery.
Measure queue wait, image readiness, database creation, app installation, migration,
proxy configuration and final HTTP readiness separately. Prebuild approved releases
and avoid rebuilding ERPNext for each signup. Do not promise instant ERP installs.
Retry must preserve one service/site identity and must not duplicate invoices.

### Second: provision monitoring and logs

Use Press's existing Monitor Server provisioning and supported exporters/scrape
configuration. Choose a monitoring host and capacity before provisioning it; the
current 8 GB application host has limited free disk and shares other workloads.
Reconcile the encrypted Grafana credential with the real deployed service; do not
generate a random password solely to silence a dashboard error. Confirm metrics
timestamps and scrape targets. Configure the log backend and collectors separately;
metrics alone do not supply request or slow-query Insights. Keep explicit missing,
unreachable, stale and healthy states. Never substitute empty datasets for health.

The initial staff configuration report is written. It displays recorded servers,
failed Agent job links and missing metric/log/AI settings, without exposing keys.
It does not yet probe remote services or constitute a full maintenance console.

### Third: connect AI troubleshooting

Reuse the existing Troubleshoot conversation, permissions, consent and tools.
The current source supports OpenAI-compatible Chat Completions endpoints via
Press Settings; provider selection is pending. Configure credentials only through
encrypted admin settings, not Git/chat/browser bundles. Fill required prompts and
pricing/usage limits, enable approved internal teams, and validate role boundaries.
Supply redacted server/bench/site/job context and distinguish suggestions from
observed facts. Keep maintenance mutations behind explicit authorized staff actions;
do not let a model run arbitrary root commands. Record model/tool usage and results.

### Fourth: connect Business OS, POS and custom apps

Business OS is the user's ERPNext customization; verify whether it replaces the
`erpnext` repository or is a separate app, plus supported Frappe/ERPNext/Python/Node
versions, dependencies, licenses and migrations. Configure an ESAFE-owned GitHub
App/OAuth integration, repository permissions, signed webhooks and encrypted secrets.
Pin release commits, build required apps into prepared benches, install on clean
demo sites, and validate Business OS/POS flows before publication.

The existing Marketplace screen is a publisher's listing, not proof that upstream
Frappe Cloud's marketplace catalog is synchronized to this self-hosted installation.
Provide an ESAFE-approved catalog from staff-managed GitHub and reviewed community
apps. An app must exist in the bench image before installing on a site. Existing
site installs require ownership, compatibility, backup and migration checks.
Non-Frappe apps remain gated on repository review and need a separate runtime adapter.

## Release record

Keep one source branch, `develop`, with commit IDs and release tags. Update the plan
book, changelog and issue records for each change; record deployment evidence and
rollback separately. No monitoring service, AI provider, new app source or ERP
sandbox has been provisioned by these source changes. Integration test site choice
and repository/provider configuration remain outstanding.

Reference workflows: [Install an app](https://docs.frappe.io/cloud/installing-an-app),
[Custom apps](https://docs.frappe.io/cloud/benches/custom-app),
[Update a bench](https://docs.frappe.io/cloud/benches/updating_a_bench).
