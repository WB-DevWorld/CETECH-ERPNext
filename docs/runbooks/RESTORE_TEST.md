# Restore test: bring a copy back, and time it

A copy is proven by a restore. This test takes the newest copy from where it is kept, brings it back into a new, empty site that can reach nobody, compares it with what was recorded, and says how long each part took. It changes nothing on the real site.

| | |
|---|---|
| **When** | Each quarter: the first Monday of January, April, July and October. Also after a change of the place, the key or the way copies are made, and before a big update |
| **Who** | The release owner starts it and reads the result. The owner gives the bucket key. Once a year the [second key holder](SECOND_KEY_HOLDER.md) does it alone, with this page only |
| **Where** | The staging server or a rented one. **Not on a server that sells.** Docker, and free space of four times the size of the copy |
| **How long** | The test says it. Plan an hour for the first time |

## What it does

[`sites/restore_test.sh`](../../sites/restore_test.sh) makes a throwaway database, cache and bench on a network with no way out, and runs [`sites/restore_test.py`](../../sites/restore_test.py) in it:

1. The files: checksums against the record, the database unpacks to its last line, each archive writes only into its own folder.
2. A new site with a new name and a new database. A site that exists is refused. Its doors are closed before the first record is loaded: scheduler paused, email muted, maintenance page on, and no queue, so no job can be handed to a worker.
3. The database and both file archives are loaded.
4. The copy's own encryption key is tried on every key stored in it. Then every store is set to Disabled, everything else that reaches outside is switched off, and all stored keys are wiped from the copy.
5. Every file is compared with the archive, the main record types are counted and compared, and the database checks its own tables.
6. The site, its database and the fetched files are removed.

## Steps

Words in `<...>` are filled in on the server. They are private and never written here.

**1. The record, on the real site, after the night's copy.** It holds the checksum of each file and the counts up to the moment of the copy. It only reads the site.

```bash
docker cp sites/restore_test.py <backend container>:/tmp/restore_test.py
docker exec -w /home/frappe/frappe-bench/sites <backend container> ../env/bin/python /tmp/restore_test.py record <site>
```

It says which file it wrote, `<stamp>-...-record.json`, beside the copy. Take that small file to the test server. The nightly upload does not take it along by itself.

**2. The settings, on the test server.** A file that only root can read, `chmod 600`, with a bucket key that can only list and read:

```text
RESTORE_S3_BUCKET=
RESTORE_S3_PREFIX=
RESTORE_S3_ENDPOINT=
RESTORE_S3_REGION=
RESTORE_S3_KEY_ID=
RESTORE_S3_SECRET=
```

**3. The test.** `IMAGE` is the image the copy was made with, by digest: [`release/manifests/production.json`](../../release/manifests/production.json).

```bash
IMAGE=<image@sha256:...> SETTINGS=<file> RECORD=<record file> sites/restore_test.sh bucket
```

Another copy than the newest: `sites/restore_test.sh bucket 20270101_020000`. A copy that lies in a folder already: `IMAGE=... sites/restore_test.sh <folder>`.

**4. Remove the settings file,** and take back the bucket key if it was made for this test.

## Reading the result

| It says | It means | Do |
|---|---|---|
| **PASSED** | The files are the ones recorded, every file and count came back, the key opens what it should | Write the row below |
| **RESTORED, NOT FULLY PROVED** | It came back, but something could not be compared. The lines "not proved" say what: usually the record is missing | Find the record, or say in the row what was not proved |
| **FAILED** | The line under it says why | Tell the owner the same day. The copy of the night before is tried next. This goes before all other work |

"Look at" lines are for a person: a copy older than 36 hours, or files that records name and the copy does not hold.

**Counts that differ** although the copy is good: a record deleted on the real site between the copy and the record. Make the record soon after the copy. Records made after the copy do not matter; they are not counted.

An encrypted set (`-enc` in its names) is refused: decrypt it first.

## What it does not prove

Sign-in, pages, workers and email on the restored site; that the shops and the site agree again afterwards ([Backup and recovery](../operations/BACKUP_AND_RECOVERY.md), "After a restore from an older copy"); codes given out since the copy ([ADR-0039](../adr/0039-a-restore-is-an-event.md)); losing a whole server. Once a year, do the long list of [FROM_CETECH_PLATFORM](FROM_CETECH_PLATFORM.md#2-what-a-restore-rehearsal-must-show-from-restore_rehearsalmd) as well.

## Results

One row for each test, without names, sizes or counts. The result file itself holds counts: it stays private.

| Date | From | Result | Minutes in all | Not proved, or what was done about it |
|---|---|---|---|---|
| 25 December 2026 | Made-up data on a development machine, 10,000 products, 200 MB of database, by way of the script only | PASSED | 1 | Production's own copy has **not** been tried this way yet, and neither has its bucket |
