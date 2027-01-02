import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import missing_rules as rules


def rule(role, *rights, **more):
	return {"role": role, "permlevel": 0, "if_owner": 0, **dict.fromkeys(rights, 1), **more}


class Words(unittest.TestCase):
	def test_a_part_and_what_to_leave(self):
		got = rules.read_words(["s", "--part", "bills", "--leave", "Item:Sales User, Bin:Stock User", "--keep", "f", "--apply"])
		self.assertEqual((got["part"], got["leave"], got["apply"]), ("bills", {("Item", "Sales User"), ("Bin", "Stock User")}, True))

	def test_what_was_agreed(self):
		self.assertEqual(rules.read_words(["s", "--part", "profiles", "--agreed", "Asset:Accounts User"])["agreed"], {("Asset", "Accounts User")})

	def test_no_change_without_a_way_back(self):
		self.assertIn("--keep", rules.read_words(["s", "--part", "bills", "--apply"]))
		self.assertEqual(rules.read_words(["s", "--undo", "f", "--apply"])["undo"], "f")

	def test_words_that_are_refused(self):
		for words in ([], ["s"], ["s", "--part", "all"], ["s", "--part", "bills", "--undo", "f"], ["s", "--part", "bills", "--aply"], ["s", "--part", "bills", "--leave", "Item"]):
			self.assertIsInstance(rules.read_words(words), str, words)


class Person(unittest.TestCase):
	def test_what_waits_for_a_person(self):
		asset = rule("Accounts User", "read", "delete")
		wait = lambda part, new, agreed=(): rules.needs_a_person(part, "Asset", asset, new, agreed)  # noqa: E731
		self.assertTrue(wait("profiles", {"read", "delete"}))
		self.assertFalse(wait("profiles", {"read", "delete"}, {("Asset", "Accounts User")}))
		self.assertFalse(wait("profiles", {"read", "report"}))
		self.assertFalse(wait("profiles", set()))
		self.assertFalse(wait("bills", {"delete"}))


class Missing(unittest.TestCase):
	STANDARD = [rule("Accounts User", "read", "submit", "export", "import"), rule("Purchase User", "read"), rule("Accounts User", "read", permlevel=1)]

	def test_a_role_without_a_rule_gets_the_standard_without_export(self):
		add, left = rules.missing(self.STANDARD, [rule("Own Role", "read"), rule("Accounts User", "read", permlevel=1)], {"Accounts User"})
		self.assertEqual([(r["role"], r["read"], r["submit"], r["export"], r["import"]) for r in add], [("Accounts User", 1, 1, 0, 0)])
		self.assertEqual(left, [])

	def test_what_a_person_narrowed_is_listed_and_left(self):
		add, left = rules.missing(self.STANDARD, [rule("Accounts User", "read")], {"Accounts User"})
		self.assertEqual([r["permlevel"] for r in add], [1])
		self.assertEqual(left, [("Accounts User", 0, "s")])

	def test_only_export_missing_is_right(self):
		self.assertEqual(rules.missing([rule("A", "read", "export")], [rule("A", "read")], {"A"}), ([], []))


if __name__ == "__main__":
	unittest.main()
