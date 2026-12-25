"""How the load test judges, and what it refuses. No site needed."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class JudgeTest(unittest.TestCase):
	def test_quick_answers_without_errors_pass(self):
		self.assertEqual(run.judged({"open a draft": [0.2] * 100, "save a text": [1.5] * 100}, {}), [])

	def test_one_slow_answer_in_a_hundred_is_allowed_and_ten_are_not(self):
		saves = [0.5] * 100
		self.assertEqual(run.judged({"open a draft": [0.2] * 99 + [9], "save a text": saves}, {}), [])
		short = run.judged({"open a draft": [0.2] * 90 + [9] * 10, "save a text": saves}, {})
		self.assertEqual(len(short), 1)
		self.assertIn("read", short[0])

	def test_a_single_error_and_an_empty_run_do_not_pass(self):
		self.assertEqual(
			run.judged({"open a draft": [0.2], "save a text": [0.2]}, {"search: HTTP 500": 1}), ["1 errors"]
		)
		self.assertEqual(len(run.judged({}, {})), 2)

	def test_it_says_what_the_site_refused(self):
		body = '{"exc_type": "ValidationError", "_server_messages": "[\\"{\\\\\\"message\\\\\\": \\\\\\"<b>Write</b> a name first.\\\\\\"}\\"]"}'
		self.assertEqual(run.said(body), "ValidationError Write a name first.")
		self.assertEqual(run.said("<html>").strip(), "")


class RefusalTest(unittest.TestCase):
	def start(self, *more, marked=True):
		with (
			patch.object(sys, "argv", ["run.py", "http://127.0.0.1:9", *more]),
			patch.dict("os.environ", LOAD_PASSWORD="x"),
			patch.object(run.Person, "sign_in"),
			patch.object(run.Person, "says_test_site", return_value=marked),
			patch.object(run.threading, "Thread") as thread,
			self.assertRaises(SystemExit) as caught,
		):
			run.main()
		return str(caught.exception), thread

	def test_it_needs_our_word_and_the_sites(self):
		said, thread = self.start()
		self.assertIn("--this-is-a-test-site", said)
		thread.assert_not_called()
		said, thread = self.start("--this-is-a-test-site", marked=False)
		self.assertIn("does not say", said)
		thread.assert_not_called()


if __name__ == "__main__":
	unittest.main()
