# ESAFE ERP development, beta and live tracks

ESAFE ERP is the ERPNext-based app under development. Its app source can remain
on the same `develop` branch used for development; release channels are deployment
environments, not a requirement to create more Git branches. Pin exact commits
and release tags for traceability. Never copy unfinished code straight into live
customer sites.

## Selected data policy

The user chose **clean demo data**, not a copy of a customer database. Create fresh
sites and complete the ERP setup with a clearly named demo company. Add synthetic
sample data only. Do not import production invoices, users, keys, email accounts,
payment settings, personal data or integrations. App-specific demo seeding remains
to configure after the ESAFE ERP repository and release are connected.

## Track setup

In the staff management area, open **ESAFE Release Track** and configure the
ESAFE ERP catalog app's Development, Beta and Live records. For each record choose
the actual installed app name (normally `erpnext` for an ERPNext fork) and a
prepared bench. Existing Press App Sources, Release Groups, Deploy Candidates and
Agent jobs still handle builds and deployment.

Each track records the bench's app/commit manifest and selected App Release.
Changing code or the assigned bench invalidates recorded validation. Keep separate
benches for live and sandbox tracks. Before live customers, prefer separate
servers and test network rules to prevent workload or integration side effects.
The model requires explicit staff confirmation that sandbox credentials and
integrations have been reviewed; this does not itself configure a firewall.

Set **Internal Sandbox Team** in ESAFE Cloud Settings to an enabled staff-owned
team. Use **Create clean sandbox** on Development or Beta. A customer team cannot
own an internal sandbox. Sandbox sites have separate databases, do not receive
customer invoices, and do not enter the seven-day customer trial lifecycle.

New sandbox site configuration includes:

- `mute_emails = true` to suppress normal Frappe email delivery.
- `pause_scheduler = true` to prevent unattended application jobs initially.
- `allow_tests = true` for approved app tests on that sandbox.

These flags do not stop custom code making external HTTP calls. Use test-only
credentials, sandbox payment providers and network restrictions. Enable specific
scheduled tasks only after their outbound effects are reviewed. Development is
an environment name; browser edits are not a replacement for Git version control.

## Validation and promotion

1. Build the selected ESAFE ERP commit into the Development bench through Press.
2. Create/refresh a clean demo site. Validate installation, migration, permissions,
   accounting/POS flows and the specific customization. Record logs and defects.
3. Prepare Beta with the same intended app commits and test with staff/demo users.
4. Record validation evidence on the Beta track. The action records a human test
   attestation; it does not claim to run or pass automated tests.
5. Prepare a separate Live bench containing the exact app commit set validated in
   Beta. **Promote validated Beta** rejects mismatched app commits.
6. Promotion selects the catalog bench for **new sites only**. Existing customers
   are updated separately through Press's reviewed update/migration flow, after
   backup and recovery checks and a suitable update window.

Do not copy a demo database into live to promote code. Record source commits,
track manifest, tests, known issues, approver, rollout and rollback in the release
tracker. Restore drills must cover database, files, configuration and encryption
keys. If validation fails, keep live unchanged and link the problem to its fix.

## Current status

Track records, clean-sandbox provisioning controls, billing exclusions and
manifest-based promotion checks are written. No sandbox has been created on
Hetzner yet. Configure the app repository, prepared benches and internal team,
then validate these controls on the approved Press test environment before use.
The Press control-plane test site is separate from an ESAFE ERP application
sandbox: installing ERPNext on a site does not make it a valid Press test site.
