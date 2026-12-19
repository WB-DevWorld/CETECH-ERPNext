# Production: the compose files the live services run

Production runs on four servers (application, workers, database, Insights). Its Dokploy project is
**CETECH-FRAPPE-PRODUCTION**, environment **production**, with three Compose services:

| Dokploy service | Server | Compose file |
|---|---|---|
| `production-application` | application | `deploy/production/application/compose.yml` |
| `production-workers` | workers (Redis, queues, scheduler) | `deploy/production/workers/compose.yml` |
| `production-mariadb` | database | `deploy/production/database/compose.yml` |

These three files are byte-for-byte the files production has run since 6 Nov 2026, from
`Ben-001-sys/Frappie-prod`, branch `deploy/cetech-production-20261106`, commit `723843b`. They were
copied here on 19 Dec 2026 so production no longer depends on that repository: Dokploy can no
longer read it ("unauthorized provider"), so a Deploy from it would fail. The application software
does not come from these files; it is the image named in `FRAPPE_SUITE_IMAGE`.

Rules, as for staging: placeholders only in this repository (`production.env.example` lists the
setting names). Addresses, passwords and keys stay in each service's Environment tab in Dokploy.

## Moving a service to this repository (one service at a time, with the Owner's go)

1. In the service's **General** tab, under Provider, choose **Disconnect Repository**, then choose
   GitHub with the WB-DevWorld provider: repository `WB-DevWorld/CETECH-ERPNext`, branch `main`,
   compose path as in the table above. Save. Leave Auto Deploy off.
2. Check the Environment tab is unchanged (Disconnect keeps it).
3. Make sure the image in `FRAPPE_SUITE_IMAGE` is already on that server, then **Deploy** once.
   Containers are recreated with the same settings; the database and Redis keep their volumes.
4. Check: sign-in page answers, `bench doctor` shows the workers, the error log has nothing new.

Order: `production-mariadb` last, and only in a maintenance window, because recreating it restarts
the database. `production-workers` then `production-application` can go any time the site is quiet.
