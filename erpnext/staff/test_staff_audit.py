import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import staff_audit as audit


class Decisions(unittest.TestCase):
	def test_rights_become_letters(self):
		self.assertEqual(audit.letters({"read": 1, "write": 1, "create": 0, "export": 1}), "rwe")
		self.assertEqual(audit.letters({"read": 1, "if_owner": 1}), "r*")

	def test_a_field_cannot_move_the_others(self):
		self.assertEqual(audit.line("a|b", None, "two\nlines", 0), "a/b||two lines|0")

	def test_empty_boxes_are_named_and_a_box_the_version_lacks_is_not(self):
		self.assertEqual(audit.empty({"company": "A", "branch": None}, ("company", "branch", "grade")), ["branch"])

	def test_each_set_of_roles_is_named_once_the_largest_first(self):
		sets, of = audit.in_sets({"a": {"X"}, "b": {"X", "Y"}, "c": {"X"}, "d": set()})
		self.assertEqual(sets, {"S1": ("X", "Y"), "S2": ("X",), "S3": ()})
		self.assertEqual(of, {"b": "S1", "a": "S2", "c": "S2", "d": "S3"})

	def test_the_same_person_twice(self):
		rows = [{"name": "1", "n": "Ama  Mensah"}, {"name": "2", "n": "ama mensah"}, {"name": "3", "n": None}, {"name": "4", "n": ""}]
		self.assertEqual(audit.doubles(rows, "n"), {"ama mensah": ["1", "2"]})


class ReadsOnly(unittest.TestCase):
	def test_the_session_is_read_only_and_nothing_private_is_asked_for(self):
		with open(audit.__file__, encoding="utf-8") as f:
			text = f.read()
		self.assertIn("set session transaction read only", text)
		self.assertIsNone(re.search(r"\.(insert|save|submit|set_value|db_set|delete_doc|add_roles)\(", text))
		for box in ("bank_ac_no", "ctc", "date_of_birth", "current_address", "passport_number", "health_details"):
			self.assertNotIn(box, text)


if __name__ == "__main__":
	unittest.main()
