"""Tests of the decisions in fulfilment_setup.py. Run: python -m unittest erpnext/companies/test_fulfilment_setup.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import fulfilment_setup as fs  # noqa: E402

SHOP = "Consolidated Businesses"
PLAIN = {"company": SHOP, "is_group": 0, "disabled": 0, "warehouse_type": None, "is_rejected_warehouse": 0}


class Warehouses(unittest.TestCase):
	def test_the_four_places(self):
		self.assertEqual(list(fs.WAREHOUSES), ["Dispatch", "In Transit", "Returns Quarantine", "Packaging"])
		self.assertEqual(fs.WAREHOUSES["In Transit"]["type"], "Transit")
		self.assertEqual(fs.WAREHOUSES["Returns Quarantine"]["rejected"], 1)

	def test_the_shelf_is_never_one_of_them(self):
		self.assertNotIn("Stores", fs.WAREHOUSES)

	def test_a_right_warehouse_is_used(self):
		self.assertIsNone(fs.warehouse_problem(PLAIN, fs.WAREHOUSES["Dispatch"], SHOP))
		self.assertIsNone(fs.warehouse_problem({**PLAIN, "warehouse_type": "Transit"}, fs.WAREHOUSES["In Transit"], SHOP))
		self.assertIsNone(fs.warehouse_problem({**PLAIN, "is_rejected_warehouse": 1}, fs.WAREHOUSES["Returns Quarantine"], SHOP))

	def test_a_wrong_one_is_listed(self):
		for have, name in (
			({**PLAIN, "company": "CETECH Ghana"}, "Dispatch"),
			({**PLAIN, "is_group": 1}, "Dispatch"),
			({**PLAIN, "disabled": 1}, "Packaging"),
			(PLAIN, "In Transit"),
			(PLAIN, "Returns Quarantine"),
			({**PLAIN, "is_rejected_warehouse": 1}, "Dispatch"),
		):
			self.assertTrue(fs.warehouse_problem(have, fs.WAREHOUSES[name], SHOP), (have, name))


class Accounts(unittest.TestCase):
	GOOD = {"is_group": 0, "disabled": 0, "root_type": "Asset", "account_type": "Cash"}

	def test_right_or_untyped_is_used(self):
		self.assertIsNone(fs.account_problem(self.GOOD, "Asset", "Cash"))
		self.assertIsNone(fs.account_problem({**self.GOOD, "account_type": ""}, "Asset", "Cash"))
		self.assertIsNone(fs.account_problem({**self.GOOD, "root_type": "Expense", "account_type": "Tax"}, "Expense", None))

	def test_wrong_is_listed(self):
		for wrong in ({"is_group": 1}, {"disabled": 1}, {"root_type": "Liability"}, {"account_type": "Bank"}):
			self.assertTrue(fs.account_problem({**self.GOOD, **wrong}, "Asset", "Cash"), wrong)

	def test_names(self):
		self.assertEqual(fs.full_name(fs.RIDER_CASH_ACCOUNT, "CB"), "Cash held by riders - CB")
		self.assertEqual(fs.full_name(fs.COST_CENTRE, "CB"), "Fulfilment and delivery - CB")


class Options(unittest.TestCase):
	def test_defaults_are_a_dry_run_without_reservation(self):
		self.assertEqual(fs.parse(["s"]), ("s", False, False, SHOP))

	def test_all_options(self):
		self.assertEqual(fs.parse(["s", "--company", "X", "--reservation", "--apply"]), ("s", True, True, "X"))

	def test_refused(self):
		for argv in ([], ["s", "t"], ["s", "--company"], ["s", "--no"]):
			with self.assertRaises(SystemExit):
				fs.parse(argv)


if __name__ == "__main__":
	unittest.main()
