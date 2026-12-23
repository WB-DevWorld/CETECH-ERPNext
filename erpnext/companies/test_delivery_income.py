"""Tests of the decisions in delivery_income.py. Run: python -m unittest erpnext/companies/test_delivery_income.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import delivery_income as di  # noqa: E402

GOOD = {"is_group": 0, "disabled": 0, "root_type": "Income", "account_type": "Chargeable"}


class Account(unittest.TestCase):
	def test_an_income_account_that_is_chargeable_or_has_no_type_may_be_used(self):
		for kind in ("Chargeable", "", None):
			self.assertIsNone(di.account_problem({**GOOD, "account_type": kind}))

	def test_other_accounts_are_refused(self):
		for wrong in ({"is_group": 1}, {"disabled": 1}, {"root_type": "Expense"}, {"account_type": "Income Account"}):
			self.assertTrue(di.account_problem({**GOOD, **wrong}), wrong)


class TheConnection(unittest.TestCase):
	def test_an_empty_box_is_filled_and_another_account_is_left(self):
		self.assertEqual(di.connection_step(None, "D - CB", False), "set")
		self.assertEqual(di.connection_step("D - CB", "D - CB", False), "right")
		self.assertEqual(di.connection_step("D - XY", "D - CB", False), "differs")

	def test_replace_is_a_choice(self):
		self.assertEqual(di.connection_step("D - XY", "D - CB", True), "set")


class Options(unittest.TestCase):
	def test_all_options(self):
		self.assertEqual(di.parse(["s"]), ("s", False, False, "Consolidated Businesses", ""))
		self.assertEqual(
			di.parse(["s", "--company", "X", "--connection", "m", "--replace", "--apply"]), ("s", True, True, "X", "m")
		)

	def test_refused(self):
		for argv in ([], ["s", "t"], ["s", "--replace"], ["s", "--company"], ["s", "--no"]):
			with self.assertRaises(SystemExit):
				di.parse(argv)


if __name__ == "__main__":
	unittest.main()
