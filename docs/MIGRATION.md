# Migration into three repositories

Status: **ACCEPTED** (Frank, 15 Dec 2026) and **in progress**; see "Where each step stands" below the step table. Each step is a pull request or a setting; nothing is renamed, archived or deployed to production without Frank's word. Frank's instruction: nothing old needs preserving. Even so, every move below is a **copy, then delete in a later pull request**, so no step loses work while the next one is checked.

## 1. Target layout of CETECH-ERPNext

```
CETECH-ERPNext/
  AGENTS.md
  README.md
  docs/
    ARCHITECTURE.md            canonical (this audit)
    adr/                       0001 to 0008, then new ones
    CONNECTIONS.md             connection register (one row per connection)
    contracts/README.md        index: each contract and the file that owns it
    plans/                     API rules 14 Dec, integration plan 4 Dec, launch plan 11 Dec (from the laptop)
    runbooks/                  release, rehearsal, upgrade, rollback, backup, restore
  base/                        Frappe 16 base, upstream apps pinned by commit   <- cetech_pim/dev/full-base
  image/                       suite image: base + cetech_pim + bridge          <- cetech_pim/dev/image + bridge dev/image
  insights/                    the separate Insights image and its app list     <- today's apps/insights.json, compose/insights
  release/
    manifests/                 one JSON per release: base digest, app tags, image digest, rehearsal evidence
  deploy/
    production/                Compose per server: application, workers, database, insights   <- today's compose/
    staging/                   the same four services in one Dokploy project on the staging server
    env/                       *.env.example only, never values                               <- today's env/
  sites/                       scripts run against a site                                     <- both apps' dev/practice_site, cetech_pim/dev/rebuild
    checks/                    read-only check_*.py
  erpnext/                     ERPNext configuration as code                                  <- cetech_pim/dev/erpnext_setup, bridge dev/go_live
  dev/laptop/                  one development stack for both apps                            <- both apps' dev/laptop
  .github/workflows/
    validate.yml               existing
    base-image.yml             <- cetech_pim full-base.yml (+ base-image.yml folded in)
    suite-image.yml            builds from a manifest; replaces both apps' suite-image.yml
    integration.yml            both app suites on the candidate image
    insights-image.yml         <- today's build-images.yml (Insights part)
```

## 2. Renames [F]

| Today | New | Notes |
|---|---|---|
| `WB-DevWorld/cetech_pim` | `WB-DevWorld/CETECH-ERPNext-Pim` | GitHub redirects the old address. Frappe app name stays `cetech_pim`. |
| `WB-DevWorld/cetech_commerce_bridge` | `WB-DevWorld/CETECH_ERPNext_Commerce_Bridge` | As above; app name stays `cetech_commerce_bridge`. |

After a rename, update: the Bridge's CI (it clones the PIM with the deploy key `PIM_READ_KEY`); the image workflows (now in CETECH-ERPNext); every local clone's remote; this session's repository list. Recommended order: rename **after** step 4 below, when the image no longer lives in the apps, so the moving parts are fewer.

## 3. File-by-file

### 3.1 From `cetech_pim` (to be CETECH-ERPNext-Pim)

| Path | Goes to | Action |
|---|---|---|
| `cetech_pim/` (the app), `tests/`, `pyproject.toml`, `CHANGELOG.md`, `README.md`, `docs/PILOT_STAFF_GUIDE.md` | stays | — |
| `CLAUDE.md` (373 KB) | split: rules into `AGENTS.md` (short); D1 to D30 into `docs/DECISIONS.md`; progress log into `docs/history/2026-11_to_12.md` or dropped | Rewrite |
| `.github/workflows/ci.yml` | stays (app tests on the pinned base) | Keep |
| `.github/workflows/base-image.yml`, `full-base.yml`, `suite-image.yml` | CETECH-ERPNext `.github/workflows/` | Copy, then delete |
| `dev/full-base/`, `dev/base-image/` | CETECH-ERPNext `base/` (one recipe; `base-image` was the bridge to the full base and is no longer needed) | Copy `full-base`, drop `base-image` |
| `dev/image/` | CETECH-ERPNext `image/` | Copy, then delete |
| `dev/practice_site/`, `dev/rebuild/` | CETECH-ERPNext `sites/` and `sites/checks/` | Copy, then delete |
| `dev/erpnext_setup/` | CETECH-ERPNext `erpnext/` | Copy, then delete |
| `dev/laptop/` | CETECH-ERPNext `dev/laptop/` | Copy, then delete |
| `dev/walk/`, `dev/wording/`, `dev/pilot/`, `dev/ai_writeups/` | stay (app tools) | Keep |
| — | new `cetech_pim/api.py`, `cetech_pim/testing.py` (public surface, ADR-0005) | Add |
| — | new `AGENTS.md` | Add |

### 3.2 From `cetech_commerce_bridge` (to be CETECH_ERPNext_Commerce_Bridge)

| Path | Goes to | Action |
|---|---|---|
| app, `tests/`, `docs/`, `shop_helpers/`, `CHANGELOG.md`, `README.md` | stay | — |
| `CLAUDE.md` | rules into `AGENTS.md`; log to `docs/history/` or dropped | Rewrite |
| `.github/workflows/ci.yml` | stays; pins the PIM by tag, not by `main` | Keep, change `dev/PIM_REF` to a tag |
| `.github/workflows/suite-image.yml`, `dev/image/` (with `BASE_IMAGE`) | CETECH-ERPNext (`image/`, manifest) | Copy, then delete. Ends the lockstep releases. |
| `dev/practice_site/` | CETECH-ERPNext `sites/` and `sites/checks/` | Copy, then delete |
| `dev/go_live/` | CETECH-ERPNext `erpnext/go_live/` | Copy, then delete |
| `dev/laptop/` (the Bridge override) | CETECH-ERPNext `dev/laptop/` | Merge into one stack |
| `dev/staging_proof/`, `dev/test_sheets/` | stay | Keep |

### 3.3 Inside CETECH-ERPNext today

| Path | Action |
|---|---|
| `compose/application`, `workers`, `database`, `insights` | Keep as `deploy/production/`. This is the four-server layout production follows. Change the suite image to the suite image built here (Frappe 16.60 with both apps). |
| `env/*.env.example` | Keep as `deploy/env/` |
| `apps/suite.json` (branch list of the first Frappie-prod images) | Replace by `base/APPS` (v16, pinned by commit) |
| `apps/insights.json` | Keep under `insights/`; move Insights to a v16 release with the base |
| `scripts/` (NFS and connectivity checks, init, smoke-install, validate) | Keep under `deploy/scripts/`; `smoke-install` runs on the v16 image |
| `docs/` (ARCHITECTURE, DEPLOYMENT_PREFLIGHT, IMAGES, OVH_STAGING_PROVISIONING, RELEASE, SECRETS, STAGING_FIRST_RUN) | Keep what describes the four servers; rewrite IMAGES and RELEASE for the manifest; old ARCHITECTURE.md replaced by the canonical one (its points go into §8 there) |
| `release/verified-staging.json` | Replaced by `release/manifests/` |
| Workflows `build-images`, `verify-images`, `smoke-install`, `validate` | Keep `validate`; the others are folded into `base-image`, `suite-image`, `insights-image`, `integration` |
| Branches `deploy/cetech-production-20261106`, `deploy/insights-staging-20261104`, `infra/frappe-v16-candidate`, `infra/ghcr-wb-devworld`, `upgrade/v16-staging-20261103`; draft PRs 2 and 3 | Read for what production actually runs (`deploy/cetech-production-*`) and what the v16 attempt learned; then close. Not merged. |

### 3.4 `WB-DevWorld/cetech-platform` (private, last change 3 Nov)

Almost all of it describes the old practice site and PIM 0.8.2 and is replaced by the two apps' scripts. Copy only `docs/UPDATE_POLICY.md`, `docs/RESTORE_REHEARSAL.md` and `docs/SERVER_BASELINE.md` into `docs/runbooks/` after reading them against today; then **archive** the repository (read-only on GitHub, reversible).

### 3.5 `WB-DevWorld/cetech-erp` (public)

Holds `frappe-suite/docker-compose.yml`, which the Dokploy project on the staging server (the PIM practice site) deploys today. Copy it into `deploy/staging/legacy-pim-site/` for reference; it is retired when the new staging project replaces that site. Then make it private and archive it. **Do not archive while Dokploy still reads it**: archiving keeps it readable, but making it private breaks Dokploy's anonymous read.

### 3.6 Outside the repositories

| Item | Action |
|---|---|
| janelove-tech copies of both apps | Retire [F]. Remove the `origin` remote from local clones; rule 5 of both CLAUDE.md files ("both remotes") becomes "one remote, WB-DevWorld". Archive or delete on GitHub on Frank's word. |
| Laptop documents (API rules, integration plan, launch plan, sessions board) | Copy the decisions into `docs/plans/` and ADRs; the sessions board is replaced by issues in CETECH-ERPNext. |
| Deploy key `PIM_READ_KEY` on WB-DevWorld | Keep; it lets the Bridge's CI read the private PIM. Add a second one for CETECH-ERPNext's integration workflow (both apps). |

## 4. Environments

| | Today | Target |
|---|---|---|
| Production | The production Dokploy, four OVH servers, Frappe 16.54.0 with ERPNext and HRMS 16.53.0, plus `offsite_backups`; no CETECH apps | Same Dokploy and servers, the suite image from a manifest (Frappe 16.60 with both CETECH apps and `offsite_backups`) |
| Staging (suite) | Dokploy project on the old staging server, four Compose services mimicking production | Own Dokploy project on the staging server, four services mirroring production, same manifest as production will get |
| Staging (apps) | the PIM practice site, Dokploy PIM project on the staging server, single-server, PIM 0.20.3 + Bridge 0.13.2 on Frappe 16 | Retired once the new staging runs both apps; its PIM data (staff test products) is not carried over unless Frank asks |
| Shop staging | the staging shop | Unchanged |

## 5. Order of work

Each step ends with something that works; each needs Frank's word where it touches GitHub settings, Dokploy or a server.

| Step | What | Who decides | Shows it worked |
|---|---|---|---|
| 0 | Make CETECH-ERPNext safe while public (ADR-0008): placeholders only, the public-safety check in CI, old branches with real servers removed | Agent | `scripts/check_public_safe.py` passes on `main`; no branch names a real server |
| 1 | Documents into CETECH-ERPNext: `docs/ARCHITECTURE.md`, ADRs, CONNECTIONS, plans, `AGENTS.md` in all three; draft pull requests | Frank merges | Three PRs, docs only |
| 2 | Base, image, manifest and workflows into CETECH-ERPNext; build one candidate suite image (v16 + PIM 0.20.4 + Bridge 0.14.0) and run both suites on it | Engineering | Image digest equal in content to today's `bridge-0.14.0-on-871fc6f6`; both suites green |
| 3 | Site scripts, ERPNext set-up, laptop stack into CETECH-ERPNext | Engineering | Scripts run from the new place on the laptop |
| 4 | Remove the moved folders and workflows from both apps; the Bridge pins the PIM by tag; PIM `api.py` started | Engineering, Frank merges | Apps hold no Dockerfile or server script; their CI green |
| 5 | Rename the two app repositories; update CI keys, clones, workflows | Frank | Old addresses redirect; all CI green |
| 6 | New staging project on the staging server from the four-service Compose, with a copy of production's data, upgraded to the manifest's image with both apps installed; rehearsed repeatedly (rehearsal 1, 16 Dec: migrate 71 s, both apps installed) | Frank (Dokploy, server) | Checks pass on an upgraded copy of production; staff can sign in |
| 7 | Retire the PIM practice site, archive `cetech-platform` and `cetech-erp`, retire janelove-tech | Frank | — |
| 8 | Production: backup, Deploy the manifest that passed staging, migrate, install both apps, checks | Frank presses Deploy | Production on the manifest's image with both apps, everything switched off until each switch is approved |

Where each step stands (16 Dec 2026):

| Step | State |
|---|---|
| 0 | Done: public-safety check in CI (PR 5); old branches naming real servers deleted by Frank |
| 1 | Done: ARCHITECTURE, ADRs (accepted), MIGRATION, AGENTS.md in all three repositories, `CONNECTIONS.md`, `contracts/README.md` |
| 2 | Done: base, image, manifest and Suite image workflow (PRs 6 to 15); candidate image recorded in `release/manifests/candidate.json`. The Integration workflow runs both suites on it |
| 3 | Done: `sites/` and `erpnext/` (PR 19) |
| 4 | Started: PIM `api.py` (the Bridge moves to it next); the old copies in the apps are removed after staging runs clean from here |
| 5 | Not started; after step 4 |
| 6 | In progress: staging deploys from `deploy/staging/` on `main` with the candidate image |
| 7 | `cetech-platform` being folded in, then Frank archives it; the practice site and `cetech-erp` after staging |
| 8 | Not started; Frank presses Deploy |

Step 6 is the hard one: production's real data, nine apps, from Frappe 16.54 to 16.60 with the two CETECH apps installed. (Production was already on Frappe 16 when checked live on 16 Dec 2026; earlier notes that said 15 read the repository, not the servers.) Plan several rehearsals.

`offsite_backups` (Frappe's official app, branch `version-16`, 0.0.1) is carried in the suite image. The manifest pins it by commit under `frappe_apps`, and the Suite image workflow fetches exactly that commit from GitHub and installs it in the image layer, beside the CETECH apps. Production keeps its S3 Backup Settings and its daily uploads to a bucket. Its uploads seem to have stopped on 30 Nov while the job still runs; that is looked into on staging, with a staging bucket and key from Frank.
