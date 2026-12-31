"""Tests of the decisions in read_addresses.py. Run: python -m unittest erpnext/staff/test_read_addresses.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import read_addresses as ra  # noqa: E402

RIGHTS = ["if_owner", "select", "read", "write", "create", "delete", "submit", "report", "export", "print", "email", "share"]


def rule(role, custom=0, permlevel=0, if_owner=0, **rights):
	return {"name": f"rule-{role}", "role": role, "permlevel": permlevel, "if_owner": if_owner, "custom": custom, **rights}


# Address as Frappe 16.60 ships it: who may read any, and everybody their own.
ADDRESS = [
	rule("Sales User", read=1, write=1, create=1),
	rule("Purchase User", read=1, write=1, create=1),
	rule("Maintenance User", read=1, write=1, create=1),
	rule("Accounts User", read=1, write=1, create=1),
	rule("System Manager", read=1, write=1, create=1, delete=1),
	rule("All", if_owner=1, read=1, write=1, create=1, delete=1),
]
ROLE = {"name": "Stock User", "disabled": 0}


class TheRolesOfARun(unittest.TestCase):
	def test_the_defaults_are_the_two_roles_of_a_storekeeper(self):
		self.assertEqual(ra.chosen([], []), (["Stock User", "Stock Manager"], []))

	def test_also_adds_roles_once_and_only_narrows(self):
		roles, refused = ra.chosen(["Delivery User", "Stock User"], [])
		self.assertEqual(roles, ["Stock User", "Stock Manager", "Delivery User"])
		self.assertEqual(refused, [])
		self.assertEqual(ra.chosen(["Delivery User"], ["Stock User"]), (["Stock User"], []))

	def test_a_role_everybody_holds_is_refused(self):
		for everybody in ra.EVERYBODY:
			roles, refused = ra.chosen([everybody], [])
			self.assertNotIn(everybody, roles)
			self.assertEqual(refused, [everybody])

	def test_a_role_only_names_that_is_not_of_the_run_is_refused(self):
		roles, refused = ra.chosen([], ["Stock User", "Stok Manager"])
		self.assertEqual(roles, ["Stock User"])
		self.assertEqual(refused, ["Stok Manager"])

	def test_names_are_read_once_each_in_the_order_typed(self):
		self.assertEqual(ra.names(" A, B,,A "), ["A", "B"])
		self.assertEqual(ra.names(""), [])


class WhoReadsAnAddress(unittest.TestCase):
	def test_a_rule_for_ones_own_records_does_not_make_a_reader(self):
		# "All" reads the Address it made: a storekeeper did not make the customer's
		self.assertNotIn("All", ra.readers(ADDRESS))
		self.assertEqual(ra.readers(ADDRESS), {"Sales User", "Purchase User", "Maintenance User", "Accounts User", "System Manager"})

	def test_a_rule_of_a_higher_level_does_not_make_a_reader(self):
		self.assertEqual(ra.readers([rule("Stock User", permlevel=1, read=1)]), set())

	def test_makers_are_the_roles_that_may_create(self):
		note = [rule("Stock User", read=1, create=1, submit=1), rule("Accounts User", read=1), rule("Sales User", read=1, create=1)]
		self.assertEqual(ra.makers(note), {"Stock User", "Sales User"})


class Giving(unittest.TestCase):
	def test_a_stock_role_that_may_not_read_is_given_reading(self):
		self.assertEqual(ra.decide("Stock User", ROLE, ADDRESS)[0], "give")

	def test_a_role_that_reads_already_is_right_whoever_made_the_rule(self):
		self.assertEqual(ra.decide("Sales User", {"name": "Sales User"}, ADDRESS)[0], "right")
		with_ours = [*ADDRESS, rule("Stock User", custom=1, read=1)]
		self.assertEqual(ra.decide("Stock User", ROLE, with_ours)[0], "right")

	def test_a_role_the_site_lacks_or_has_switched_off_is_left(self):
		self.assertEqual(ra.decide("Stock User", None, ADDRESS)[0], "left")
		self.assertEqual(ra.decide("Stock User", {"name": "Stock User", "disabled": 1}, ADDRESS)[0], "left")

	def test_a_rule_a_person_left_without_reading_is_theirs(self):
		unticked = [*ADDRESS, rule("Stock User", custom=1, select=1)]
		kind, words = ra.decide("Stock User", ROLE, unticked)
		self.assertEqual(kind, "differs")
		self.assertIn("a person", words)


class WhatFrappeTicksByItself(unittest.TestCase):
	"""Frappe ticks Export on every new rule. The first version of this script left it ticked, on the
	practice system and wherever it was applied: found 26 Dec 2026 by reading the rule back."""

	BY_ITSELF = ("export",)

	def test_a_rule_as_frappe_makes_it_is_narrowed_to_reading(self):
		as_made = [*ADDRESS, rule("Stock User", custom=1, read=1, export=1)]
		kind, words = ra.decide("Stock User", ROLE, as_made, RIGHTS, self.BY_ITSELF)
		self.assertEqual(kind, "narrow")
		self.assertIn("export", words)

	def test_a_rule_that_gives_reading_only_is_right(self):
		ours = [*ADDRESS, rule("Stock User", custom=1, read=1)]
		self.assertEqual(ra.decide("Stock User", ROLE, ours, RIGHTS, self.BY_ITSELF)[0], "right")

	def test_a_rule_a_person_gave_more_to_is_never_narrowed(self):
		theirs = [*ADDRESS, rule("Stock User", custom=1, read=1, export=1, write=1)]
		self.assertEqual(ra.decide("Stock User", ROLE, theirs, RIGHTS, self.BY_ITSELF)[0], "right")
		printing = [*ADDRESS, rule("Stock User", custom=1, read=1, print=1)]
		self.assertEqual(ra.decide("Stock User", ROLE, printing, RIGHTS, self.BY_ITSELF)[0], "right")

	def test_a_rule_of_erpnext_itself_is_never_narrowed(self):
		# Not the site's own rule: ERPNext's, whatever it ticks.
		standard = [*ADDRESS, rule("Stock User", custom=0, read=1, export=1)]
		self.assertEqual(ra.decide("Stock User", ROLE, standard, RIGHTS, self.BY_ITSELF)[0], "right")

	def test_what_counts_as_ticked_by_itself_is_all_or_nothing(self):
		as_made = rule("Stock User", custom=1, read=1, export=1)
		self.assertEqual(ra.by_itself_only(as_made, RIGHTS, self.BY_ITSELF), {"export"})
		self.assertEqual(ra.by_itself_only(rule("Stock User", read=1), RIGHTS, self.BY_ITSELF), set())
		more = rule("Stock User", custom=1, read=1, export=1, share=1)
		self.assertEqual(ra.by_itself_only(more, RIGHTS, self.BY_ITSELF), set())
		# Where this Frappe ticks nothing by itself, nothing counts.
		self.assertEqual(ra.by_itself_only(as_made, RIGHTS, ()), set())

	def test_the_way_back_removes_the_rule_as_the_first_version_left_it(self):
		as_made = rule("Stock User", custom=1, read=1, export=1)
		kind, words = ra.take_back("Stock User", as_made, RIGHTS, self.BY_ITSELF)
		self.assertEqual(kind, "remove")
		self.assertIn("export", words)
		# Without knowing what Frappe ticks by itself it is left, as before.
		self.assertEqual(ra.take_back("Stock User", as_made, RIGHTS)[0], "differs")
		# Export without reading is nobody's default: a person made it so.
		odd = rule("Stock User", custom=1, export=1)
		self.assertEqual(ra.take_back("Stock User", odd, RIGHTS, self.BY_ITSELF)[0], "differs")


class TheWayBack(unittest.TestCase):
	def test_the_rule_that_gives_reading_only_is_removed(self):
		ours = rule("Stock User", custom=1, read=1)
		self.assertEqual(ra.take_back("Stock User", ours, RIGHTS)[0], "remove")

	def test_a_rule_with_more_than_reading_is_left_and_says_what_more(self):
		changed = rule("Stock User", custom=1, read=1, write=1, export=1)
		kind, words = ra.take_back("Stock User", changed, RIGHTS)
		self.assertEqual(kind, "differs")
		self.assertIn("export, write", words)

	def test_a_rule_of_erpnext_itself_is_never_removed(self):
		self.assertEqual(ra.take_back("Sales User", ADDRESS[0], RIGHTS)[0], "right")

	def test_no_rule_is_right_as_it_is(self):
		self.assertEqual(ra.take_back("Stock User", None, RIGHTS)[0], "right")
		self.assertIsNone(ra.own_rule(ADDRESS, "Stock User"))

	def test_the_rule_for_ones_own_records_is_not_the_rule_of_a_role(self):
		# "All" has only an If Owner rule: nothing of this script's to remove
		self.assertIsNone(ra.own_rule(ADDRESS, "All"))


class ThePeople(unittest.TestCase):
	MAKE = {"Stock User", "Stock Manager", "Sales User", "Delivery User"}

	def test_people_are_counted_by_what_their_roles_together_allow(self):
		people = [
			{"Stock User"},  # the storekeeper who was refused
			{"Stock User", "Sales User"},  # reads through Sales User
			{"Purchase User"},  # makes neither document: not counted
			{"Stock Manager", "Quality Manager"},
		]
		before = ra.readers(ADDRESS)
		self.assertEqual(ra.count_people(people, self.MAKE, before), (3, 1))
		after = before | {"Stock User", "Stock Manager"}
		self.assertEqual(ra.count_people(people, self.MAKE, after), (3, 3))

	def test_nobody_gives_noughts(self):
		self.assertEqual(ra.count_people([], self.MAKE, set()), (0, 0))


if __name__ == "__main__":
	unittest.main()
