# Backup and recovery

What must be kept, how it is brought back, and what has been proven. Where the copies are, and the keys to them, is private and with the owner.

## What makes a complete copy

All four, from the same moment. One missing makes the others much less useful.

| Part | Why |
|---|---|
| The database | Every record |
| Public and private files | Pictures, documents, attachments |
| The site's `encryption_key` | Without it no stored key or password can be read, and each must be typed again |
| Which image was running | An older image cannot run a newer database ([TECH_STACK.md](../engineering/TECH_STACK.md)) |

Also outside the site, and easy to forget: the settings in Dokploy (the owner), the Insights site's own database, and the files at each shop, which each shop's team keeps.

## How copies are made

| What | How | State |
|---|---|---|
| Production, nightly, off the server | A Dokploy schedule and the app `offsite_backups` | On ([CONNECTIONS.md](../CONNECTIONS.md) row 9) |
| Before each update | `sites/upgrade_site.sh`, and once by hand | Part of the steps |
| Staging | Its own bucket; by hand before risky work | See row 9 |

A job that ran is not a copy that exists. Look for the newest file, its size, and that it reads to the end (L-08). Each quarter the [restore test](../runbooks/RESTORE_TEST.md) brings one back and compares it. The upload step reports failure only by email and writes nothing in the Error Log.

## Bringing it back

Into an **empty** place, never over a running site.

0. Before you load anything: the checksums agree, `gzip -t` passes, and the last line of the database file says `-- Dump completed`. A file that was cut short can load without a clear error and leave tables missing.
1. A new site on the image the copy was made with: `bench new-site <name>`. A restore needs a site that exists.
2. Load the database with the site's own login; unpack both file archives.
3. Put the copy's `encryption_key` in the new site's config.
4. Before anything starts: email muted, scheduler off, sending off. A restored site believes it is the real one and will send to real shops.
5. Compare the record counts with those noted at the copy, **before** any migrate: a migrate makes missing tables again, empty, and hides that nothing came back (AccessLobby met this). Then `bench --site <name> migrate`, only if the image is newer than the copy.
6. Check it with the list in [FROM_CETECH_PLATFORM.md](../runbooks/FROM_CETECH_PLATFORM.md#2-what-a-restore-rehearsal-must-show-from-restore_rehearsalmd), section 2.
7. Then point people at it.

The commands that worked, and what did not, are in [deploy/staging](../../deploy/staging/README.md), "Rehearsal 1" and "Rehearsal 2".

After a restore from an older copy, the shops are ahead of the site. Before sending is switched on: read orders since the copy's time, run the comparison, and let a person look at the differences. The figures the site would send are old.

**Codes given out since the copy.** The counters come back with the data, so the site would give the same codes a second time, to other products, although they already stand on labels, in shops and in orders. Before anybody makes a product, move the PIM's counters forward by more than could have been given out since the copy. In `bench --site <name> console`:

```python
frappe.db.sql("update `tabSeries` set `current` = `current` + 1000 where `name` in ('CETECH-PIM-SKU-CODE', 'PIM-PM-', 'PIM-OFFER-')")
frappe.db.commit()
```

Use a larger number if more were made in a day. The gap does no harm. Order and invoice numbers have the same fault; whoever keeps the books decides about a gap there. *Read in the code on 24 December 2026 and not rehearsed* ([ADR-0039](../adr/0039-a-restore-is-an-event.md)).

## What a restore brings back

A copy is a true picture of its moment, so decisions made after it are gone. Two other teams met this ([DonLoft 26](https://github.com/WB-DevWorld/DonLoft/blob/main/docs/knowledge/LESSONS_LEARNED.md), [AccessLobby 66](https://github.com/WB-DevWorld/AccessLobby/blob/main/docs/handoff/LESSONS_LEARNED.md)). INFERRED for our system, not rehearsed. Before sending is switched on again, ask the owner and each reviewer what they did since the copy, and do it again:

- products and offers that were stopped or taken back;
- users and rights that were removed, and keys that were replaced;
- customers' details that were erased on request;
- prices and approvals that were withdrawn.

If the old database can still be read, compare these with it instead of asking.

### What the shops would be told

Matlao's team asked on 25 December 2026 what the Bridge would send twice, or send although it had been stopped. *Read in the Bridge's code that day (`ba03a81`), not rehearsed.* Nothing goes while the stores' Outbound Mode is not Live. Once it is:

| What | What would happen | So |
|---|---|---|
| Changes that waited on the send list at the moment of the copy | They go out, although newer ones went since. An old stock figure or price can replace a new one until the next round | Before Live, cancel waiting stock figures, prices and products. The rounds work them out again |
| Stock | The Medusa round compares with the shop and puts back the site's figure. That figure is too high by every sale and delivery the copy does not know. A WooCommerce shop is compared only with what was last sent, so a wrong figure there can also stay | Enter the lost deliveries and sales first, then count |
| A product stopped since the copy | It stays stopped at first, because nothing looks changed. The next change to its words or price sends it with its sales channels, **and it is on sale again** at Medusa. At WooCommerce the Bridge never publishes a stopped product again | Stop it again in the PIM before Live. The daily comparison shows such products as Sales Channels Differ. Do not answer that with "send even if nothing changed" |
| Orders placed since the copy | They are read again and can become drafts again. Nothing is made twice at the shop. **An order already delivered can look undelivered here** | Compare each with the shop before anybody packs |
| Deliveries told to a shop | The order is read first, and the same Delivery Note is never told twice. A note written again under another number is a new one to the Bridge | Look at the order in the shop first |
| A change that was being sent at the moment of the copy | It becomes Not Confirmed and waits for a person | Look at the shop, then settle it |

An order, a payment and a delivery are the three to check by hand. The rest comes right by itself once ERPNext is right.

## What has been proven

| Claim | Status |
|---|---|
| A production copy loads and migrates | VERIFIED: 16 December twice, and again on 23 and 24 December for the launch update |
| The migrate takes about a minute | VERIFIED: 39 to 71 seconds on those copies |
| Loading a copy back during work | HISTORICAL: staging was put back from a copy ten minutes after a clash (L-40) |
| The script of the [restore test](../runbooks/RESTORE_TEST.md) fetches, checks, restores, compares and removes | VERIFIED on 25 December 2026 with made-up data and a stand-in for the bucket |
| The off-site copy, fetched from the real bucket, restores | UNKNOWN: the rehearsals used copies taken from the server, and the restore test has not been run on production's bucket yet |
| Losing the whole database server | UNKNOWN: never rehearsed |
| How much may be lost, and how long the shop may be down | UNKNOWN: the owner has not been asked for a figure. With one copy each night, up to a day's work could be lost |

## If a whole server is lost

RECOMMENDED order; not rehearsed:

1. The owner is told, and tills go to paper.
2. A new server with the same role, from `deploy/production/` and the settings kept in Dokploy.
3. The database first, then workers, then the application.
4. The newest copy from the bucket, as above.
5. Orders since the copy: read from the shops. Till sales since then: from paper.

The next steps are R-16 (the first [restore test](../runbooks/RESTORE_TEST.md) from the real bucket), a [second key holder](../runbooks/SECOND_KEY_HOLDER.md) and the owner's two figures above.
