"""Tests of the decisions in shop_payments.py. Run: python -m unittest erpnext/companies/test_shop_payments.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import shop_payments as sp  # noqa: E402

SHOP_LINE = ("Paystack", "Paystack Clearing - CB", "Consolidated Businesses")
PLAN_LINE = ("Paystack", "Paystack Clearing - XY", "Plan Seller")


class Lines(unittest.TestCase):
	def test_a_method_gets_a_line_for_each_company(self):
		self.assertEqual(sp.row_plan([SHOP_LINE], [PLAN_LINE]), ([PLAN_LINE], [], []))

	def test_a_second_run_adds_nothing(self):
		self.assertEqual(sp.row_plan([SHOP_LINE, PLAN_LINE], [SHOP_LINE, PLAN_LINE]), ([], [SHOP_LINE, PLAN_LINE], []))

	def test_capitals_do_not_matter(self):
		have = [("paystack", *SHOP_LINE[1:])]
		self.assertEqual(sp.row_plan(have, [SHOP_LINE])[0], [])

	def test_a_line_staff_pointed_elsewhere_is_left(self):
		have = [("Paystack", "Bank - CB", "Consolidated Businesses")]
		self.assertEqual(sp.row_plan(have, [SHOP_LINE]), ([], [], [("Paystack", "Consolidated Businesses", "Bank - CB")]))


class Options(unittest.TestCase):
	def test_all_options(self):
		self.assertEqual(
			sp.parse(["s", "--held-by", "X", "--connection", "m", "--paystack-for", "A, B", "--apply"]),
			("s", True, "Consolidated Businesses", "X", "m", ["A", "B"]),
		)

	def test_refused(self):
		for argv in ([], ["s"], ["s", "--held-by", ""], ["s", "--held-by", "X", "--paystack-for", "A"], ["s", "--held-by", "X", "--no"]):
			with self.assertRaises(SystemExit):
				sp.parse(argv)


if __name__ == "__main__":
	unittest.main()
