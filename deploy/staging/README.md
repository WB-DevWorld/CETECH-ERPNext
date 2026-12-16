# Staging: one Dokploy project on the staging server

Staging mirrors production's four servers as separate Dokploy Compose services in one project
("CETECH ERPNext"), all on the one staging server. Production runs on four servers with an NFS
share. Staging uses a private Docker network and one shared Docker volume for the sites folder.

| Production server | Staging service | Compose file |
|---|---|---|
| Database | `database` | `deploy/staging/database/compose.yml` |
| Workers (Redis, queues, scheduler) | `workers` | `deploy/staging/workers/compose.yml` |
| Application (web, websocket) | `application` | `deploy/staging/application/compose.yml` |
| Insights (separate server) | `insights` | `deploy/staging/insights/compose.yml` |

Rules: placeholders only in this repository. Image digests come from `release/manifests/`.
Host names, passwords and keys are typed into Dokploy. Staging shares its server with other
projects, so every service has a memory limit.

## First run

1. On the staging server, once: `bash deploy/staging/prepare-host.sh` (network and sites volume).
2. In Dokploy, create the three Compose services from this repository (branch `main`, these paths).
   Set each one's Environment from `staging.env.example`. Leave `COMPOSE_PROFILES` empty on
   `workers` for the first deploy.
3. Deploy `database`, then `workers`, then `application`.
4. Create the site in the `application` backend container (passwords typed there, never saved here):
   `bench new-site <staging host> --db-host staging-db --mariadb-user-host-login-scope='%'`
   then install the apps in the order of `docs/STAGING_FIRST_RUN.md`, plus `cetech_pim` and
   `cetech_commerce_bridge`.
5. Set `COMPOSE_PROFILES=site-ready` on `workers` and deploy it again. The scheduler has its own
   profile (`scheduler`) and stays off on a copy of production until email and shop links are checked.

## Insights

Production keeps Insights apart: its own server, its own Frappe site and database. Staging does the
same in the `insights` service: its own database, Redis and site volume, on the suite image (which
carries the Insights app). Its backend also joins the staging network, so Insights can read the
staging ERPNext database (`staging-db`) as a data source.

1. In Dokploy, create the `insights` Compose service (path `deploy/staging/insights/compose.yml`),
   set its Environment from `staging.env.example`, point the Insights host name at `frontend:8080`.
2. Deploy, then create the site in its backend container (password typed there):
   `bench new-site <insights host> --db-host staging-insights-db --mariadb-user-host-login-scope='%'`
   then `bench --site <insights host> install-app insights`.
3. Set `COMPOSE_PROFILES=site-ready` and deploy again for the background worker.

## Automatic deploys

`.github/workflows/staging-deploy.yml` runs `scripts/staging_deploy.py` whenever
`release/manifests/candidate.json` changes on `main` (or by hand from the Actions tab). It puts the
manifest image into `workers`, `application` and `insights`, deploys them, runs the staging Dokploy
schedule "Staging update: migrate the site" (a Deploy alone does not migrate), then checks that the
site answers. It uses two repository secrets, `DOKPLOY_STAGING_URL` and `DOKPLOY_STAGING_TOKEN`
(a key that only sees the staging project). Production is never deployed from here.

## A copy of production (the update rehearsal)

- Source: Frappe's own nightly backup on production (database, public and private files).
  Copy it; nothing new is run on production.
- Restore it into a fresh staging site with the v15 suite image, then deploy the v16 manifest and
  run the upgrade. Email is muted (`mute_emails`) and the scheduler stays off.
- It holds real staff and customer records: keep it behind the staff sign-in and delete it when
  the rehearsal is done.

## Rehearsal 1 (16 Dec 2026): what it found

- **Production already runs Frappe 16** (frappe 16.54.0, ERPNext and HRMS 16.53.0), not 15. The step
  to production is a v16 update (to 16.60) plus installing the two CETECH apps, not a major upgrade.
- **Loading a backup on Frappe 16 needs an existing site.** `bench restore` refuses an unknown site,
  and Dokploy's web terminal garbles typed answers. What worked: `bench new-site` once, then load the
  SQL with the site's own login (`bench --site <site> mariadb`), unpack `files.tar` and
  `private-files.tar` with `--strip-components=3`, and copy `encryption_key` from the backup's
  site config. No root password is needed after the site exists.
- **Production has an app the suite image lacks: `offsite_backups`.** `migrate` stops with
  "No module named 'offsite_backups'". On the copy it was taken off the installed list with SQL
  (the `remove-from-installed-apps` command fails before migrate). Production needs a decision before
  its update: carry that app into the image, or replace it with Dokploy's own backups.
- With that done, `migrate` from 16.54 to 16.60 took **71 seconds**. Installing `cetech_pim` 0.20.4
  and `cetech_commerce_bridge` 0.14.0 afterwards went through. No new Error Log entries.

## Rehearsal 2 (16 Dec 2026)

- Image with `offsite_backups` added (pulled by the tag's index digest; two digests reported by the
  build could not be pulled, so check with `docker buildx imagetools inspect <tag>`).
- Fresh load of the same production copy, nothing removed: `migrate` 69 s, both CETECH apps 36 s.
  S3 Backup Settings load after the update and keep production's values (switched off on staging).
- Redis needs the search module (Helpdesk builds its index with `FT.CREATE`); `redis:7.4-alpine`
  failed, `redis:8.6-alpine` has it built in, as production's setup does.
- Off-site backup test into a staging-only bucket: a full backup (database, site config, public and
  private files, 1.2 GB) uploaded in 25 s. S3 Backup Settings needs a notification address to save.
  The scheduled job catches every error and only emails the notification address; it writes no
  Error Log, so a failing upload is invisible on the site itself.
