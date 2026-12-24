"""The report protects first and only then looks for what may go. No Docker needed."""
import ast
import datetime as dt
import fcntl
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import lifecycle as lc  # noqa: E402

NOW = dt.datetime(2026, 12, 24, 12, tzinfo=dt.timezone.utc)
SHA = "a" * 40


def image(n, repo="reg/team-a/app", days=30, **more):
    tags = [f"{repo}:v{n}"] if repo else []
    return {"id": f"sha256:{n:064x}", "tags": tags, "digests": [], "bytes": 10 ** 9, "alone_bytes": 10 ** 8,
            "since": (NOW - dt.timedelta(days=days + n / 100)).isoformat(), "labels": {}, **more}


def container(img, name="app", running=True, **more):
    return {"id": name, "name": name, "image": img["id"], "running": running, "asked_for": None, "project": None,
            "volumes": [], "log_bytes": 0, "log_limited": True, **more}


def settings(env="staging", limits=None, **host):
    with tempfile.TemporaryDirectory() as d:
        Path(d, "host.json").write_text(json.dumps(
            {"environment": env, "image_owners": {"reg/team-a/": "team-a", "reg/team-b/": "team-b"}, "limits": limits or {}, **host}))
        return lc.load_settings(Path(d, "host.json"))


def report(images=(), containers=(), volumes=(), cache=(), folders=(), releases=(), unreadable=(), busy=(), conf=None):
    facts = {"docker": {"images": list(images), "containers": list(containers), "volumes": list(volumes), "cache": list(cache)},
             "disks": [{"path": "/", "bytes": 100, "used": 50, "free": 50, "used_percent": 50.0, "inodes_percent": 10.0}],
             "folders": list(folders), "releases": (set(releases), list(unreadable)), "busy": list(busy)}
    return lc.make_report(conf or settings(), facts, NOW)


def chosen(r):
    return {i["id"] for i in r["plan"]["items"]}


def reason(r, item_id):
    return next(i["class"] for i in r["kept"] if i["id"] == item_id)


class CannotChangeAnything(unittest.TestCase):
    def test_no_code_that_deletes(self):
        tree = ast.parse((ROOT / "lifecycle.py").read_text())
        called = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "") for n in ast.walk(tree) if isinstance(n, ast.Call)}
        self.assertFalse(called & {"unlink", "remove", "rmdir", "rmtree", "removedirs", "rename", "replace_file", "truncate", "system", "Popen", "flock", "kill"})
        runs = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "run"]
        self.assertEqual(len(runs), 1, "Docker is called from one place only")

    def test_every_other_docker_command_is_refused(self):
        for words in (["rmi", "x"], ["image", "rm", "x"], ["image", "prune"], ["system", "prune", "-af"], ["volume", "rm", "x"], ["builder", "prune"],
                      ["buildx", "prune"], ["rm", "x"], ["exec", "x", "ls"], ["stop", "x"], ["run", "x"], ["compose", "down"]):
            with self.assertRaises(lc.Refused):
                lc.read_docker(*words)


class RunningApplications(unittest.TestCase):
    """Safety point 1."""

    def test_an_image_in_use_is_kept_however_old(self):
        images = [image(n, days=400) for n in range(1, 9)]
        r = report(images, [container(images[7]), container(images[6], "stopped", running=False)])
        self.assertEqual(reason(r, images[7]["id"]), "in-use")
        self.assertEqual(reason(r, images[6]["id"]), "in-use", "a stopped container may be started again")
        self.assertIn(images[5]["id"], chosen(r))

    def test_an_image_asked_for_by_name_is_kept(self):
        images = [image(n, days=400) for n in range(1, 9)]
        r = report(images, [container(image(99), asked_for=images[5]["tags"][0])])
        self.assertEqual(reason(r, images[5]["id"]), "in-use")


class ApplicationData(unittest.TestCase):
    """Safety point 2."""

    def test_volumes_are_never_chosen(self):
        for env in ("staging", "production", "computer"):
            r = report(volumes=[{"name": "db", "bytes": 9, "attached": True}, {"name": "f" * 64, "bytes": 9, "attached": False}], conf=settings(env))
            self.assertEqual(chosen(r), set())
            self.assertEqual(reason(r, "f" * 64), "data")

    def test_a_dump_without_a_proven_second_copy_is_kept(self):
        self.assertEqual(self.dumps(copy_elsewhere_proven=False)[0], set())

    def test_old_dumps_go_and_the_newest_stay(self):
        gone, _ = self.dumps(copy_elsewhere_proven=True)
        self.assertEqual(gone, {"d-5.dump", "d-6.dump", "d-7.dump", "d-8.dump"})

    def test_production_backups_wait_for_a_person(self):
        self.assertEqual(self.dumps("production", copy_elsewhere_proven=True)[0], set())

    def dumps(self, env="staging", **more):
        with tempfile.TemporaryDirectory() as d:
            for n in range(1, 9):
                p = Path(d, f"d-{n}.dump")
                p.write_bytes(b"x" * 5000)
                os.utime(p, (NOW.timestamp() - (n + 20) * 86400,) * 2)
            Path(d, "notes.txt").write_text("not a dump")
            old = (NOW.timestamp() - 90 * 86400,) * 2
            os.symlink("/etc/passwd", Path(d, "d-9.dump"))
            os.utime(Path(d, "d-9.dump"), old, follow_symlinks=False)
            Path(d, "d-10.dump").write_text("also known elsewhere")
            os.link(Path(d, "d-10.dump"), Path(d, "second-name"))
            os.utime(Path(d, "d-10.dump"), old)
            conf = settings(env, folders=[{"path": d, "kind": "dumps", "owner": "team-a", "pattern": "d-*.dump", "keep_days": 14, "keep_newest": 4, **more}])
            r = report(folders=[lc.scan_folder(conf["host"]["folders"][0])], conf=conf)
            self.assertNotIn(str(Path(d, "notes.txt")), chosen(r))
            self.assertNotIn(str(Path(d, "d-9.dump")), chosen(r), "a link is never chosen")
            return {Path(i).name for i in chosen(r)}, r


class BuildsAndDeployments(unittest.TestCase):
    """Safety point 3."""

    def setUp(self):
        self.images = [image(n, days=400) for n in range(1, 11)]

    def test_the_way_back_is_kept_by_digest_revision_or_tag(self):
        self.images[4]["digests"] = ["reg/team-a/app@sha256:" + "b" * 64]
        self.images[5]["tags"] = ["reg/team-a/app:" + SHA]
        with tempfile.TemporaryDirectory() as d:
            Path(d, "release.env").write_text(f"IMAGE=reg/team-a/app@sha256:{'b' * 64}\nAPP_REVISION={SHA}\nIMAGE_TAG=v7\n")
            names, unreadable = lc.read_release_files([Path(d, "release.env")])
        r = report(self.images, releases=names, unreadable=unreadable)
        for n in (4, 5, 6):
            self.assertEqual(reason(r, self.images[n]["id"]), "release")

    def test_an_unreadable_release_file_protects_every_image(self):
        names, unreadable = lc.read_release_files(["/no/such/release.env"])
        r = report(self.images, releases=names, unreadable=unreadable)
        self.assertEqual(chosen(r), set())
        self.assertTrue(r["alerts"])

    def test_the_newest_of_each_repository_are_kept(self):
        r = report(self.images)
        self.assertEqual([reason(r, i["id"]) for i in self.images[:2]], ["recent"] * 2)
        self.assertEqual(chosen(r), {i["id"] for i in self.images[2:]})

    def test_a_young_image_is_kept(self):
        young = image(1, days=1)
        self.assertEqual(reason(report([young]), young["id"]), "young")

    def test_an_image_of_unknown_age_is_kept(self):
        self.images[9]["since"] = None
        self.assertEqual(reason(report(self.images), self.images[9]["id"]), "unknown")

    def test_a_held_lock_is_seen_without_taking_it(self):
        with tempfile.TemporaryDirectory() as d:
            lock = Path(d, "deploy.lock")
            lock.touch()
            self.assertEqual([x for x in lc.busy([lock]) if "lock" in x], [])
            with open(lock) as held:
                fcntl.flock(held, fcntl.LOCK_EX)
                self.assertTrue([x for x in lc.busy([lock]) if "is held" in x])

    def test_a_running_build_is_seen(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "locks").write_text("")
            Path(d, "77").mkdir()
            for words, building in (("/usr/bin/docker compose up --build", 1), ("docker compose -p x up -d", 1), ("docker build .", 1),
                                    ("docker logs up", 0), ("docker compose logs -f", 0), ("python3 build", 0)):
                Path(d, "77", "cmdline").write_bytes(words.replace(" ", "\0").encode())
                self.assertEqual(len(lc.busy([], d)), building, words)

    def test_a_list_made_during_a_build_may_not_run(self):
        self.assertFalse(report(self.images, busy=["process 77 runs docker build"])["plan"]["may_run"])


class SharedCache(unittest.TestCase):
    """Safety point 4."""

    def cache(self, gb, in_use=0):
        return [{"id": str(n), "bytes": lc.GB, "in_use": n < in_use, "shared": False} for n in range(gb)]

    def test_a_cache_inside_its_limit_is_left_alone(self):
        self.assertEqual(chosen(report(cache=self.cache(10))), set())

    def test_only_what_is_over_the_limit_goes_and_never_what_is_in_use(self):
        self.assertEqual(report(cache=self.cache(14))["plan"]["bytes_at_least"], 4 * lc.GB)
        self.assertEqual(report(cache=self.cache(14, in_use=12))["plan"]["bytes_at_least"], 2 * lc.GB)

    def test_shared_layers_are_not_promised_as_savings(self):
        images = [image(n, days=400) for n in range(1, 12)]
        r = report(images)
        self.assertEqual(r["plan"]["bytes_at_least"], len(chosen(r)) * 10 ** 8, "own bytes, not the size shown")


class UserFiles(unittest.TestCase):
    """Safety point 5."""

    def test_user_files_are_measured_and_never_listed_or_chosen(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "private-name.jpg")
            p.write_bytes(b"x" * 9000)
            os.utime(p, (0, 0))
            facts = lc.scan_folder({"path": d, "kind": "user-files", "owner": "team-b"})
            r = report(folders=[facts])
        self.assertEqual(chosen(r), set())
        self.assertEqual(reason(r, d), "user-data")
        self.assertNotIn("private-name", json.dumps([facts, r]))

    def test_a_folder_that_is_a_link_is_not_followed(self):
        with tempfile.TemporaryDirectory() as d:
            os.symlink("/etc", Path(d, "link"))
            self.assertIsNotNone(lc.scan_folder({"path": str(Path(d, "link")), "kind": "measure"})["error"])


class Ownership(unittest.TestCase):
    """Safety point 6."""

    def test_no_owner_or_two_owners_means_kept(self):
        mine = [image(n, days=400) for n in range(1, 12)]
        stranger = [image(n, repo="elsewhere/thing", days=400) for n in range(20, 26)]
        both = image(30, days=400, tags=["reg/team-a/app:x", "reg/team-b/app:x"])
        r = report(mine + stranger + [both])
        self.assertTrue(chosen(r))
        for i in stranger + [both]:
            self.assertEqual(reason(r, i["id"]), "unknown")

    def test_a_team_can_mark_an_image_to_be_kept(self):
        images = [image(n, days=400) for n in range(1, 8)]
        images[5]["labels"], images[4]["labels"] = {"storage.keep": "until the audit"}, {"cetech.storage.keep": ""}
        self.assertEqual(reason(report(images), images[5]["id"]), "pinned")
        self.assertEqual(reason(report(images), images[4]["id"]), "pinned")
        self.assertEqual(reason(report(images, conf=settings(keep_images=["reg/team-a/app:v7"])), images[6]["id"]), "pinned")

    def test_a_server_may_be_stricter_and_never_weaker(self):
        self.assertEqual(settings(limits={"min_age_hours": 100})["limits"]["min_age_hours"], 100)
        for weaker in ({"min_age_hours": 1}, {"images_kept_per_repository": 0}, {"plan_max_gb": 500}, {"new_rule": 1}):
            with self.assertRaises(lc.Refused):
                settings(limits=weaker)
        for folder in ({"path": "/x", "kind": "dumps", "pattern": "*", "keep_days": 1, "keep_newest": 9},
                       {"path": "/x", "kind": "dumps", "pattern": "../*", "keep_days": 9, "keep_newest": 9}, {"path": "/x", "kind": "delete-me"}):
            with self.assertRaises(lc.Refused):
                settings(folders=[folder])

    def test_an_unknown_environment_is_refused(self):
        with self.assertRaises(lc.Refused):
            settings("prod")

    def test_a_dump_of_another_user_is_kept(self):
        item = {"name": "d-1.dump", "bytes": 1, "mtime": 0, "uid": 1234, "inode": 1, "device": 1, "plain": True, "links": 1}
        folder = {"path": "/b", "kind": "dumps", "owner": "a", "pattern": "d-*", "keep_days": 7, "keep_newest": 0, "copy_elsewhere_proven": True,
                  "error": None, "uid": 0, "bytes": 1, "items": [item]}
        self.assertEqual(lc.classify_folder(folder, settings(), NOW)[0]["class"], "unknown")


class Limits(unittest.TestCase):
    def test_a_list_that_is_too_large_waits_for_a_person(self):
        images = [image(n, days=400) for n in range(1, 11)]
        self.assertFalse(report(images)["plan"]["may_run"], "8 of 10 images")
        used = [image(n, repo=f"reg/team-b/s{n}", days=400) for n in range(50, 90)]
        self.assertTrue(report(images + used, [container(u, f"c{u['id'][-3:]}") for u in used])["plan"]["may_run"])

    def test_sizes_and_times_from_docker(self):
        self.assertEqual([lc.size(s) for s in ("0B", "12.9MB", "1.5GB (20%)", "3kB", "N/A")], [0, 12900000, 1500000000, 3000, 0])
        self.assertIsNone(lc.when("0001-01-01T00:00:00Z"))
        self.assertEqual(lc.when("2026-11-05 18:01:05 +0000 UTC").hour, 18)
        self.assertLess(lc.when("2026-11-05T18:01:05.1Z"), lc.when("2026-11-05T18:01:05.123456789Z"), "two images of one second keep their order")

    def test_compare_gives_growth_for_each_day(self):
        a, b = report(), report()
        b["made"] = (NOW + dt.timedelta(days=2)).isoformat()
        b["disks"][0]["used"] += 4 * lc.GB
        self.assertIn("Growth: +2.00 GB a day.", lc.compare(a, b))
        self.assertIn("A dry run", lc.as_text(a))


def docker_ready():
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


@unittest.skipUnless(docker_ready(), "no Docker here")
class OnRealDocker(unittest.TestCase):
    def test_a_report_leaves_docker_exactly_as_it_was(self):
        def state():
            return [subprocess.run(["docker", *c], capture_output=True, text=True, check=True).stdout
                    for c in (["ps", "-aq", "--no-trunc"], ["image", "ls", "-aq", "--no-trunc"], ["volume", "ls", "-q"])]
        before, since = state(), f"{time.time():.6f}"  # not whole seconds: another test may have ended in this one
        with tempfile.TemporaryDirectory() as d:
            Path(d, "host.json").write_text('{"environment": "staging"}')
            self.assertEqual(lc.main(["report", "--host", f"{d}/host.json", "--out", d]), 0)
            made = sorted(p.suffix for p in Path(d).iterdir() if p.name.startswith("storage-"))
            self.assertEqual(made, [".json", ".md"])
        self.assertEqual(before, state())
        events = subprocess.run(["docker", "events", "--since", since, "--until", str(int(time.time()) + 1), "--format", "{{.Type}} {{.Action}}"],
                                capture_output=True, text=True).stdout
        self.assertEqual(events.strip(), "")


if __name__ == "__main__":
    unittest.main()
