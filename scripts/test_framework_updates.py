"""The monthly look at newer versions: which one is the newest, and one issue only. Nothing is asked of GitHub."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import framework_updates as fu

A, B, C = "a" * 40, "b" * 40, "c" * 40



class NewestTest(unittest.TestCase):
	def test_numbers_are_compared_as_numbers_and_only_within_the_major(self):
		refs = {"refs/tags/v16.9.0": A, "refs/tags/v16.10.0": B, "refs/tags/v17.0.0": C, "refs/tags/v16.11.0-beta.1": C}
		self.assertEqual(fu.newest(refs, 16), ("16.10.0", B))

	def test_an_annotated_tag_gives_the_commit_and_not_the_tag(self):
		refs = {"refs/tags/v16.2.0": A, "refs/tags/v16.2.0^{}": B}
		self.assertEqual(fu.newest(refs, 16), ("16.2.0", B))
		self.assertEqual(fu.newest(dict(reversed(refs.items())), 16), ("16.2.0", B))

	def test_a_pin_that_is_the_newest_gives_no_row(self):
		ask = lambda *_: {"refs/tags/v16.2.0": A}
		self.assertIsNone(fu.look(("app", "16.2.0", A, "o/app"), ask))
		row = fu.look(("app", "16.1.9", B, "o/app"), ask)
		self.assertEqual(row[:4], ("app", "16.1.9", "16.2.0", A))

	def test_an_app_without_releases_is_compared_by_commit(self):
		self.assertIsNone(fu.look(("app", "0.0.1", A, "o/app"), lambda *_: {"HEAD": A}))
		self.assertEqual(fu.look(("app", "0.0.1", A, "o/app"), lambda *_: {"HEAD": B})[3], B)
		ask = lambda _repository, name: {name: C} if name == "refs/heads/version-16" else {}
		self.assertEqual(fu.look(("app", "0.0.1", A, "o/app", "version-16"), ask)[3], C)

	def test_an_app_that_cannot_be_found_is_a_fault_and_not_up_to_date(self):
		for version in ("16.0.0", "0.0.1"):
			with self.assertRaises(LookupError):
				fu.look(("app", version, A, "o/app"), lambda *_: {})

	def test_the_pin_file_and_the_manifest_can_be_read(self):
		pinned = fu.pins()
		self.assertEqual(pinned[0][0], "frappe")
		self.assertIn("offsite_backups", [pin[0] for pin in pinned])
		for pin in pinned:
			self.assertRegex(pin[2], r"^[0-9a-f]{40}$")


class IssueTest(unittest.TestCase):
	def write(self, open_issues, behind=True):
		calls = []

		def gh(*args):
			calls.append(args)
			return json.dumps(open_issues) if args[1] == "list" else "https://example.com/1"

		fu.write_issue("body", behind, gh)
		return [call[1] for call in calls], calls

	def issue(self, number, title=fu.TITLE, author="app/github-actions"):
		return {"number": number, "title": title, "author": {"login": author}}

	def test_it_opens_one_and_afterwards_keeps_to_it(self):
		self.assertEqual(self.write([])[0], ["list", "create"])
		done, calls = self.write([self.issue(9), self.issue(4)])
		self.assertEqual(done, ["list", "edit"])
		self.assertEqual(calls[1][2], "4")

	def test_somebody_elses_issue_is_left_alone(self):
		self.assertEqual(self.write([self.issue(4, author="a-stranger"), self.issue(5, title="Other")])[0], ["list", "create"])

	def test_nothing_newer_opens_nothing_and_corrects_the_open_one(self):
		self.assertEqual(self.write([], behind=False)[0], ["list"])
		self.assertEqual(self.write([self.issue(4)], behind=False)[0], ["list", "edit"])
		self.assertIn("can be closed", fu.written([], 12))


if __name__ == "__main__":
	unittest.main()
