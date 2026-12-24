"""The clean-up on real, throwaway Docker data: running apps, builds, races, interruption, record.

Every image, container and volume here is made by the test under the name `storagetest`, and only
those are removed again. The tests move the clock forward instead of making old images.
"""
import contextlib
import datetime as dt
import fcntl
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(Path(__file__).parent)]
import cleanup as cu  # noqa: E402
import lifecycle as lc  # noqa: E402
from test_report import docker_ready  # noqa: E402

LATER = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=90)
BASE = "busybox:1.37"


def docker(*args, ok=True, text=None):
    done = subprocess.run(["docker", *args], capture_output=True, text=True, input=text)
    if ok and done.returncode:
        raise AssertionError(f"docker {args}: {done.stderr}")
    return done.stdout.strip()


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.dir / "deploy.lock").touch()
        (self.dir / "backups").mkdir()
        self.host = {"environment": "staging", "disks": [str(self.dir)], "image_owners": {"storagetest/": "team-a"}, "locks": [str(self.dir / "deploy.lock")],
                     "folders": [{"path": str(self.dir / "backups"), "kind": "dumps", "owner": "team-a", "pattern": "d-*.dump", "keep_days": 7,
                                  "keep_newest": 3, "copy_elsewhere_proven": True}],
                     "clean_up": {"kinds": ["image", "dump", "build-cache"], "state_dir": str(self.dir / "state"), "owners": ["team-a"], "rebuildable_owners": ["team-a"]}}
        self.quiet = self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            self.addCleanup(signal.signal, s, signal.getsignal(s))

    def settings(self, **limits):
        path = self.dir / "host.json"
        path.write_text(json.dumps(self.host))
        s = cu.clean_settings(path, lc.HERE / "policy.json")
        s["limits"] = {**s["limits"], "plan_max_image_share": 1.0, **limits}  # the test machine holds little else
        return s

    def make_list(self, settings, now=LATER, name="list.json"):
        report = lc.make_report(settings, lc.scan(settings), now)
        path = self.dir / name
        path.write_text(json.dumps(report))
        path.chmod(0o600)
        return path, report

    def steps(self, *names):
        return [x for x in cu.Journal(self.dir / "state", "").lines() if x["step"] in names]


class Refusals(Case):
    def test_production_and_a_server_without_the_switch(self):
        self.host["environment"] = "production"
        with self.assertRaisesRegex(lc.Refused, "production"):
            self.settings()
        self.host["environment"] = "staging"
        for own in (None, {}, {"kinds": ["volume"], "state_dir": "/x"}, {"kinds": ["image"], "state_dir": "/x"},
                    {"kinds": ["image"], "state_dir": "/x", "owners": ["unknown"]}, {"kinds": ["image"], "state_dir": "/x", "owners": ["a"], "quarantine_hours": 1}):
            self.host["clean_up"] = own
            with self.assertRaises(lc.Refused):
                self.settings()

    def test_no_code_for_volumes_and_no_force(self):
        text = (ROOT / "cleanup.py").read_text()
        for words in ('"volume"', '"system", "prune"', '"container", "rm"', '"-f"', "rmtree", '"image", "prune"'):
            self.assertNotIn(words, text)


@unittest.skipUnless(docker_ready(), "no Docker here")
class OnDocker(Case):
    def setUp(self):
        super().setUp()
        self.addCleanup(self.tidy)
        self.tidy()
        if not docker("image", "ls", "-q", BASE):
            docker("pull", "-q", BASE)

    def tidy(self):
        for c in docker("ps", "-aq", "--filter", "label=storagetest").split():
            docker("rm", "-f", c)
        for i in docker("image", "ls", "--format", "{{.Repository}}:{{.Tag}}", "storagetest/*").split():
            docker("image", "rm", "-f", i)
        for v in docker("volume", "ls", "-q", "--filter", "label=storagetest").split():
            docker("volume", "rm", v)

    def build(self, count, repo="app", first=1):
        for n in range(first, first + count):
            docker("build", "-q", "-t", f"storagetest/{repo}:{n}", "-", text=f"FROM {BASE}\nRUN echo shared > /shared\nRUN echo {repo}{n} > /own\n")
        return [docker("image", "inspect", "-f", "{{.Id}}", f"storagetest/{repo}:{n}") for n in range(first, first + count)]

    def start(self, image, *more, cmd=("sleep", "600")):
        return docker("run", "-d", "--label", "storagetest", *more, image, *cmd)

    def left(self):
        return set(docker("image", "ls", "-q", "--no-trunc", "storagetest/*").split())

    def test_a_team_that_did_not_agree_loses_nothing(self):  # points 5 and 6
        self.build(4)
        dump = self.dir / "backups" / "d-1.dump"
        for n in range(1, 6):
            (self.dir / "backups" / f"d-{n}.dump").write_text("x")
            os.utime(self.dir / "backups" / f"d-{n}.dump", (LATER.timestamp() - (90 - n) * 86400,) * 2)
        self.host["clean_up"]["owners"] = ["team-b"]
        s, before = self.settings(), self.left()
        path, report = self.make_list(s)
        self.assertLessEqual({"image", "dump"}, {i["kind"] for i in report["plan"]["items"]}, "the report does name them")
        self.assertEqual(cu.run(s, path, delete=True, now=LATER)["bytes_expected"], 0)
        self.assertEqual(self.left(), before)
        self.assertTrue(dump.exists())

    def test_running_apps_their_data_and_the_newest_images_survive(self):  # points 1, 2 and 3
        ids = self.build(6)
        docker("volume", "create", "--label", "storagetest", "storagetest-db")
        docker("volume", "create", "--label", "storagetest", "storagetest-loose")
        web = self.start("storagetest/app:1", "-v", "storagetest-db:/data", cmd=("sh", "-c", "echo precious > /data/row; sleep 600"))
        stopped = self.start("storagetest/app:2", cmd=("true",))
        docker("wait", stopped)
        s = self.settings()
        path, _ = self.make_list(s)
        counts = cu.run(s, path, delete=True, now=LATER)
        self.assertEqual((counts["done"], counts["failed"], counts["stopped"]), (2, 0, None))
        self.assertEqual(self.left(), {ids[0], ids[1], ids[4], ids[5]})
        self.assertEqual(docker("inspect", "-f", "{{.State.Running}} {{.RestartCount}}", web), "true 0")
        self.assertEqual(docker("exec", web, "cat", "/data/row"), "precious")
        docker("restart", "-t", "0", web)
        self.assertEqual(docker("exec", web, "cat", "/shared"), "shared", "a layer shared with a removed image still works")
        docker("start", stopped)
        self.assertIn("storagetest-loose", docker("volume", "ls", "-q"))

    def test_without_the_delete_word_nothing_changes(self):
        self.build(4)
        before, s = self.left(), self.settings()
        cu.run(s, self.make_list(s)[0], now=LATER)
        self.assertEqual(self.left(), before)
        self.assertIn("would remove: image storagetest/app:", self.quiet.getvalue())

    def test_a_container_started_in_the_gap_keeps_its_image(self):  # point 7
        ids, s = self.build(5), self.settings()
        path, report = self.make_list(s)
        first = []

        def start_it(item):
            if not first and item["kind"] == "image":
                first.append(item["id"])
                self.start(item["names"][0])
        counts = cu.run(s, path, delete=True, now=LATER, between=start_it)
        self.assertEqual(counts["skipped"], 1)
        self.assertIn(first[0], self.left())
        self.assertEqual(len(self.left()), len(ids) - counts["done"])

    def test_a_name_moved_to_a_new_image_in_the_gap_is_left_alone(self):  # point 7
        self.build(5)
        s = self.settings()
        path, report = self.make_list(s)
        moved = []

        def rebuild(item):
            if not moved:
                docker("build", "-q", "-t", item["names"][0], "-", text=f"FROM {BASE}\nRUN echo newer > /own\n")
                moved.append(docker("image", "inspect", "-f", "{{.Id}}", item["names"][0]))
        cu.run(s, path, delete=True, now=LATER, between=rebuild)
        self.assertIn(moved[0], self.left())

    def test_a_name_added_by_someone_in_the_gap_saves_the_image(self):  # points 6 and 7
        self.build(5)
        s = self.settings()
        path, _ = self.make_list(s)
        named = []

        def add_name(item):
            if not named:
                named.append(item["id"])
                docker("tag", item["names"][0], "storagetest/someone-elses:1")
        counts = cu.run(s, path, delete=True, now=LATER, between=add_name)
        self.assertEqual(counts["skipped"], 1)
        self.assertIn(named[0], self.left())

    def test_new_containers_in_a_race_always_start_whole(self):  # points 1 and 7
        self.build(16)
        s = self.settings()
        path, _ = self.make_list(s)
        started, stop = [], threading.Event()

        def keep_starting():
            n = 1
            while not stop.is_set() and n < 15:
                c = subprocess.run(["docker", "run", "-d", "--pull", "never", "--label", "storagetest", f"storagetest/app:{n}", "sleep", "600"], capture_output=True, text=True)
                if c.returncode == 0:
                    started.append((n, c.stdout.strip()))
                n += 3
        t = threading.Thread(target=keep_starting)
        t.start()
        counts = cu.run(s, path, delete=True, now=LATER)
        stop.set()
        t.join()
        self.assertIsNone(counts["stopped"])
        self.assertTrue(counts["done"])
        for n, c in started:
            self.assertEqual(docker("exec", c, "cat", "/own"), f"app{n}")

    def test_a_deployment_or_a_second_clean_up_stops_it(self):  # points 3 and 7
        self.build(4)
        before, s = self.left(), self.settings()
        path, _ = self.make_list(s)
        (self.dir / "state").mkdir()
        for name in ("deploy.lock", "state/clean-up.lock"):
            with open(self.dir / name, "a") as other:
                fcntl.flock(other, fcntl.LOCK_EX)
                with self.assertRaisesRegex(lc.Refused, "is held"):
                    cu.run(s, path, delete=True, now=LATER)
        os.unlink(self.dir / "deploy.lock")
        with self.assertRaisesRegex(lc.Refused, "cannot be opened"):
            cu.run(s, path, delete=True, now=LATER)
        self.assertEqual(self.left(), before)

    def test_a_deployment_skips_its_turn_while_a_clean_up_runs(self):  # point 7
        self.build(4)
        s, turns = self.settings(), []
        path, _ = self.make_list(s)
        cu.run(s, path, delete=True, now=LATER, between=lambda _i: turns.append(
            subprocess.run(["flock", "-n", str(self.dir / "deploy.lock"), "true"]).returncode))
        self.assertTrue(turns and all(turns))
        self.assertEqual(subprocess.run(["flock", "-n", str(self.dir / "deploy.lock"), "true"]).returncode, 0, "free again afterwards")

    def test_a_running_build_is_not_disturbed(self):  # point 3
        self.build(4)
        s = self.settings()
        path, _ = self.make_list(s)
        before = self.left()
        building = subprocess.Popen(["docker", "build", "-q", "-t", "storagetest/slow:1", "-"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        building.stdin.write(f"FROM {BASE}\nRUN : {time.time()}; sleep 4 && echo whole > /own\n".encode())
        building.stdin.close()
        time.sleep(1)
        with self.assertRaisesRegex(lc.Refused, "build"):
            cu.run(s, path, delete=True, now=LATER)
        self.assertEqual(self.left(), before)
        self.assertEqual(building.wait(), 0)
        self.assertEqual(docker("run", "--rm", "storagetest/slow:1", "cat", "/own"), "whole")

    def test_no_copy_elsewhere_means_kept_unless_the_team_can_rebuild(self):  # point 6
        self.host["clean_up"]["rebuildable_owners"] = []
        self.build(4)
        before, s = self.left(), self.settings()
        counts = cu.run(s, self.make_list(s)[0], delete=True, now=LATER)
        self.assertEqual((counts["done"], counts["skipped"]), (0, 2))
        self.assertEqual(self.left(), before)

    def test_images_without_a_known_owner_are_never_touched(self):  # point 6
        self.host["image_owners"] = {}
        self.build(4)
        s = self.settings()
        self.assertEqual(self.make_list(s)[1]["plan"]["items"], [])

    def test_the_cache_keeps_warm_builds_warm(self):  # point 4
        self.build(1)
        s = self.settings()
        item = {"kind": "build-cache", "id": "x", "bytes": 1}
        self.assertEqual(cu.trim_cache(item, s["limits"])[0], "done")
        out = subprocess.run(["docker", "build", "--progress", "plain", "-t", "storagetest/again:1", "-"], capture_output=True, text=True,
                             input=f"FROM {BASE}\nRUN echo shared > /shared\nRUN echo app1 > /own\n")
        self.assertEqual(out.stderr.count("CACHED"), 2, out.stderr)

    def test_a_stop_signal_ends_after_the_item_in_hand(self):  # point 8
        self.build(12)
        s = self.settings()
        path, report = self.make_list(s)
        code = f"""
import sys, json, datetime as dt, time
sys.path.insert(0, {str(ROOT)!r})
import cleanup as cu, lifecycle as lc
s = cu.clean_settings({str(self.dir / 'host.json')!r}, lc.HERE / 'policy.json')
s['limits']['plan_max_image_share'] = 1.0
def gap(_):
    print('item', flush=True); time.sleep(.3)
print(json.dumps(cu.run(s, {str(path)!r}, True, dt.datetime.fromisoformat({LATER.isoformat()!r}), gap)))
"""
        p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
        for _ in range(3):
            p.stdout.readline()
        p.send_signal(signal.SIGTERM)
        counts = json.loads(p.communicate()[0].strip().splitlines()[-1])
        self.assertEqual(p.returncode, 0)
        self.assertEqual(counts["stopped"], "SIGTERM")
        self.assertLess(counts["done"], len(report["plan"]["items"]))
        self.assertEqual(cu.Journal(self.dir / "state", "").unfinished(), [])
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        again = cu.run(s, path, delete=True, now=LATER)
        self.assertEqual(counts["done"] + again["done"], len(report["plan"]["items"]), "the next run finishes the list")

    def test_the_stop_file_and_the_record(self):  # point 8
        self.build(6)
        s = self.settings()
        path, report = self.make_list(s)
        seen = []

        def stop_after_two(_):
            seen.append(1)
            if len(seen) == 3:
                (self.dir / "state/STOP").touch()
        counts = cu.run(s, path, delete=True, now=LATER, between=stop_after_two)
        self.assertEqual((counts["done"], counts["stopped"]), (2, "the file STOP exists"))
        with self.assertRaisesRegex(lc.Refused, "STOP"):
            cu.run(s, path, delete=True, now=LATER)
        done = self.steps("done")
        self.assertEqual([x["id"] for x in self.steps("begin")], [x["id"] for x in done])
        self.assertTrue(all(x["owner"] == "team-a" and x["why"] for x in self.steps("begin")))
        self.assertEqual(len(self.steps("start")[0]["list"]), 64, "the exact list is named by its checksum")
        self.assertIn("free_after", self.steps("end")[0])

    def test_a_container_that_stops_during_the_run_ends_it(self):  # points 1 and 8
        self.build(6)
        c = self.start("storagetest/app:6")
        s = self.settings()
        path, _ = self.make_list(s)
        counts = cu.run(s, path, delete=True, now=LATER, between=lambda _i: docker("stop", "-t", "0", c))
        self.assertIn("no longer runs", counts["stopped"])
        self.assertEqual(counts["done"], 0)

    def test_the_list_must_be_ours_and_fresh(self):
        s = self.settings()
        path, _ = self.make_list(s)
        with self.assertRaisesRegex(lc.Refused, "too old"):
            cu.run(s, path, now=LATER + dt.timedelta(hours=25))
        path.chmod(0o666)
        with self.assertRaisesRegex(lc.Refused, "nobody else"):
            cu.run(s, path, now=LATER)

    def dumps(self, count=6):
        for n in range(1, count + 1):
            p = self.dir / "backups" / f"d-{n}.dump"
            p.write_text(f"dump {n}")
            os.utime(p, (time.time() - n * 86400,) * 2)

    def names(self):
        return sorted(p.name for p in (self.dir / "backups").iterdir() if p.is_file())

    def test_dumps_wait_in_quarantine_and_can_come_back(self):  # points 2 and 5
        self.dumps()
        s = self.settings()
        cu.run(s, self.make_list(s)[0], delete=True, now=LATER)
        self.assertEqual(self.names(), ["d-1.dump", "d-2.dump", "d-3.dump"])
        home = cu.restore(s, "d-5.dump")
        self.assertEqual(home.read_text(), "dump 5")
        soon, late = LATER + dt.timedelta(hours=71), LATER + dt.timedelta(hours=73)
        s["host"]["folders"][0]["keep_newest"] = 9  # so that only the quarantine is at work now
        cu.run(s, self.make_list(s, soon)[0], delete=True, now=soon)
        self.assertEqual(len(list(cu.set_aside(s["host"]["folders"][0]))), 2)
        cu.run(s, self.make_list(s, late)[0], delete=True, now=late)
        self.assertEqual(len(list(cu.set_aside(s["host"]["folders"][0]))), 0)
        self.assertEqual(len(self.names()), 4)

    def test_a_dump_swapped_in_the_gap_is_left_alone(self):  # point 7
        self.dumps()
        s = self.settings()
        path, _ = self.make_list(s)
        secret = self.dir / "users-own-file"
        secret.write_text("mine")

        def swap(item):
            if item["id"].endswith("d-5.dump"):
                os.unlink(item["id"])
                os.symlink(secret, item["id"])
            if item["id"].endswith("d-6.dump"):
                Path(item["id"]).write_text("written again")
        counts = cu.run(s, path, delete=True, now=LATER, between=swap)
        self.assertEqual((counts["done"], counts["skipped"]), (1, 2))
        self.assertEqual(secret.read_text(), "mine")
        self.assertIn("d-6.dump", self.names())

    def test_a_run_cut_off_by_a_power_loss_is_reported(self):  # point 8
        (self.dir / "state").mkdir()
        j = cu.Journal(self.dir / "state", "earlier")
        j.write("begin", id="x")
        with open(j.path, "a") as f:
            f.write('{"half": ')
            f.write("\n")
        self.assertEqual(len(j.unfinished()), 1)
        s = self.settings()
        cu.run(s, self.make_list(s)[0], delete=True, now=LATER)
        self.assertEqual(self.steps("found-unfinished")[0]["id"], "x")
        self.assertEqual(j.unfinished(), [])


if __name__ == "__main__":
    unittest.main()
