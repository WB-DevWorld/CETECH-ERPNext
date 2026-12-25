# Operations guide

Running the site day to day: what to look at, what to do when something is wrong, and how an update goes out. Real addresses, project names and keys are not here; they are in Dokploy and with the owner.

**Who may do what.** Staging: any agent, one at a time, after saying so. Production: the owner decides, and one named thread carries it out. Nobody deletes data without the owner's word.

## The environments

| | Staging | Production |
|---|---|---|
| Layout | One server, separate services that copy production's shape | Four servers: application, workers, database, Insights |
| Follows | `release/manifests/candidate.json`, by itself | `release/manifests/production.json`, by the owner's Deploy |
| Data | A copy or practice data; email muted | Real |
| Files | [deploy/staging](../../deploy/staging/README.md) | [deploy/production](../../deploy/production/README.md) |

## What watches the system today

| What | How it tells you | Limits |
|---|---|---|
| Changes that could not be sent, messages not handled, orders waiting, differences with a shop, failed pictures | Hourly count; a bell notice to PIM Managers when a number rises, to Sales Managers for orders ([WATCHING.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/WATCHING.md)) | Only inside the site. If the scheduler stops, so does this |
| A shop that differs from the PIM | Daily comparison, when ticked | Only shops with the tick |
| Errors in code | ERPNext's Error Log | Nobody is told; a person must look |
| Jobs | `bench doctor`, the Scheduled Job Log | As above |
| Off-site copies | The bucket | Look for the newest file, not at the job (L-08) |

RECOMMENDED: one watcher outside the site that checks results (R-15). It does not exist yet.

## A morning look, five minutes

1. The bell and the Bridge's first page: anything that needs a person?
2. Error Log: anything new since yesterday?
3. The bucket: is last night's copy there, and about as large as the night before?
4. Disk space on the servers. The [storage report](../../storage/README.md) says what uses it. Suite images share one base of about 9 GB, so removing one old image frees far less than Docker shows for it.
5. The newest web order: is it as recent as the shop says?

## When something is wrong

First: read, do not repair. Write down the time, what you see and what changed last. Take the cause from a log, not from a likely story (L-01).

| What you see | Look at | Usual way out |
|---|---|---|
| Shop shows old stock or prices | Send list: Held Because, Needs Attention | The page says what holds it. Correct that; the newest figure goes, not the old one |
| "Not Confirmed" on a change | The shop itself: did it arrive? | Press It arrived or It did not arrive. Never guess: that is how things are sent twice |
| An order is missing | Is it older than the first day the connection reads? Is reading ticked? Then the incoming list | Reading again does no harm; an order never becomes two |
| An order waits for a person | The reason on the Store Order | Settle the reason, then make the draft |
| Nothing leaves at all | Is the scheduler on? Do workers run (`bench doctor`)? Can the **worker** machine reach the shop (L-07)? | Restart the workers service, then look again |
| A page answers 500 after an update | Error Log; was `migrate` run? | A Deploy does not migrate. Run the upgrade script, not `migrate` by hand |
| Images cannot be pulled | The registry login on that server | One login for each registry; the last one saved wins (L-01) |
| Staging deploy fails at the pull | Disk space (L-10) | Remove images nothing uses |

### Stop everything that leaves the site

In order, smallest first:

1. Untick **Sending to This Store Is Allowed** on the shop's Store Connection. Changes wait; nothing is lost.
2. Set the shop's External Instance to Disabled.
3. Revoke the key at the shop. Then nothing of ours can reach it.
4. Turn the site's scheduler off. This also stops reading, alerts and nightly copies: turn it on again the same day.

## An incident, step by step

| Step | Do |
|---|---|
| 1. Contain | Stop what makes it worse, with the list above. Customers and money first |
| 2. Tell | The owner, at once (not to be reached: [this page](../runbooks/SECOND_KEY_HOLDER.md)): what is seen, who is affected, what was stopped. Not the cause, unless it was read in a log |
| 3. Keep evidence | Copy the log lines and the record names to a private note before you restart anything |
| 4. Correct | Smallest change, from the tag that is live, not from `main`. Staging first, unless the owner says otherwise |
| 5. Check | From outside: the shop's page, a real order, the newest copy |
| 6. Write down | A lesson in [LESSONS_LEARNED.md](../knowledge/LESSONS_LEARNED.md) within a day. If it is about security, privately to the owner; public only after it is closed |

If a key may have leaked: the owner revokes it first and asks questions later. A key that was in a commit is spent, even if the commit was removed.

If customers' details may have leaked, the owner decides whom to tell and by when, with legal advice: Ghana's Data Protection Act, 2012 (Act 843), and the law of the customer's country may set duties.

## Updating

**Staging** updates itself from the candidate manifest. After it: Error Log, the pages you changed, and that `integration.yml` ran and is green.

**Production.** The general order is below. The update for the launch has its own page, [PRODUCTION_UPDATE_2026-12.md](../runbooks/PRODUCTION_UPDATE_2026-12.md), and it wins over this one.

1. The image ran clean on staging, and `integration.yml` is green for that digest.
2. `sites/rehearse_on_copy.sh` passed on last night's copy.
3. The image is on every server that needs it, checked by digest.
4. Write down the present image, the versions and which switches are on.
5. Stop sending and the scheduler; let queues finish.
6. Backup with files; check it reads to the end; copy it and the site's encryption key off the server.
7. The owner sets the image and presses Deploy, workers first.
8. `sites/upgrade_site.sh`. A failed migrate is never repeated blindly.
9. Check; put scheduler and sending back as they were; record it in `production.json`.

Newer versions of Frappe and ERPNext: [each month](../runbooks/MONTHLY_UPDATE.md), and not together with our own apps.

Agree the time with the owner before step 5, with a limit after which everything goes back on (L-09).

**Going back.** Before the migrate: the old image. After it: the old image and the backup of step 6 together. After the first real order: correct forward.

## Set-up scripts for ERPNext

They live in [`erpnext/`](../../erpnext/README.md). Each is a dry run until `--apply`. Read its list, apply, run it again: the second run must say 0.
