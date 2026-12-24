# CETECH-ERPNext

The suite repository of CETECH: base image, suite images, Dokploy Compose, site scripts, ERPNext set-up and the architecture of all three CETECH repositories. **Everything the project knows is found from [PROJECT_KNOWLEDGE_INDEX.md](PROJECT_KNOWLEDGE_INDEX.md).** The rules are in [AGENTS.md](AGENTS.md), the boundaries in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

**This repository is public.** No real server address, host name, site setting or key goes in it; those live in Dokploy only ([ADR-0008](docs/adr/0008-public-and-safe.md)). `scripts/check_public_safe.py` checks every pull request.

**Launch of 26 December 2026:** where our work stands, and what we need from the other teams, is in [docs/status/LAUNCH_STATUS.md](docs/status/LAUNCH_STATUS.md). The newest copy is on the branch [`claude/launch-status`](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/launch-status/docs/status/LAUNCH_STATUS.md).

## What is where

| Folder | What it holds |
|---|---|
| `docs/` | Overview, architecture, decisions (`adr/`), engineering, operations, quality, [reference pages made from the code](docs/reference/DATA_MODEL.md), and [what the project learned](docs/knowledge/README.md) |
| `base/`, `image/` | The Frappe 16 base and the suite image with both CETECH apps |
| `release/manifests/` | Which versions and which image staging and production run |
| `deploy/`, `compose/`, `env/` | Dokploy Compose files, with example values only |
| `sites/` | Scripts that rehearse, update and check a site |
| `storage/` | What uses storage on a server, and what a clean-up would remove (a report only) |
| `erpnext/` | The set-up of ERPNext as scripts: dry run unless told to apply |
| `scripts/` | Checks that run on every pull request, the reference pages' maker, and the staging deploy |

New here? People: the [handover](docs/knowledge/HANDOVER.md). To change something: [CONTRIBUTING.md](CONTRIBUTING.md). A security problem: [SECURITY.md](SECURITY.md). AI agents: [AGENTS.md](AGENTS.md), then the [guide for agents](docs/knowledge/AI_AGENT_GUIDE.md).

The notes of November 2026 for the first images (Frappe 15) are kept in [docs/history](docs/history/FRAPPIE_PROD_2026-11.md). They are not how the suite is built or deployed today.
