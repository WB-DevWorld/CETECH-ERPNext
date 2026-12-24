# Storage report

Says what uses storage on a server, who owns it, and what a clean-up would remove and why. **It cannot delete anything.** It is the first step of managing storage as a lasting task instead of clearing a disk when it is full.

State on 24 December 2026: built and tested. Not installed on any server.

## What is here

| File | What it is |
|---|---|
| `lifecycle.py` | The program: `report` and `compare`. Python 3.9 or newer, nothing else |
| `policy.json` | The limits for every server. A change is a pull request |
| `host.example.json` | What a server says about itself: owners, release files, deployment locks, folders. The real file stays on the server, because this repository is public |
| `storage-report.service`, `.timer` | One report a day at 03:30 UTC, at the lowest priority |
| `tests/` | What must hold. Run on every pull request |

## How an item is judged

The first line that fits wins, and only the last lets an image go.

1. A container uses it, running or stopped: kept.
2. A release file cannot be read: every image is kept.
3. A release file names it, by digest, revision or tag: kept. This is the way back.
4. Marked with the label `storage.keep`, or in `keep_images`: kept.
5. Its age is unknown, or it is younger than the limit: kept.
6. No known owner, or two: kept.
7. One of the newest of its repository: kept.
8. Otherwise a clean-up could remove it.

| Kind | Rule |
|---|---|
| Volumes | Never chosen. One that no container uses is shown as a question for a person |
| Databases | Not read at all, beyond the size of their volume |
| User files | Only the total size of the folder. No names are read into the report |
| Database dumps | Chosen only on staging, when a copy elsewhere is proven, past their days, and never the newest ones |
| Build cache | Only what is over the limit and not in use |
| Production | Images and dumps are kept longer; backups and cache are never chosen |

A server's own file may make a limit stricter. A weaker one is refused.

The report also says when a clean-up may not run at all: a deployment lock is held, a build, pull or push is running, or the list is larger than 15 GB or 30% of the images. It reads who holds a lock; it never takes one, because that could make a deployment skip its turn.

## Sizes

An image's size as Docker shows it counts layers that other images share. The report counts only what is the image's own, so its total is the least that would come free. Images that share layers only with each other free more.

## Use it

Once, by hand, on a server (root, so that it can read the size of the container logs):

```bash
python3 lifecycle.py report --host host.json --out reports
python3 lifecycle.py compare reports/OLDER.json reports/NEWER.json
```

Every day:

```bash
install -d -m 0755 /opt/storage-lifecycle /etc/storage-lifecycle
install -m 0644 lifecycle.py policy.json /opt/storage-lifecycle/
install -m 0600 host.json /etc/storage-lifecycle/
install -m 0644 storage-report.service storage-report.timer /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now storage-report.timer
```

Take it away: `systemctl disable --now storage-report.timer`, then delete those files. Nothing depends on them.

Reports hold names of images, containers and folders. They stay on the server and never go into a public repository.

## Tests

```bash
python3 -m unittest storage/tests/test_report.py
```

They need no Docker, except one that checks on a real Docker that a report changes nothing.
