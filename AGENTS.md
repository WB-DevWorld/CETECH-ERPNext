# AGENTS.md: CETECH-ERPNext (the suite)

Read this, then `docs/ARCHITECTURE.md`, then `docs/knowledge/AI_AGENT_GUIDE.md` (what went wrong before and how to avoid it). Owner and only approver: Frank.

## This repository owns
- The architecture: `docs/ARCHITECTURE.md`, `docs/adr/`, `docs/CONNECTIONS.md`, `docs/contracts/`, `docs/plans/`, `docs/runbooks/`, `docs/knowledge/` (history and lessons, reviewed every three days).
- The Frappe 16 base (`base/`, upstream apps pinned by commit), the suite image (`image/`), the Insights image (`insights/`).
- Release manifests (`release/manifests/`): base digest, app tags, image digest, rehearsal evidence.
- Dokploy Compose for production (four OVH servers: application, workers, database, insights) and staging (own project on the staging server), with `*.env.example` only.
- Site scripts (`sites/`): rehearse on a copy, upgrade, read-only checks, backup, rebuild.
- ERPNext configuration as code (`erpnext/`), and the laptop development stack (`dev/laptop/`).

## Never here
- Code of the CETECH apps. A change they need is an issue in their repository.
- Passwords, keys, tokens, site configs, backups, customer data, IP lists of private networks.
- Patches to upstream Frappe or ERPNext.

## Rules
1. Nothing reaches Dokploy, a server, a shop or `main` without Frank's word. Frank presses Deploy.
2. Production gets only a manifest that ran clean on staging with a copy of production's data.
3. No automatic migration in production. The upgrade script runs after Deploy, from the application server only, after a backup.
4. A new upstream version: change the pin and its commit together, build, run both app suites, rehearse.
5. Never touch the live shop , the Delivery Engine plugin, or anything outside the CETECH Dokploy projects on a shared server.
6. Cross-repository changes follow ARCHITECTURE.md §9. ADRs for any change of owner or boundary.
7. Branch `claude/<topic>` or `suite/<topic>`, one pull request per slice; merged automatically when green unless it touches `deploy/production/`, a production manifest or another gate of ARCHITECTURE.md §12.3.

## Checks
`validate.yml`, `integration.yml` (both app suites on the candidate image), the `sites/checks/` scripts on a rehearsal copy.

Reports to Frank in plain English: done, next, left.
