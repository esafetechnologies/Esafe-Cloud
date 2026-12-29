# ESAFE CLOUD deployment coordination

## Branch policy

- Development and staging: `feat/esafe-cloud`.
- Production: `develop`, after the tested feature commit is merged and pushed.
- Pushing Git commits does not deploy the server by itself.

## Workspace coordination

- Main checkout: `C:\Files\Esafe-Cloud` (`develop`).
- Feature worktree: `C:\Files\Esafe-Cloud-esafe` (`feat/esafe-cloud`).
- Both folders share a Git repository.
- The feature worktree contains uncommitted portal, hooks, Dodo adapter, and test work. Deployment preparation must not overwrite these files or imply they are already committed/pushed.
- Remote feature commit inspected: `57bdc77fdb2a6543b5a84d3c762115e6732090e8`.
- Remote develop commit inspected: `d41d7ab8187b9f45236651c10e57884ca2eb602e`.

## Server preparation

- Current live control panel remains `/home/frappe/press-bench`, at `cloud.esafepos.com`.
- Its installed code does not yet contain `press/esafe`.
- The server currently has 4 CPUs and approximately 8 GB RAM.
- Control-panel and active ERPNext site backups completed before replacement work.
- Isolated ESAFE test bench being prepared: `/home/frappe/esafe-cloud-bench`.
- Test runtime: Frappe v15 on Python 3.12; tenant ERPNext remains v16.
- Python 3.14/Frappe v16 control-panel installation was attempted separately but the pinned `playwright==1.49.1` dependency pulls `greenlet==3.1.1`, which fails to compile on Python 3.14. Do not label that combination supported without updating and testing dependencies.
- Dedicated test-site permission was explicitly provided by the user; no repeated test-site approval is needed for this rollout.

## Pending deployment decisions

- Whether existing tenant sites and databases must be retained or deleted after backup.
- Whether to deploy only committed feature-branch code or include the current local work after it is completed and committed.
- `cloud.esafepos.lk` currently returns NXDOMAIN. The saved Cloudflare token has no accessible `esafepos.lk` zone. Domain ownership/access or a corrected hostname is required before DNS and TLS cutover.

## Cutover order

1. Complete and commit the intended feature work.
2. Deploy that exact feature commit to the isolated test site.
3. Run focused ESAFE tests and authenticated/guest portal checks there, with live payments disabled.
4. Resolve DNS and preservation requirements.
5. Merge the verified feature version into develop and deploy the resulting production commit.
6. Move traffic, verify login/provisioning, then remove the old control panel according to the confirmed cleanup scope.

No production deletion or ESAFE traffic cutover has been performed during this preparation.
