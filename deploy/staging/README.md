# Staging: one Dokploy project on the staging server

Staging mirrors production's four servers as separate Dokploy Compose services in one project
("CETECH ERPNext"), all on the one staging server. Production runs on four servers with an NFS
share. Staging uses a private Docker network and one shared Docker volume for the sites folder.

| Production server | Staging service | Compose file |
|---|---|---|
| Database | `database` | `deploy/staging/database/compose.yml` |
| Workers (Redis, queues, scheduler) | `workers` | `deploy/staging/workers/compose.yml` |
| Application (web, websocket) | `application` | `deploy/staging/application/compose.yml` |
| Insights | `insights` (later) | `compose/insights/compose.yml` |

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

## A copy of production (the v15 to v16 rehearsal)

- Source: Frappe's own nightly backup on production (database, public and private files).
  Copy it; nothing new is run on production.
- Restore it into a fresh staging site with the v15 suite image, then deploy the v16 manifest and
  run the upgrade. Email is muted (`mute_emails`) and the scheduler stays off.
- It holds real staff and customer records: keep it behind the staff sign-in and delete it when
  the rehearsal is done.
