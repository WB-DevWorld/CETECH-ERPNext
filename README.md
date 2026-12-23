# CETECH-ERPNext

The suite repository of CETECH: base image, suite images, Dokploy Compose, site scripts, ERPNext set-up and the architecture of all three CETECH repositories. Start with [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/MIGRATION.md](docs/MIGRATION.md) and [AGENTS.md](AGENTS.md).

**This repository is public.** No real server address, host name, site setting or key goes in it; those live in Dokploy only ([ADR-0008](docs/adr/0008-public-and-safe.md)). `scripts/check_public_safe.py` checks every pull request.

What follows is the original Frappie-prod notes for the first multi-server suite. Production has since moved to Frappe 16 (16.54.0 on 16 Dec 2026); these notes are replaced, step by step, by the suite image with the two CETECH apps ([MIGRATION](docs/MIGRATION.md)).

**Launch of 26 December 2026:** where our work stands, and what we need from the other teams, is in [docs/status/LAUNCH_STATUS.md](docs/status/LAUNCH_STATUS.md). The newest copy is on the branch [`claude/launch-status`](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/launch-status/docs/status/LAUNCH_STATUS.md).

## Original Frappie-prod notes

Source repository for CETECH-style Frappe Suite multi-host infrastructure and image builds.

## Images

- `ghcr.io/wb-devworld/frappie-suite` — Frappe Framework v15, ERPNext, HRMS, CRM, Helpdesk, LMS and Raven, plus the required Telephony and Payments dependency apps. One identical image is reused across application and worker containers.
- `ghcr.io/wb-devworld/frappie-insights` — separate Frappe v15 / Insights v3 application.
- MariaDB and Redis use official upstream images; they do not require custom image builds.

This repository is a copy of `Ben-001-sys/Frappie-prod`. Images built here are published under `ghcr.io/wb-devworld/`. The verified staging digests already recorded in `release/verified-staging.json`, `env/*.env.example` and `docs/IMAGES.md` were built by the original repository and still point to `ghcr.io/ben-001-sys/`.

Image builds are triggered by changes to app manifests or the image workflow and published under commit-SHA tags. Deployment is **manual**, not part of the build pipeline. See [Actions](https://github.com/WB-DevWorld/CETECH-ERPNext/actions) for build status. A successful build does not imply successful app installation; the Bench smoke-install workflow automatically tests every published image set.

## Dokploy Compose projects

| Project | Compose file | Remote server |
|---|---|---|
| Database | `compose/database/compose.yml` | MariaDB VM |
| Worker | `compose/workers/compose.yml` | Redis + workers VM |
| Application | `compose/application/compose.yml` | Frappe application VM |
| Insights | `compose/insights/compose.yml` | Separate Insights VM |

The Dokploy management server is an additional control-plane role. Independent remote hosts have no implicit shared Docker network.

## Current tested staging release

Both Suite and Insights Docker images built and published successfully and passed disposable Frappe Bench site creation, app installation and migration tests on 2026-11-01.

- [Verified immutable image release](release/verified-staging.json)
- [Image digests and GitHub Actions evidence](docs/IMAGES.md)
- [First-run staging deployment guide](docs/STAGING_FIRST_RUN.md)
- [OVHcloud managed NFS and private-network planning](docs/OVH_STAGING_PROVISIONING.md)

**This is a staging candidate, not a production approval.** The four-host topology and backups still need real infrastructure testing.

## Proof-of-concept deployment order

1. Verify v15 compatibility and inspect the Actions image-build results; record exact manifest digests.
2. Provision private networking, firewalls and NFSv4; mount the **same** live NFS share on application and worker hosts at `/mnt/frappe-sites`. Run `scripts/check-nfs.sh` on both hosts before deployment.
3. Deploy MariaDB (private TCP 3306) and Redis services (worker-private TCP 6379/6380). Configure Redis ACLs and a restricted MariaDB provisioning account.
4. Deploy Frappe application Compose; ensure the shared configurator writes the correct site configuration.
5. From an authorized backend container, run the reviewed `scripts/init-suite.sh` *once* (copy or pipe the script into the container; scripts are not bundled into the image). Install all selected apps in the operational Frappe site.
6. Enable `COMPOSE_PROFILES=site-ready` on workers to start queues and scheduler. Test background job processing and NFS file read/write between hosts.
7. Deploy Insights Compose, initialize its separate site with `scripts/init-insights.sh` and enable its worker profile. Add a read-only database connection for reporting.
8. Configure public HTTPS routes only to each frontend service, port 8080. Verify backups, restores, file uploads, workers, permissions, migrations and app compatibility.

## Build decisions and caveats

- The upstream Docker builder is pinned to commit `61d35da827ebc04d01b64c9e78385597ccebc9d8`.
- App manifests use preliminary mutable branches; production requires pinned, **tested and reproducible** application versions.
- Applications may need install-order or dependency changes after actual image and site testing.
- Do not deploy unverified POC images to production.
- Never manually run `bench update` inside a production container.
- No production infrastructure is altered automatically by this repository.

See `docs/ARCHITECTURE.md`, `docs/SECRETS.md` and `docs/RELEASE.md` for implementation and security guidance.
