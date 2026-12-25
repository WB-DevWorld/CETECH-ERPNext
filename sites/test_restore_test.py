"""The parts of the restore test that need no site: which set, is it whole, does it belong. No bench needed."""

import gzip
import io
import json
import os
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import restore_test as rt

NEW, OLD = "20270102_020000", "20270101_020000"


class SetTest(unittest.TestCase):
	def setUp(self):
		held = tempfile.TemporaryDirectory()
		self.addCleanup(held.cleanup)
		self.folder = Path(held.name)

	def database(self, stamp=NEW, last="-- Dump completed on 2027-01-02"):
		path = self.folder / f"{stamp}-site-database.sql.gz"
		path.write_bytes(gzip.compress(f"create table a;\n{last}\n".encode()))
		return path

	def archive(self, ending, names, stamp=NEW, kind=tarfile.REGTYPE):
		path = self.folder / f"{stamp}-site{ending}"
		with tarfile.open(path, "w") as tar:
			for name in names:
				member = tarfile.TarInfo(name)
				member.type, member.size = kind, 3 if kind == tarfile.REGTYPE else 0
				tar.addfile(member, io.BytesIO(b"abc"))
		return path

	def whole_set(self):
		self.database()
		self.archive("-files.tar", ["./site/public/files/a.jpg"])
		self.archive("-private-files.tar", ["./site/private/files/b.pdf"])
		(self.folder / f"{NEW}-site-site_config_backup.json").write_text("{}")
		_stamp, files = rt.find_set(self.folder)
		record = {
			"stamp": NEW,
			"counts": {},
			"sha256": {path.name: rt.sha256(path) for part, path in files.items() if part != "record"},
		}
		(self.folder / f"{NEW}-site-record.json").write_text(json.dumps(record))
		return rt.find_set(self.folder)[1]

	def test_the_newest_set_is_taken_and_each_file_known(self):
		self.database(OLD)
		self.whole_set()
		stamp, files = rt.find_set(self.folder)
		self.assertEqual(stamp, NEW)
		self.assertEqual(set(files), set(rt.PARTS))
		self.assertIn("private", files["private files"].name)
		self.assertNotIn("private", files["public files"].name)
		self.assertEqual(rt.find_set(self.folder, OLD)[0], OLD)

	def test_an_empty_folder_and_an_encrypted_set_are_refused(self):
		with self.assertRaises(rt.Refused):
			rt.find_set(self.folder)
		(self.folder / f"{NEW}-site-database-enc.sql.gz").write_bytes(b"x")
		with self.assertRaisesRegex(rt.Refused, "encrypted"):
			rt.find_set(self.folder)

	def test_a_whole_set_passes_and_names_its_files(self):
		unproved = []
		record, archives = rt.check_set(self.whole_set(), unproved)
		self.assertEqual(unproved, [])
		self.assertEqual(record["stamp"], NEW)
		self.assertEqual(set(archives), {"public/files/a.jpg", "private/files/b.pdf"})

	def test_a_changed_file_a_missing_file_and_a_stranger_are_refused(self):
		files = self.whole_set()
		with open(files["site config"], "a") as f:
			f.write(" ")
		with self.assertRaisesRegex(rt.Refused, "checksum differs"):
			rt.check_set(files, [])
		files = self.whole_set()
		files["private files"].unlink()
		with self.assertRaisesRegex(rt.Refused, "missing from the set"):
			rt.check_set(rt.find_set(self.folder)[1], [])
		self.whole_set()
		record = self.folder / f"{NEW}-site-record.json"
		content = json.loads(record.read_text())
		content["sha256"].popitem()
		record.write_text(json.dumps(content))
		with self.assertRaisesRegex(rt.Refused, "not in the record"):
			rt.check_set(rt.find_set(self.folder)[1], [])

	def test_what_cannot_be_compared_is_said_and_not_passed_over(self):
		self.database()
		unproved = []
		rt.check_set(rt.find_set(self.folder)[1], unproved)
		self.assertEqual(len(unproved), 4)  # no record, no public files, no private files, no site config

	def test_a_database_file_that_was_cut_short_is_refused(self):
		with self.assertRaisesRegex(rt.Refused, "ends too early"):
			rt.reads_to_the_end(self.database(last="insert into a"))
		path = self.database()
		path.write_bytes(path.read_bytes()[:-12])
		with self.assertRaisesRegex(rt.Refused, "does not unpack"):
			rt.reads_to_the_end(path)

	def test_an_archive_may_only_write_into_its_own_files_folder(self):
		for name in ("./site/public/files/../../x", "./site/site_config.json", "./site/private/files/x"):
			with self.assertRaisesRegex(rt.Refused, "does not belong", msg=name):
				rt.members(self.archive("-files.tar", [name]))
		with self.assertRaisesRegex(rt.Refused, "does not belong"):
			rt.members(self.archive("-files.tar", ["./site/public/files/a"], kind=tarfile.SYMTYPE))


class StandInBucket:
	def __init__(self, files, short=False):
		self.files, self.short = files, short

	def get_paginator(self, _name):
		return self

	def paginate(self, **_where):
		return [{"Contents": [{"Key": key, "Size": len(data)} for key, data in self.files.items()]}]

	def download_file(self, _bucket, key, goal):
		Path(goal).write_bytes(self.files[key][:-1] if self.short else self.files[key])


COPIES = {
	f"nightly/{OLD}/{OLD}-site-database.sql.gz": b"old",
	f"nightly/{NEW}/{NEW}-site-database.sql.gz": b"new",
	f"nightly/{NEW}/{NEW}-site-files.tar": b"files",
	f"nightly/{NEW}/readme.txt": b"no",
}


class FetchTest(unittest.TestCase):
	def fetch(self, bucket, **more):
		with (
			tempfile.TemporaryDirectory() as folder,
			patch.object(rt, "bucket_client", return_value=bucket),
			patch.dict(os.environ, RESTORE_S3_BUCKET="b"),
		):
			fetched = rt.fetch(folder, **more)
			return fetched, sorted(os.listdir(folder))

	def test_only_the_files_of_the_newest_set_come_down(self):
		names = [f"{NEW}-site-database.sql.gz", f"{NEW}-site-files.tar"]
		self.assertEqual(self.fetch(StandInBucket(COPIES)), (8, names))

	def test_a_short_download_and_an_empty_bucket_are_refused(self):
		with self.assertRaisesRegex(rt.Refused, "another size"):
			self.fetch(StandInBucket(COPIES, short=True))
		with self.assertRaisesRegex(rt.Refused, "no copy"):
			self.fetch(StandInBucket({}))

	def test_the_stores_own_words_are_not_repeated(self):
		class Shut(StandInBucket):
			def paginate(self, **_where):
				raise RuntimeError("https://private-name.example.com said no")

		with self.assertRaises(rt.Refused) as caught:
			self.fetch(Shut({}))
		self.assertNotIn("private-name", str(caught.exception))


class SiteTest(unittest.TestCase):
	def test_a_site_that_exists_is_refused_before_anything_runs(self):
		with tempfile.TemporaryDirectory() as site, patch.object(rt, "bench") as bench:
			with self.assertRaisesRegex(rt.Refused, "exists"):
				rt.new_site(site)
			bench.assert_not_called()


if __name__ == "__main__":
	unittest.main()
