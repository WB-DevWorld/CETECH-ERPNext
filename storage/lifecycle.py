#!/usr/bin/env python3
"""Read what uses storage on a machine, and say what a clean-up would remove and why.

This program cannot delete anything. It has no code that removes a file, and every Docker
command goes through read_docker(), which refuses all but the reading commands listed there.

    lifecycle.py report --host /etc/storage-lifecycle/host.json --out DIR   scan, classify, write
    lifecycle.py compare before.json after.json                             what changed between two

The rule that matters most: an item is kept unless every test says it may go. What is unknown,
unreadable, in use, named by a release or young is kept, and the report says why.
Needs Python 3.9 or newer and nothing else. See README.md.
"""
import argparse
import datetime as dt
import fnmatch
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GB = 1000 ** 3  # as Docker counts
READING = {("ps",), ("system", "df"), ("image", "ls"), ("image", "inspect"), ("container", "inspect")}
UNITS = {"B": 1, "KB": 1e3, "MB": 1e6, "GB": 1e9, "TB": 1e12}


class Refused(Exception):
    """A command or a setting this program will not accept."""


def read_docker(*args):
    if tuple(args[:1]) not in READING and tuple(args[:2]) not in READING:
        raise Refused("not a reading command: docker " + " ".join(args[:2]))
    done = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=600)
    if done.returncode:
        raise RuntimeError(f"docker {' '.join(args[:2])}: {done.stderr.strip()[:300]}")
    return done.stdout


def size(text):
    m = re.fullmatch(r"([\d.]+)\s*([kKMGT]?B)(?:\s*\(.*\))?", str(text).strip())
    return int(float(m[1]) * UNITS[m[2].upper()]) if m else 0


def when(text):
    """A time from Docker as UTC, or None. Docker writes year 1 for "never"."""
    m = re.match(r"(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d:\d\d)(\.\d+)?\s*(Z|[+-]\d\d:?\d\d)?", str(text or ""))
    if not m or m[1].startswith("0001"):
        return None
    zone = (m[4] or "Z").replace("Z", "+00:00")
    zone = zone if ":" in zone else zone[:3] + ":" + zone[3:]
    return dt.datetime.fromisoformat(f"{m[1]}T{m[2]}{((m[3] or '.') + '000000')[:7]}{zone}").astimezone(dt.timezone.utc)


# ---- settings -------------------------------------------------------------------------------

def load_settings(host_file, policy_file=HERE / "policy.json"):
    """The shared limits with the server's own on top. A server may keep more, never less."""
    policy, host = json.loads(Path(policy_file).read_text()), json.loads(Path(host_file).read_text())
    env = host.get("environment")
    if env not in policy["environments"]:
        raise Refused(f"environment must be one of {sorted(policy['environments'])}, not {env!r}")
    limits = dict(policy["environments"][env])
    for key, own in (host.get("limits") or {}).items():
        if key not in limits:
            raise Refused(f"unknown limit {key}")
        smaller_is_stricter = key.startswith("plan_max")
        if (own > limits[key]) if smaller_is_stricter else (own < limits[key]):
            raise Refused(f"{key}={own} is weaker than the shared rule {limits[key]}")
        limits[key] = own
    for folder in host.get("folders") or []:
        if folder.get("kind") not in ("dumps", "user-files", "measure"):
            raise Refused(f"folder kind {folder.get('kind')!r} is unknown")
        if folder["kind"] == "dumps":
            if folder.get("keep_days", 0) < policy["dumps"]["min_days"] or \
                    folder.get("keep_newest", 0) < policy["dumps"]["min_newest"]:
                raise Refused(f"{folder['path']}: dumps are kept at least {policy['dumps']['min_days']} days "
                              f"and the newest {policy['dumps']['min_newest']}")
            if not folder.get("pattern") or "/" in folder["pattern"]:
                raise Refused(f"{folder['path']}: dumps need a file name pattern without a slash")
    return {"policy": policy, "host": host, "environment": env, "limits": limits}


# ---- scan: facts only -----------------------------------------------------------------------

def scan_docker():
    ids = [json.loads(line)["ID"] for line in read_docker("ps", "-a", "--no-trunc", "--format", "{{json .}}").splitlines()]
    containers = []
    for c in json.loads(read_docker("container", "inspect", *ids)) if ids else []:
        log = c.get("LogPath") or ""
        try:
            log_bytes = sum(p.stat().st_size for p in Path(log).parent.glob(Path(log).name + "*")) if log else 0
        except OSError:
            log_bytes = None  # needs root; unknown is said, not guessed
        conf = c["HostConfig"].get("LogConfig") or {}
        containers.append({
            "id": c["Id"], "name": c["Name"].lstrip("/"), "image": c["Image"], "running": c["State"]["Running"],
            "asked_for": c["Config"].get("Image"), "project": (c["Config"].get("Labels") or {}).get("com.docker.compose.project"),
            "volumes": [m["Name"] for m in c.get("Mounts") or [] if m.get("Type") == "volume"],
            "log_bytes": log_bytes,
            "log_limited": conf.get("Type") in ("none", "local", "journald", "syslog") or "max-size" in (conf.get("Config") or {}),
        })
    df = json.loads(read_docker("system", "df", "-v", "--format", "{{json .}}"))
    alone = {}
    for row in df.get("Images") or []:
        alone[row["ID"]] = size(row.get("UniqueSize"))
    image_ids = sorted(set(read_docker("image", "ls", "-a", "-q", "--no-trunc").split()))
    images = []
    for i in json.loads(read_docker("image", "inspect", *image_ids)) if image_ids else []:
        times = [t for t in (when(i.get("Created")), when((i.get("Metadata") or {}).get("LastTagTime"))) if t]
        images.append({
            "id": i["Id"], "tags": i.get("RepoTags") or [], "digests": i.get("RepoDigests") or [],
            "bytes": i.get("Size") or 0,
            "alone_bytes": next((v for k, v in alone.items() if i["Id"].startswith(k) or k in i["Id"]), 0),
            "since": max(times).isoformat() if times else None, "labels": (i.get("Config") or {}).get("Labels") or {},
        })
    volumes = [{"name": v["Name"], "bytes": size(v.get("Size")), "attached": any(v["Name"] in c["volumes"] for c in containers)}
               for v in df.get("Volumes") or []]
    cache = [{"id": b.get("ID"), "bytes": size(b.get("Size")), "in_use": str(b.get("InUse")).lower() == "true",
              "shared": str(b.get("Shared")).lower() == "true"} for b in df.get("BuildCache") or []]
    return {"containers": containers, "images": images, "volumes": volumes, "cache": cache}


def scan_disk(path):
    v = os.statvfs(path)
    used = (v.f_blocks - v.f_bfree) * v.f_frsize
    open_to_all = used + v.f_bavail * v.f_frsize
    return {"path": path, "bytes": v.f_blocks * v.f_frsize, "used": used, "free": v.f_bavail * v.f_frsize,
            "used_percent": round(100 * used / open_to_all, 1) if open_to_all else 0,
            "inodes_percent": round(100 * (v.f_files - v.f_ffree) / v.f_files, 1) if v.f_files else None}


def scan_folder(folder):
    """Sizes of a folder; single files only for dumps. Links are never followed, other disks never entered."""
    root = Path(folder["path"])
    out = {**{k: folder[k] for k in folder}, "bytes": 0, "files": 0, "items": [], "error": None}
    try:
        top = root.lstat()
        if not stat.S_ISDIR(top.st_mode):
            raise OSError("not a real folder (a link is not followed)")
        for at, dirs, names in os.walk(root, followlinks=False):
            dirs[:] = [d for d in dirs if os.lstat(os.path.join(at, d)).st_dev == top.st_dev]
            for name in names:
                s = os.lstat(os.path.join(at, name))
                out["files"] += 1
                out["bytes"] += s.st_blocks * 512
                if folder["kind"] == "dumps" and Path(at) == root:
                    out["items"].append({"name": name, "bytes": s.st_blocks * 512, "mtime": s.st_mtime, "uid": s.st_uid,
                                         "inode": s.st_ino, "device": s.st_dev, "plain": stat.S_ISREG(s.st_mode), "links": s.st_nlink})
        out["uid"], out["device"] = top.st_uid, top.st_dev
    except OSError as err:
        out["error"] = f"{type(err).__name__}: {err.strerror or err}"
    return out


def busy(locks, proc="/proc"):
    """Reasons to believe a build or deployment is running. Reads only: taking a lock, even for a
    moment, could make another team's deployment skip its turn."""
    reasons = []
    try:
        held = {tuple(line.split()[5].split(":")) for line in Path(proc, "locks").read_text().splitlines() if "->" not in line}
    except (OSError, IndexError):
        held = None
    for path in locks:
        try:
            s = os.stat(path)
        except FileNotFoundError:
            continue  # nobody has deployed yet
        except OSError:
            reasons.append(f"lock {path} cannot be read")
            continue
        mine = (f"{os.major(s.st_dev):02x}", f"{os.minor(s.st_dev):02x}", str(s.st_ino))
        if held is None or mine in held:
            reasons.append(f"lock {path} is held" if held is not None else "the list of locks cannot be read")
    for entry in Path(proc).glob("[0-9]*/cmdline"):
        try:
            words = entry.read_bytes().decode(errors="replace").split("\0")
        except OSError:
            continue
        program = os.path.basename(words[0]) if words else ""
        if program in ("docker", "docker-buildx", "docker-compose", "buildctl") and \
                (any(w in ("build", "bake", "--build", "pull", "push", "load") for w in words[1:])
                 or ("compose" in words[1:2] or program == "docker-compose") and any(w in ("up", "create") for w in words[1:])):
            reasons.append(f"process {entry.parent.name} runs {program} build, pull, push or compose up")
    return reasons


def read_release_files(paths):
    """Every image a release names: digests, 40-letter revisions and whole references."""
    names, unreadable = set(), []
    for path in paths:
        try:
            text = Path(path).read_text(errors="replace")
        except OSError:
            unreadable.append(path)
            continue
        names |= set(re.findall(r"sha256:[0-9a-f]{64}", text)) | set(re.findall(r"\b[0-9a-f]{40}\b", text))
        names |= set(re.findall(r"[\w.\-/:]+/[\w.\-/]+:[\w.\-]+", text))
        names |= {f"tag:{t}" for t in re.findall(r"(?m)^\s*(?:\w*IMAGE_TAG|\w*REVISION)\s*=\s*[\"']?([\w.\-]+)", text)}
    return names, unreadable


KEEP_LABELS = ("storage.keep", "cetech.storage.keep")  # the second is the Medusa team's


# ---- classify: every item gets a decision and a reason ---------------------------------------

def repository(ref):
    ref = ref.split("@")[0]
    return ref.rsplit(":", 1)[0] if ":" in ref.rsplit("/", 1)[-1] else ref


def owner_of(image, owners):
    if image["labels"].get("storage.owner"):
        return image["labels"]["storage.owner"]
    found = {next((o for prefix, o in sorted(owners.items(), key=lambda kv: -len(kv[0])) if repository(ref).startswith(prefix)), None)
             for ref in image["tags"] + image["digests"]}
    return found.pop() if len(found) == 1 else None  # two owners, or one unknown name: unknown


def classify_images(docker, settings, releases, unreadable, now):
    limits, host = settings["limits"], settings["host"]
    used = {}
    for c in docker["containers"]:
        used.setdefault(c["image"], []).append(c["name"])
        for ref in (c["asked_for"] or "",):
            for i in docker["images"]:
                if ref and (ref in i["tags"] or ref in i["digests"]):
                    used.setdefault(i["id"], []).append(c["name"])
    newest = {}
    for i in sorted(docker["images"], key=lambda i: i["since"] or "9", reverse=True):
        for repo in {repository(r) for r in i["tags"] + i["digests"]}:
            newest.setdefault(repo, []).append(i["id"])
    out = []
    for i in docker["images"]:
        refs, owner = i["tags"] + i["digests"], owner_of(i, host.get("image_owners") or {})
        since = when(i["since"])
        age = (now - since).total_seconds() / 3600 if since else None
        ids = {i["id"]} | {r.split("@")[1] for r in i["digests"]}
        named = ids & releases or set(refs) & releases or \
            {t for t in i["tags"] if t.rsplit(":", 1)[-1] in releases or "tag:" + t.rsplit(":", 1)[-1] in releases}
        keep = limits["images_kept_per_repository"]
        if i["id"] in used:
            why = ("in-use", "used by container " + ", ".join(sorted(set(used[i["id"]]))[:3]))
        elif unreadable:
            why = ("unknown", "a release file cannot be read, so no image may go")
        elif named:
            why = ("release", "named by a release file")
        elif any(k in i["labels"] for k in KEEP_LABELS) or any(fnmatch.fnmatch(r, p) for r in refs for p in host.get("keep_images") or []):
            why = ("pinned", "marked to be kept")
        elif age is None:
            why = ("unknown", "its age is unknown")
        elif age < limits["min_age_hours"]:
            why = ("young", f"{age:.0f} hours old; {limits['min_age_hours']} are needed")
        elif refs and not owner:
            why = ("unknown", "no known owner")
        elif any(i["id"] in ids_[:keep] for ids_ in newest.values()):
            why = ("recent", f"one of the newest {keep} of its repository")
        else:
            why = (None, f"no container, no release, {age / 24:.0f} days old" + ("" if refs else ", has no name"))
        out.append({"kind": "image", "id": i["id"], "names": refs, "owner": owner or "unknown", "bytes": i["alone_bytes"],
                    "shown_bytes": i["bytes"], "decision": "keep" if why[0] else "candidate", "class": why[0] or "unused", "why": why[1]})
    return out


def classify_volumes(docker):
    return [{"kind": "volume", "id": v["name"], "owner": "unknown", "bytes": v["bytes"], "decision": "keep",
             "class": "in-use" if v["attached"] else "data",
             "why": "used by a container" if v["attached"] else "no container uses it, but it may hold data: a person must look"}
            for v in docker["volumes"]]


def classify_cache(docker, settings):
    total, held = sum(b["bytes"] for b in docker["cache"]), sum(b["bytes"] for b in docker["cache"] if b["in_use"])
    limit = int(settings["limits"]["build_cache_limit_gb"] * GB)
    over = min(max(0, total - limit), total - held)
    if settings["environment"] == "production":
        over = 0  # production builds nothing; a cache there is a question for a person
    return [{"kind": "build-cache", "id": "over-the-limit", "owner": "shared", "bytes": over, "shown_bytes": total,
             "limit_bytes": limit, "decision": "candidate" if over else "keep", "class": "over-limit" if over else "cache",
             "why": f"{total / GB:.1f} GB in {len(docker['cache'])} records, {held / GB:.1f} in use; the limit is {limit / GB:.0f} GB"}]


def classify_folder(folder, settings, now):
    base = {"owner": folder.get("owner") or "unknown", "folder": folder["path"]}
    if folder["error"]:
        return [{**base, "kind": "folder", "id": folder["path"], "bytes": 0, "decision": "keep", "class": "unknown", "why": folder["error"]}]
    if folder["kind"] != "dumps":
        mine = folder["kind"] == "user-files"
        return [{**base, "kind": "folder", "id": folder["path"], "bytes": folder["bytes"], "decision": "keep",
                 "class": "user-data" if mine else "measured", "why": "belongs to users; only its size is read" if mine else "measured only"}]
    out, seen = [], 0
    for item in sorted(folder["items"], key=lambda x: -x["mtime"]):
        days, match = (now.timestamp() - item["mtime"]) / 86400, fnmatch.fnmatch(item["name"], folder["pattern"])
        seen += bool(match and item["plain"])
        if not match:
            why = ("unknown", "its name is not one of the dumps")
        elif not item["plain"] or item["links"] > 1:
            why = ("unknown", "a link or special file, not a plain dump")
        elif item["uid"] != folder["uid"]:
            why = ("unknown", "belongs to another user than its folder")
        elif settings["environment"] == "production":
            why = ("data", "a production backup: only a person decides")
        elif not folder.get("copy_elsewhere_proven"):
            why = ("data", "no proven copy elsewhere: this may be the only one")
        elif seen <= folder["keep_newest"]:
            why = ("recent", f"one of the newest {folder['keep_newest']}")
        elif days < folder["keep_days"]:
            why = ("young", f"{days:.0f} days old; kept for {folder['keep_days']}")
        else:
            why = (None, f"{days:.0f} days old; kept for {folder['keep_days']}")
        out.append({**base, "kind": "dump", "id": str(Path(folder["path"], item["name"])), "bytes": item["bytes"], "inode": item["inode"],
                    "device": item["device"], "mtime": item["mtime"], "decision": "keep" if why[0] else "candidate",
                    "class": why[0] or "expired", "why": why[1]})
    return out


def make_report(settings, facts, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    host, limits, policy = settings["host"], settings["limits"], settings["policy"]
    docker = facts["docker"]
    releases, unreadable = facts["releases"]
    items = classify_images(docker, settings, releases, unreadable, now) + classify_volumes(docker) + classify_cache(docker, settings)
    for folder in facts["folders"]:
        items += classify_folder(folder, settings, now)
    chosen = [i for i in items if i["decision"] == "candidate"]
    stops = list(facts["busy"])
    total = sum(i["bytes"] for i in chosen)
    share = sum(i["kind"] == "image" for i in chosen) / max(1, len(docker["images"]))
    if total > limits["plan_max_gb"] * GB:
        stops.append(f"the list is larger than {limits['plan_max_gb']} GB: a person must look first")
    if share > limits["plan_max_image_share"]:
        stops.append(f"the list holds {share:.0%} of all images; more than {limits['plan_max_image_share']:.0%} needs a person")
    unlimited = [c["name"] for c in docker["containers"] if not c["log_limited"]]
    logs = [c["log_bytes"] for c in docker["containers"]]
    return {
        "made": now.isoformat(timespec="seconds"), "valid_until": (now + dt.timedelta(hours=policy["plan_valid_hours"])).isoformat(timespec="seconds"),
        "environment": settings["environment"], "limits": limits, "dry_run": True, "disks": facts["disks"],
        "alerts": [f"{d['path']} is {d['used_percent']}% full" for d in facts["disks"] if d["used_percent"] >= policy["warn_used_percent"]]
        + [f"{d['path']} has used {d['inodes_percent']}% of its file entries" for d in facts["disks"] if (d["inodes_percent"] or 0) >= policy["warn_used_percent"]]
        + [f"release file {p} cannot be read" for p in unreadable],
        "totals": {
            "images": len(docker["images"]), "images_shown_bytes": sum(i["bytes"] for i in docker["images"]),
            "containers": len(docker["containers"]), "volumes_bytes": sum(v["bytes"] for v in docker["volumes"]),
            "build_cache_bytes": sum(b["bytes"] for b in docker["cache"]),
            "logs_bytes": None if None in logs else sum(logs), "containers_without_log_limit": sorted(unlimited),
            "folders_bytes": {f["path"]: f["bytes"] for f in facts["folders"]},
            "owner_known_share": round(sum(i["owner"] != "unknown" for i in items) / len(items), 3) if items else None,
        },
        "plan": {"may_run": not stops, "stopped_by": stops, "bytes_at_least": total, "items": chosen},
        "kept": [i for i in items if i["decision"] == "keep"],
    }


def scan(settings):
    host = settings["host"]
    return {"docker": scan_docker(), "disks": [scan_disk(p) for p in host.get("disks") or ["/"]],
            "folders": [scan_folder(f) for f in host.get("folders") or []],
            "releases": read_release_files(host.get("release_files") or []), "busy": busy(host.get("locks") or [])}


# ---- for people -----------------------------------------------------------------------------

def gb(n):
    return "unknown" if n is None else f"{n / GB:.2f} GB"


def as_text(r):
    t = r["totals"]
    lines = [f"# Storage report, {r['environment']}, {r['made']}", "", "A dry run. Nothing was changed.", ""]
    lines += [f"- **Look:** {a}" for a in r["alerts"]]
    lines += [f"- Disk {d['path']}: {d['used_percent']}% used, {gb(d['free'])} free, {d['inodes_percent']}% of file entries" for d in r["disks"]]
    lines += [f"- {t['images']} images; {t['containers']} containers; volumes {gb(t['volumes_bytes'])}; build cache {gb(t['build_cache_bytes'])}; container logs {gb(t['logs_bytes'])}",
              f"- {len(t['containers_without_log_limit'])} containers have no log limit", "", "## What a clean-up would remove", ""]
    p = r["plan"]
    lines += [f"**It would not run now:** {s}." for s in p["stopped_by"]] + ([""] if p["stopped_by"] else [])
    if p["items"]:
        lines += [f"At least {gb(p['bytes_at_least'])}.", "", "| What | Owner | Frees | Why |", "|---|---|---|---|"]
        lines += [f"| {i['kind']} {(i.get('names') or [i['id']])[0][:90]} | {i['owner']} | {gb(i['bytes'])} | {i['why']} |"
                  for i in sorted(p["items"], key=lambda i: -i["bytes"])]
    else:
        lines += ["Nothing."]
    counts = {}
    for i in r["kept"]:
        n, b = counts.get((i["kind"], i["class"]), (0, 0))
        counts[i["kind"], i["class"]] = (n + 1, b + i["bytes"])
    lines += ["", "## What it keeps", "", "| Kind | Class | Items | Size of its own |", "|---|---|---|---|"]
    lines += [f"| {k} | {c} | {n} | {gb(b)} |" for (k, c), (n, b) in sorted(counts.items())]
    return "\n".join(lines) + "\n"


def compare(before, after):
    rows = [(f"Used on {d['path']}", b["used"], d["used"]) for d in after["disks"] for b in before["disks"] if b["path"] == d["path"]]
    rows += [(name, before["totals"][key], after["totals"][key]) for name, key in
             (("Volumes", "volumes_bytes"), ("Build cache", "build_cache_bytes"), ("Container logs", "logs_bytes"))]
    days = (when(after["made"]) - when(before["made"])).total_seconds() / 86400
    out = [f"From {before['made']} to {after['made']} ({days:.1f} days)", "", "| | Before | After | Change |", "|---|---|---|---|"]
    out += [f"| {n} | {gb(b)} | {gb(a)} | {'unknown' if None in (a, b) else f'{(a - b) / GB:+.2f} GB'} |" for n, b, a in rows]
    if rows and days > 0:
        out += ["", f"Growth: {(rows[0][2] - rows[0][1]) / GB / days:+.2f} GB a day."]
    return "\n".join(out) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="do", required=True)
    one = sub.add_parser("report")
    one.add_argument("--host", required=True)
    one.add_argument("--policy", default=str(HERE / "policy.json"))
    one.add_argument("--out", help="a folder for the two report files; without it the text is printed")
    two = sub.add_parser("compare")
    two.add_argument("before")
    two.add_argument("after")
    args = parser.parse_args(argv)
    if args.do == "compare":
        print(compare(json.loads(Path(args.before).read_text()), json.loads(Path(args.after).read_text())), end="")
        return 0
    settings = load_settings(args.host, args.policy)
    report = make_report(settings, scan(settings))
    if args.out:
        os.umask(0o077)  # names of images and folders are for the server's administrators
        name = Path(args.out, "storage-" + report["made"].replace(":", "").replace("+0000", "Z"))
        Path(args.out).mkdir(parents=True, exist_ok=True)
        Path(f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
        Path(f"{name}.md").write_text(as_text(report))
        print(f"{name}.md")
    else:
        print(as_text(report), end="")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (Refused, RuntimeError, OSError, ValueError) as err:
        sys.exit(f"Stopped, nothing was changed: {err}")
