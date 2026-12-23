"""Tests of the decisions in plan_seller.py. Run: python -m unittest erpnext/companies/test_plan_seller.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import plan_seller as ps  # noqa: E402

WANT = {"default_warehouse": "Stores - BPA", "selling_cost_center": "Main - BPA"}
SERVICE = {"is_stock_item": 0, "disabled": 0}


class ItemPlan(unittest.TestCase):
	def test_a_missing_item_is_made_with_the_seller_s_defaults(self):
		self.assertEqual(ps.item_plan(None, None, WANT), ("make", WANT, None))

	def test_a_second_run_changes_nothing(self):
		self.assertEqual(ps.item_plan(SERVICE, dict(WANT), WANT), ("right", {}, None))

	def test_only_empty_defaults_are_filled(self):
		typed = {"default_warehouse": "Other - BPA", "selling_cost_center": None}
		self.assertEqual(
			ps.item_plan(SERVICE, typed, WANT), ("complete", {"selling_cost_center": "Main - BPA"}, None)
		)

	def test_an_item_there_with_no_row_for_the_seller_gets_one(self):
		self.assertEqual(ps.item_plan(SERVICE, None, WANT), ("complete", WANT, None))

	def test_a_stock_item_or_a_disabled_one_is_for_a_person(self):
		self.assertEqual(ps.item_plan({"is_stock_item": 1}, None, WANT)[0], "differs")
		self.assertEqual(ps.item_plan({"is_stock_item": 0, "disabled": 1}, None, WANT)[0], "differs")


class Options(unittest.TestCase):
	def test_defaults(self):
		self.assertEqual(ps.parse(["s"]), ("s", False, "Consolidated Businesses", ("BPA CETECH GLOBAL LTD", "BPA")))

	def test_another_company(self):
		self.assertEqual(ps.parse(["s", "--company", "X Ltd=XL", "--apply"])[3], ("X Ltd", "XL"))

	def test_refused(self):
		for argv in ([], ["s", "--nope"], ["s", "--company", "A=A,B=B"], ["s", "--company", "Consolidated Businesses=CB"]):
			with self.assertRaises(SystemExit):
				ps.parse(argv)

	def test_the_five_codes_medusa_sends(self):
		self.assertEqual([c for c, _ in ps.PLANS], [f"MATLAO-PLAN-{n}" for n in ("BASIC", "PLUS", "PRO", "MAX", "ULTRA")])


if __name__ == "__main__":
	unittest.main()
