import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import role_profiles as lib

RULES = {
	"Purchase Order": [{"role": "Purchase User", "create": 1, "submit": 1}],
	"Payment Entry": [{"role": "Accounts User", "submit": 1}],
	"Employee": [{"role": "Employee", "read": 1}, {"role": "HR User", "write": 1, "permlevel": 1}, {"role": "All", "write": 1, "if_owner": 1}],
	"User": [{"role": "Desk User", "select": 1}],
}


def rules_of(kind):
	return RULES.get(kind, [])


class Library(unittest.TestCase):
	def test_every_clash_names_things_the_list_knows(self):
		for one, other, how, why in lib.CLASHES:
			self.assertIn(one, lib.ABLE)
			self.assertIn(other, lib.ABLE)
			self.assertIn(how, ("high", "medium"))
			self.assertTrue(why)

	def test_only_one_profile_administers_and_it_does_nothing_else(self):
		self.assertEqual([n for n, (_, _, roles) in lib.PROFILES.items() if "System Manager" in roles], ["System Administrator"])
		self.assertEqual(lib.PROFILES["System Administrator"][2], ("System Manager",))

	def test_no_two_profiles_hold_the_same_roles(self):
		sets = [frozenset(roles) for _, _, roles in lib.PROFILES.values()]
		self.assertEqual(len(sets), len(set(sets)))

	def test_managers_do_not_read_pay_or_people(self):
		self.assertFalse({"Employee", "Salary Slip", "User"} & set(lib.VIEW))


class Decisions(unittest.TestCase):
	def test_only_rules_for_every_record_and_the_whole_record_count(self):
		self.assertEqual(lib.rights_of(("HR User", "Employee"), RULES["Employee"]), {"read"})

	def test_what_everybody_holds_counts_too(self):
		self.assertEqual(lib.rights_of((), RULES["User"]), {"select"})

	def test_ordering_and_paying_clash_and_come_from_the_pair(self):
		self.assertIn(("order goods", "book payments"), [c[:2] for c in lib.clashes(lib.able(("Purchase User", "Accounts User"), rules_of))])
		found = {(a, b): [c[:2] for c in those] for a, b, those in lib.pairs_that_clash(rules_of)}
		self.assertEqual(found[("Accountant", "Buyer")], [("order goods", "book payments")])
		self.assertNotIn(("Sales Executive", "Storekeeper"), found)

	def test_compare(self):
		self.assertEqual(lib.compare(("A", "B"), ("B", "C")), (["A"], ["C"]))
		self.assertEqual(lib.compare(("A",), None), (["A"], []))

	def test_where_a_profile_is_empty_on_a_site_with_rules_of_its_own(self):
		standard = [{"role": "Purchase User", "read": 1, "submit": 1}, {"role": "Employee", "read": 1, "if_owner": 1}, {"role": "Other", "read": 1}]
		self.assertEqual(lib.gaps(standard, standard, {"Purchase User", "Employee"}), [])
		own = [{"role": "Our own role", "read": 1, "submit": 1}, {"role": "Purchase User", "permlevel": 1, "read": 1}]
		self.assertEqual(lib.gaps(standard, own, {"Purchase User", "Employee"}), [("Employee", 0, 1, "r", "", "r"), ("Purchase User", 0, 0, "rs", "", "rs")])
		self.assertEqual(lib.gaps(standard, [{"role": "Purchase User", "read": 1, "write": 1}], {"Purchase User"}), [("Purchase User", 0, 0, "rs", "rw", "s")])


if __name__ == "__main__":
	unittest.main()
