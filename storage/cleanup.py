#!/usr/bin/env python3
"""Carry out a dry-run list from lifecycle.py, on staging or a computer only.

    cleanup.py run     --host H --list storage-....json            say what it would do now
    cleanup.py run     --host H --list storage-....json --delete   do it
    cleanup.py restore --host H --name FILE                        bring a dump back out of quarantine

Safety: it removes an item only if the list named it AND a new scan, made while it holds every
deployment lock, still says it may go. Then it looks once more at that one item. Images go without
--force, so Docker itself refuses one that a container uses. Dumps move to a quarantine folder on
the same disk and are deleted after the quarantine hours. Volumes, databases and user files have
no code here at all. Production is refused.
To interrupt it: Ctrl+C, a stop signal, or the file STOP in the state folder. It finishes the one
item it is on. The next run is safe at any time. See README.md.
"""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
import signal
import stat
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lifecycle as lc  # noqa: E402

KINDS = ("image", "dump", "build-cache")
QUARANTINE = ".storage-quarantine"
MIN_QUARANTINE_HOURS = 72


class Journal:
    """One line for each step, written to the disk before the step is done."""

    def __init__(self, folder, run):
        self.path, self.run = Path(folder, "journal.jsonl"), run

    def write(self, step, **more):
        line = json.dumps({"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds"), "run": self.run, "step": step, **more})
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
        try:
            os.write(fd, line.encode() + b"\n")
            os.fsync(fd)
        finally:
            os.close(fd)

    def lines(self):
        out = []
        for line in self.path.read_text().splitlines() if self.path.exists() else []:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue  # half a line, from a machine that stopped while writing
        return out

    def unfinished(self):
        begun = {}
        for x in self.lines():
            if x["step"] == "begin":
                begun[x["run"], x["id"]] = x
            elif x["step"] in ("done", "skipped", "failed", "found-unfinished"):
                begun.pop((x.get("of_run", x["run"]), x.get("id")), None)
        return list(begun.values())


class Stop:
    def __init__(self, state):
        self.file, self.asked = Path(state, "STOP"), None

    def listen(self):
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(s, lambda n, _f: setattr(self, "asked", signal.Signals(n).name))

    def why(self):
        return self.asked or ("the file STOP exists" if self.file.exists() else None)


def docker(*args):
    return subprocess.run(["docker", *args], capture_output=True, text=True, timeout=900)


def lock(path, create=False):
    """An exclusive lock, or a refusal. It never waits: a deployment goes first."""
    flags = os.O_RDWR | os.O_CREAT if create else os.O_RDONLY
    try:
        fd = os.open(path, flags | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    except OSError as err:
        raise lc.Refused(f"lock {path} cannot be opened: {err.strerror}")
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(fd)
        raise lc.Refused(f"lock {path} is held: something is being built, deployed or cleaned")
    return fd


def read_list(path, settings, now):
    s = os.lstat(path)
    if not stat.S_ISREG(s.st_mode) or s.st_uid != os.geteuid() or s.st_mode & 0o022:
        raise lc.Refused("the list must be a plain file of the user who runs this, and nobody else may write to it")
    text = Path(path).read_bytes()
    made = json.loads(text)
    if made["environment"] != settings["environment"]:
        raise lc.Refused("the list was made for another environment")
    if not lc.when(made["made"]) <= now <= lc.when(made["valid_until"]):
        raise lc.Refused("the list is too old: make a new report")
    if not made["plan"]["may_run"]:
        raise lc.Refused("the report says the list may not run: " + "; ".join(made["plan"]["stopped_by"]))
    return made["plan"]["items"], hashlib.sha256(text).hexdigest()


def running():
    return set(lc.read_docker("ps", "-q", "--no-trunc").split())


def in_registry(item):
    refs = [n for n in item["names"] if "@sha256:" in n]
    return any(docker("buildx", "imagetools", "inspect", r).returncode == 0 for r in refs)


def remove_image(item, settings):
    if item["owner"] not in settings["clean_up"].get("rebuildable_owners", []) and not in_registry(item):
        return "skipped", "no copy in a registry, and its team has not said it can be built again"
    users = lc.read_docker("ps", "-aq", "--no-trunc").split()
    if users and item["id"] in {c["Image"] for c in json.loads(lc.read_docker("container", "inspect", *users))}:
        return "skipped", "a container uses it now"
    try:
        now_is = json.loads(lc.read_docker("image", "inspect", item["id"]))[0]
    except RuntimeError:
        return "skipped", "already gone"
    if sorted((now_is.get("RepoTags") or []) + (now_is.get("RepoDigests") or [])) != sorted(item["names"]):
        return "skipped", "its names changed since the scan"
    said = ""
    for ref in (now_is.get("RepoTags") or now_is.get("RepoDigests") or [item["id"]]):
        done = docker("image", "rm", ref)  # never --force
        if done.returncode:
            return "failed", "Docker refused: " + done.stderr.strip()[:200]
        said = done.stdout
    return "done", f"{said.count('Deleted:')} parts deleted"


def same_file(item, s):
    return stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and (s.st_ino, s.st_dev, s.st_mtime) == (item["inode"], item["device"], item["mtime"])


def quarantine_dump(item, stamp):
    path = Path(item["id"])
    top = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            if not same_file(item, os.lstat(path.name, dir_fd=top)):
                return "skipped", "it changed since the scan"
        except FileNotFoundError:
            return "skipped", "already gone"
        try:
            os.mkdir(QUARANTINE, 0o700, dir_fd=top)
        except FileExistsError:
            pass
        aside = os.open(QUARANTINE, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=top)
        try:
            os.rename(path.name, f"{stamp}--{path.name}", src_dir_fd=top, dst_dir_fd=aside)
        finally:
            os.close(aside)
        return "done", "moved to quarantine"
    finally:
        os.close(top)


def set_aside(folder):
    """Dumps in quarantine that this program put there, with the time it did."""
    where = Path(folder["path"], QUARANTINE)
    for p in sorted(where.iterdir()) if where.is_dir() and not where.is_symlink() else []:
        stamp, _, name = p.name.partition("--")
        try:
            yield p, name, dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
        except ValueError:
            continue  # not ours


def empty_quarantine(settings, journal, now, delete):
    hours = settings["clean_up"]["quarantine_hours"]
    for folder in settings["host"].get("folders") or []:
        for p, name, since in set_aside(folder) if folder["kind"] == "dumps" else []:
            if now - since < dt.timedelta(hours=hours) or not stat.S_ISREG(p.lstat().st_mode):
                continue
            if delete:
                journal.write("begin", id=str(p), kind="quarantine", bytes=p.lstat().st_size)
                p.unlink()
                journal.write("done", id=str(p), note=f"deleted after {hours} hours in quarantine")
            else:
                print(f"would delete for good: {p}")


def trim_cache(item, limits):
    done = docker("buildx", "prune", "--builder", "default", "--force", "--filter", f"until={limits['min_age_hours']}h",
                  "--max-used-space", str(int(limits["build_cache_limit_gb"] * 1000)) + "mb")
    if done.returncode:
        return "failed", done.stderr.strip()[:200]
    return "done", (done.stdout.strip().splitlines() or ["nothing old enough"])[-1]


def clean_settings(host_file, policy_file):
    settings = lc.load_settings(host_file, policy_file)
    own = settings["host"].get("clean_up")
    if settings["environment"] == "production":
        raise lc.Refused("this program does not clean production")
    if not own or not own.get("state_dir") or not set(own.get("kinds") or []) or not set(own["kinds"]) <= set(KINDS):
        raise lc.Refused(f"clean-up is not switched on here (clean_up.state_dir and clean_up.kinds from {KINDS})")
    if not own.get("owners") or "unknown" in own["owners"]:
        raise lc.Refused("clean_up.owners must name the teams that agreed; what belongs to any other team stays")
    if own.setdefault("quarantine_hours", MIN_QUARANTINE_HOURS) < MIN_QUARANTINE_HOURS:
        raise lc.Refused(f"quarantine is at least {MIN_QUARANTINE_HOURS} hours")
    return {**settings, "clean_up": own}


def run(settings, list_file, delete=False, now=None, between=None):
    """Returns the counts. `between` is called before each item; the tests use it to act in the gap."""
    now = now or dt.datetime.now(dt.timezone.utc)
    own, host = settings["clean_up"], settings["host"]
    state, stop = Path(own["state_dir"]), Stop(own["state_dir"])
    listed, print_of_list = read_list(list_file, settings, now)
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    held = [lock(state / "clean-up.lock", create=True)]
    counts = {"done": 0, "skipped": 0, "failed": 0, "bytes_expected": 0, "stopped": None}
    try:
        if stop.why():
            raise lc.Refused(stop.why())
        stop.listen()
        for path in host.get("locks") or []:
            held.append(lock(path))
        journal = Journal(state, now.strftime("%Y%m%dT%H%M%SZ") + "-" + str(os.getpid()))
        for x in journal.unfinished():
            journal.write("found-unfinished", id=x["id"], of_run=x["run"])  # the new scan decides again
        # The locks are ours now, so only processes can still say "busy".
        facts = lc.scan({**settings, "host": {**host, "locks": []}})
        fresh = lc.make_report(settings, facts, now)
        if fresh["plan"]["stopped_by"]:
            raise lc.Refused("; ".join(fresh["plan"]["stopped_by"]))
        still = {(i["kind"], i["id"]): i for i in fresh["plan"]["items"]}
        items = [still[i["kind"], i["id"]] for i in listed if (i["kind"], i["id"]) in still and i["kind"] in own["kinds"]
                 and (i["kind"] == "build-cache" or still[i["kind"], i["id"]]["owner"] in own["owners"])]
        before, free = running(), lc.scan_disk((host.get("disks") or ["/"])[0])["free"]
        if delete:
            journal.write("start", list=print_of_list, listed=len(listed), still_allowed=len(items), free=free)
        for item in items:
            if between:
                between(item)
            why = stop.why() or "; ".join(lc.busy([])) or (len(before - running()) and "a container that ran before the clean-up no longer runs")
            if why:
                counts["stopped"] = why
                break
            if not delete:
                print(f"would remove: {item['kind']} {(item.get('names') or [item['id']])[0]} ({item['why']})")
                continue
            journal.write("begin", id=item["id"], kind=item["kind"], names=item.get("names"), owner=item["owner"], bytes=item["bytes"], why=item["why"])
            if item["kind"] == "image":
                outcome, note = remove_image(item, settings)
            elif item["kind"] == "dump":
                outcome, note = quarantine_dump(item, now.strftime("%Y%m%dT%H%M%SZ"))
            else:
                outcome, note = trim_cache(item, settings["limits"])
            journal.write(outcome, id=item["id"], note=note)
            counts[outcome] += 1
            counts["bytes_expected"] += item["bytes"] if outcome == "done" and item["kind"] != "dump" else 0
        if not counts["stopped"] and "dump" in own["kinds"]:
            empty_quarantine(settings, journal, now, delete)
        if delete:
            counts["free_before"], counts["free_after"] = free, lc.scan_disk((host.get("disks") or ["/"])[0])["free"]
            journal.write("end", **counts)
        return counts
    finally:
        for fd in held:
            os.close(fd)


def restore(settings, name):
    found = [(p, Path(f["path"], n)) for f in settings["host"].get("folders") or [] if f["kind"] == "dumps" for p, n, _ in set_aside(f) if n == name]
    if len(found) != 1:
        raise lc.Refused(f"{len(found)} files in quarantine are called {name}")
    aside, home = found[0]
    os.link(aside, home, follow_symlinks=False)  # fails if a file of that name exists, so nothing is overwritten
    aside.unlink()
    Journal(settings["clean_up"]["state_dir"], "restore").write("restored", id=str(home))
    return home


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="do", required=True)
    for name in ("run", "restore"):
        p = sub.add_parser(name)
        p.add_argument("--host", required=True)
        p.add_argument("--policy", default=str(lc.HERE / "policy.json"))
        if name == "run":
            p.add_argument("--list", required=True)
            p.add_argument("--delete", action="store_true")
        else:
            p.add_argument("--name", required=True)
    args = parser.parse_args(argv)
    settings = clean_settings(args.host, args.policy)
    if args.do == "restore":
        print(restore(settings, args.name))
        return 0
    counts = run(settings, args.list, args.delete)
    print(json.dumps(counts))
    return 1 if counts["failed"] or counts["stopped"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (lc.Refused, RuntimeError, OSError, ValueError, KeyError) as err:
        sys.exit(f"Stopped: {err}")
