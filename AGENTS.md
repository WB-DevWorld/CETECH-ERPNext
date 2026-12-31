# AGENTS.md: CETECH-ERPNext (the suite)

Read this, then `docs/business/README.md` (what the business wants, what was decided, and that newer code never replaces a decision), then `docs/ARCHITECTURE.md` (everything else is found from `PROJECT_KNOWLEDGE_INDEX.md`), then `docs/knowledge/AI_AGENT_GUIDE.md` (what went wrong before and how to avoid it). Owner and only approver: Frank.

## This repository owns
- The architecture: `docs/ARCHITECTURE.md`, `docs/adr/`, `docs/CONNECTIONS.md`, `docs/contracts/`, `docs/plans/`, `docs/runbooks/`, `docs/knowledge/` (history and lessons, added to every day), `docs/reference/` (made from the apps' code by `scripts/make_reference.py`; never edited by hand).
- The Frappe 16 base (`base/`, upstream apps pinned by commit), the suite image (`image/`), the Insights image (`insights/`).
- Release manifests (`release/manifests/`): base digest, app tags, image digest, rehearsal evidence.
- Dokploy Compose for production (four OVH servers: application, workers, database, insights) and staging (own project on the staging server), with `*.env.example` only.
- Site scripts (`sites/`): rehearse on a copy, upgrade, read-only checks, rebuild.
- Storage report (`storage/`): what uses storage on a server and what a clean-up would remove. It cannot delete.
- ERPNext configuration as code (`erpnext/`). The laptop development stacks are in the two apps (`dev/laptop/`).

## Never here
- Code of the CETECH apps. A change they need is an issue in their repository.
- Passwords, keys, tokens, site configs, backups, customer data, IP lists of private networks.
- Patches to upstream Frappe or ERPNext.

## Rules
1. Nothing reaches production, a live shop or a customer without Frank's word for that step. What reaches `main` and staging by itself is in ARCHITECTURE.md §12.
2. Production gets only a manifest that ran clean on staging with a copy of production's data.
3. No automatic migration in production. The upgrade script runs after Deploy, from the application server only, after a backup.
4. A new upstream version: change the pin and its commit together, build, run both app suites, rehearse.
5. Never touch the live shop, the Delivery Engine plugin, or anything outside the CETECH Dokploy projects on a shared server.
6. Cross-repository changes follow ARCHITECTURE.md §9. ADRs for any change of owner or boundary.
7. Branch `claude/<topic>` or `suite/<topic>`, one pull request per slice; merged automatically when green unless it touches `deploy/production/`, a production manifest or another gate of ARCHITECTURE.md §12.3.

8. The pull request that changes something also changes the page that describes it (`docs/knowledge/DOCUMENTATION_MAINTENANCE.md` says which). A new document gets a line in `PROJECT_KNOWLEDGE_INDEX.md`; `validate.py` fails without it.
9. When a piece of work ends, put what it taught in the pull request under `Learned:`, technical or not, or say nothing if there is nothing. Before work that touches another team, read that team's lessons (`docs/knowledge/FROM_OTHER_TEAMS.md`). A lesson about safety, money or a shared server is told to the other teams the same day, on [the shared page of all teams](https://github.com/WB-DevWorld/POII/issues/446).

10. An answer or a design holds for every company and every shop, or says for which it does not. Look in `docs/business/DECISION_REGISTER.md` before asking Frank. A new decision of his gets its row the same day.

## Checks
`validate.yml`, `integration.yml` (both app suites on the candidate image), the `sites/checks/` scripts on a rehearsal copy.

Reports to Frank in plain English: done, next, left.
