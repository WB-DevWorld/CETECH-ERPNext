# Technology and dependencies

VERIFIED against the pin files and workflows on 24 December 2026. The pin files win if this page disagrees.

## What it is built with

| Layer | Choice | Where it is pinned |
|---|---|---|
| Framework | Frappe 16.60.2 | [`base/full/APPS`](../../base/full/APPS) |
| Business system | ERPNext 16.60.0 | same |
| Other Frappe apps | HRMS, CRM, Helpdesk, Learning, Insights, Lending, Telephony, Payments, Raven | same |
| Off-site copies | `offsite_backups` | [`release/manifests/candidate.json`](../../release/manifests/candidate.json) |
| Our apps | `cetech_pim`, `cetech_commerce_bridge` | the manifest, by tag |
| Language | Python 3.14 | the base image; `requires-python` in each app |
| Screens | Frappe Desk with plain JavaScript; Node 24 builds and tests | each app's `public/js` |
| Database | MariaDB 11.8 | Compose files |
| Queue and cache | Redis 8.6 with its search module | Compose files. Helpdesk needs the search module |
| Containers | Docker Compose, run by Dokploy | `deploy/` |
| Build and checks | GitHub Actions | `.github/workflows/` in each repository |
| Lint | Ruff 0.14.10, exactly | each app's CI |

Services outside the site, each off until switched on, are in [CONNECTIONS.md](../CONNECTIONS.md): WooCommerce, Medusa, an S3 picture store, and AI providers for suggestions.

## Why these

The reasons and the alternatives are in [TECHNICAL_DECISIONS.md](../knowledge/TECHNICAL_DECISIONS.md) and the [ADRs](../adr). In one line each: Frappe because permissions, forms, jobs and history come with it; an own PIM because a separate product system would have needed its own users, rights and copy of the Items; one image because one thing is tested and the same thing runs.

## Rules for dependencies

1. **Pin by version and commit.** A branch name is not a pin. The base build stops if the commit fetched is not the one written.
2. **Neither app adds Python or JavaScript packages of its own.** VERIFIED: `dependencies` is empty in both `pyproject.toml` files. They use what Frappe already brings. A new package is a decision to write down, not a line to slip in.
3. **Say the lowest version the other app needs.** The Bridge's changelog names the PIM version it needs. A machine does not check it yet (K-16).
4. **CRM, Learning and Insights must be releases made for the pinned Frappe,** because they build their screens against a library inside it.
5. **An older image does not undo a migrated database.** Going back means image and backup together.

## Updating a dependency

| To update | Do | Prove it with |
|---|---|---|
| Frappe or an upstream app | Change version and commit together in `base/full/APPS`; push a branch `base/full-...`; put the new digest in the manifest's `base`; move the versions in both apps' CI | Both app suites on the image (`integration.yml`), then a rehearsal on a copy of production |
| One of our apps on staging | Change its tag in `candidate.json` | The image build, `integration.yml`, the staging deploy's own checks |
| Ruff | One pull request that changes the version and reformats, and nothing else | CI |
| Everything upstream, each month | [Monthly update](../runbooks/MONTHLY_UPDATE.md) | Its own steps |
| A GitHub Action | Change the version in every workflow that uses it | CI |

Read upstream's security notices before each update: the owner should be told when a pinned version has one. Once a month a workflow lists newer versions in one issue; the notices are read by a person: [Monthly update](../runbooks/MONTHLY_UPDATE.md).
