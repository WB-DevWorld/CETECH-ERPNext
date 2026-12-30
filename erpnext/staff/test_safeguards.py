import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import safeguards as safe


class Words(unittest.TestCase):
	def test_the_parts(self):
		got = safe.read_words(["s", "--only", "pay", "--keep", "f", "--apply"])
		self.assertEqual((got["site"], got["parts"], got["keep"], got["apply"]), ("s", ["pay"], "f", True))
		self.assertEqual(safe.read_words(["s"])["parts"], ["leave", "pay"])

	def test_no_change_without_a_way_back(self):
		self.assertIsInstance(safe.read_words(["s", "--only", "leave", "--apply"]), str)
		self.assertEqual(safe.read_words(["s", "--undo", "f", "--apply"])["undo"], "f")

	def test_unknown_words(self):
		for words in ([], ["s", "t"], ["s", "--only", "payroll"], ["s", "--only", ""]):
			self.assertIsInstance(safe.read_words(words), str, words)


class Since(unittest.TestCase):
	def test_what_a_person_changed(self):
		self.assertEqual(safe.changed_since({"a": 1, "b": [2]}, {"a": 1, "b": [2], "c": 3}), [])
		self.assertEqual(safe.changed_since({"a": 1, "b": [2]}, {"a": 0}), ["a", "b"])


if __name__ == "__main__":
	unittest.main()
