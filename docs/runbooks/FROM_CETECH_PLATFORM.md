# What we keep from `cetech-platform`

`WB-DevWorld/cetech-platform` held the deployment work for the first practice site between 28 October and 3 November 2026: a stock ERPNext image, then a three-app image, then a twelve-app suite image with PIM 0.8.1 and 0.8.2, all on Frappe 16.52.0. That site and those images are retired, and the repository is archived (MIGRATION.md 3.4, step 7).

Its records were written for one server, one site and one version, so they are not copied. What follows are the rules and the hard-won lessons in them that still hold for the suite built here. Where a lesson is already written elsewhere in this repository, it is only pointed at.

## 1. How a release is updated (from `UPDATE_POLICY.md`)

These rules held then and are the rules of this repository now (AGENTS.md rules 1 to 4, ARCHITECTURE.md):

- Nothing updates itself. No webhook deploy, no automatic migration in production. A person decides a new version belongs in a release and changes the manifest on purpose. (Then there was no scheduled check either. Since December 2026 one writes a list each month and changes nothing: [MONTHLY_UPDATE.md](MONTHLY_UPDATE.md).)
- A release pins every app by version **and** commit. A moving branch (`main`, `develop`, `version-16`) or a branch list in an `apps.json` is not a pin.
- An app change is pinned only once it is committed and pushed; an uncommitted or unpushed change is not a release pin.
- Adding another Frappe app is its own change: its dependencies, exact version and commit, install order, licence and build needs, and its tests are written down first. (Helpdesk needs Telephony; Learning needs Payments; see RELEASE.md.)
- **An older image does not undo a migrated database.** After a migrate, going back means the matching database backup, both file archives and the site's `encryption_key`, restored together. Putting the old image back alone leaves new schema under old code.
- A restore rehearsal of a stock image does not prove the rollback of a custom image. Each release's way back is rehearsed with that release.

## 2. What a restore rehearsal must show (from `RESTORE_REHEARSAL.md`)

The October rehearsal restored a backup into an isolated Compose project and judged it by this list. It is the acceptance list for every restore rehearsal here (staging copies of production included):

| Check | How |
|---|---|
| The backup is what was taken | A checksum manifest of every file in the set, checked before and after the restore; no missing, extra, duplicate or unsafe paths. The recovery inputs are mounted read-only and unchanged afterwards. |
| The images are the pinned ones | Pull by digest for `linux/amd64`, no tag fallback; read the versions inside the image. |
| The database came back | `bench restore` exit 0; count of tables; `CHECK TABLE` on a set of representative tables (User, Company, Item, File, Customer, Supplier, Sales Order, Sales Invoice, Purchase Invoice, Stock Ledger Entry, GL Entry, Bin); their row counts recorded. |
| The files came back | Public and private files compared by content hash with the archives: none missing, none different, no member outside its folder. The image's `tar --strip 2` counts a leading `./` as one component. |
| The encryption key came back | The restored `encryption_key` equals the backup's, and one `__Auth` row with `encrypted=1` decrypts in memory with it (value never printed). Rows with `encrypted=0` are password hashes and prove nothing about the key. |
| The copy cannot reach out | Scheduler paused, email muted, maintenance on, new scratch database credentials; only database and Redis running; an internal network with no published ports. `bench restore` also switches `System Settings.enable_scheduler` off. |
| Nothing else was touched | Other containers, volumes and networks on the machine compared before and after. |

What such a rehearsal does **not** prove, unless it is added: web, websocket, workers, scheduler and email; browser sign-in and permissions; equality with the live database.

## 3. Image identity (from `CUSTOM_IMAGE.md` and the cutover records)

- A local image ID and a tag are not a registry digest. Record the digest the registry gives (the OCI index), and prove it by a pull. This repository's Suite image workflow does that (pull request 10, 15).
- There are three different hashes: the index, the `linux/amd64` platform manifest under it, and the image config. On an overlay2 Docker store `docker image inspect` shows the **config** as the image id; on a containerd image store it shows the **index**. A check that compares image ids has to know which store it is on, and must not take an index for a config.
- The registry login on a laptop does not let a server pull. The server needs its own read-only package credential; a publishing token is never copied to a server.
- GHCR packages built from a workflow get their repository link from the `org.opencontainers.image.source` label. Images built by `cetech-platform` point at that repository; images built here should point here.

## 4. Running an upgrade on a live site (from the 0.8.1 cutover and 0.8.2 update)

The upgrade scripts of today live with the site scripts (`sites/`, MIGRATION.md 3.1). These are the failure cases the old helpers were built around; each new script should still handle them:

- Pull and check the new image **before** maintenance starts. A failed pull or a wrong config stops with the old site still serving.
- Turn maintenance on and pause the scheduler, and record their earlier values, before stopping anything. Restore the recorded values at the end; do not switch on what was off.
- Stop web services with a short grace period; stop queue workers with TERM and wait (the old helpers gave them 120 seconds) without killing them or deleting jobs. If a worker is still running, do not migrate.
- Run exactly one migrate, as the image's `frappe` user through its entrypoint. Start services afterwards with `--no-deps --no-build --pull never`, so nothing else is recreated or pulled.
- **A failed migrate is not retried automatically and the image is not switched back.** Keep maintenance on and the services stopped, read the log, then resume from the recorded phase. A migrate that succeeded is never repeated just to start a stopped service.
- After a pass, check every service is really running. A helper's "done" did not always mean every consumer was up.
- Dokploy's project network on a server was the project name itself, with **no** `_default` suffix. Compare network ids and service aliases, not names.
- `docker compose config` writes a literal `$host` in an nginx setting as `$$host`. A check reading the rendered model must undo one escape layer.
- Frappe 16's `bench list-apps` prints padded columns, and the branch column is often `UNVERSIONED`. Compare app name and version only.

## 5. Read-only live checks (from `SUITE_PIM_LIVE_CHECKS.md`)

For the read-only checks in `sites/checks/`:

- **Run Python that imports Frappe from `frappe-bench/sites`.** Frappe 16's logger opens `../logs/<module>.log` and `<site>/logs/<module>.log` relative to the working directory, even when `frappe.init` is given an absolute `sites_path`. Started from the bench root it fails with `FileNotFoundError`. Test fixtures that replace `frappe.init` miss this.
- Check role configuration through Frappe's metadata, which includes Custom DocPerm. Frappe permissions add up: a person's ERPNext roles can give access their PIM role does not. A role check is not a test of every user.
- To prove a worker, enqueue **one** harmless job (for example `frappe.utils.data.now`) at the end of the short queue and wait for it; never drain, reorder or delete queued work. Report its id if it times out instead of enqueuing more.
- Print a short report with no user names, credentials, other jobs' arguments or tracebacks. Keep the full log private on the server.
- Administrator skips most permission checks: test Editor, Reviewer and Manager with real accounts holding those roles.
- Realtime: nginx sets the socket `Origin` from the site name, so a browser opened on `127.0.0.1` signs in but its socket stays disconnected. Open the site by its name (a `*.localhost` name works on a laptop) and keep Origin checks on.
- A suite test can depend on another app being installed. In October a PIM test counted `Salary Slip`, which exists only with HRMS, and failed on an image without HRMS. Run both app suites on the real suite image (`integration.yml`).

## 6. What was left behind

| In `cetech-platform` | Why it is not copied |
|---|---|
| `docker-compose.yml`, `README.txt` | The stock two-app ERPNext Compose of the first practice site. Replaced by `compose/` and `deploy/staging/`. |
| `candidate/`, `images/pim/`, `rehearsal/` | Compose and Containerfiles for images on the Frappe 16.52.0 stock image with PIM 0.8.x. Replaced by `base/full/`, `image/` and the manifest. |
| `releases/*.json` | Release records of retired images. Replaced by `release/manifests/`. |
| `scripts/*.ps1`, `scripts/candidate/`, `scripts/pim-candidate/`, `scripts/suite-candidate/`, `scripts/rehearsal/` | Laptop build and test scripts with fixed project names, ports and paths for one candidate each. Their checks are summarised in sections 2 and 3; the apps' own site scripts replace them. |
| `scripts/practice/`, `deploy/practice/` | One-off cutover, update and check helpers with fixed server, project and site values, and their tests. Section 4 and 5 keep their lessons. |
| `docs/*_LIVE_*`, `*_CUTOVER_*`, `PIM_0_8_2_UPDATE.md`, `NEXT_STEPS.md`, `CURSOR_REHEARSE_*`, `FRAPPE_SUITE_TARGET_*`, `SERVER_BASELINE.md` | Records of the retired practice site, its server, volumes and version (they name a real server address and host, which this public repository may not hold). The site no longer exists in that form; its next steps were closed by later releases. |
| `AGENTS.md` | Its "both remotes" rule for `cetech_pim` is retired (janelove-tech copies retired); its other rules are in this repository's AGENTS.md. |

Nothing in it describes production, which was already on Frappe 16 with its own stack when checked on 16 December 2026.
