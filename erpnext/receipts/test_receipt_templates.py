"""Tests of receipt_templates.py without a site. Run: python -m unittest erpnext/receipts/test_receipt_templates.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import receipt_templates as rt  # noqa: E402


class Formats(unittest.TestCase):
	def test_four_formats_two_doctypes(self):
		names = [(n, d) for n, d, _ in rt.wanted_formats()]
		self.assertEqual(
			names,
			[
				("Shop receipt", "Sales Invoice"),
				("Shop receipt (POS Invoice)", "POS Invoice"),
				("Shop receipt, by business", "Sales Invoice"),
				("Shop receipt, by business (POS Invoice)", "POS Invoice"),
			],
		)

	def test_templates_name_the_shop_only(self):
		for _, _, html in rt.wanted_formats():
			self.assertIn("doc.company", html)
			self.assertIn("company.tax_id", html)
			self.assertEqual(html.count(">TIN "), 1)  # printed once, the shop's

	def test_by_business_groups_by_owner_or_cost_centre(self):
		html = dict((n, h) for n, _, h in rt.wanted_formats())["Shop receipt, by business"]
		self.assertIn('"owning_company"', html)
		self.assertIn('"Businesses"', html)
		self.assertIn("Subtotal", html)

	def test_same_html_ignores_outer_space(self):
		self.assertTrue(rt.same_html(" a\n", "a"))
		self.assertFalse(rt.same_html("a", "b"))


class Parse(unittest.TestCase):
	def test_till_needs_use(self):
		with self.assertRaises(SystemExit):
			rt.parse(["s", "--till", "Nmai"])
		self.assertEqual(rt.parse(["s", "--till", "T", "--use", "Shop receipt", "--apply"]), ("s", True, False, "T", "Shop receipt"))


if __name__ == "__main__":
	unittest.main()
