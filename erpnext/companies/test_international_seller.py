"""Tests of the decisions in international_seller.py. Run: python -m unittest erpnext/companies/test_international_seller.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import international_seller as seller  # noqa: E402


class Decisions(unittest.TestCase):
	def test_books_in_another_currency_are_for_a_person(self):
		self.assertIsNone(seller.books_problem("USD"))
		self.assertIn("GHS", seller.books_problem("GHS"))

	def test_a_price_list_must_be_on_for_selling_and_in_dollars(self):
		right = {"currency": "USD", "selling": 1, "enabled": 1}
		self.assertIsNone(seller.list_problem(right))
		for change in ({"currency": "GHS"}, {"selling": 0}, {"enabled": 0}):
			self.assertTrue(seller.list_problem({**right, **change}))

	def test_options(self):
		self.assertEqual(
			seller.parse(["t1"]), ("t1", False, ("Intl Buyers Company", "INTL"), ["CETECH Ghana"])
		)
		self.assertEqual(
			seller.parse(["t1", "--apply", "--company", "World Shop=WS", "--suppliers", "A, B"]),
			("t1", True, ("World Shop", "WS"), ["A", "B"]),
		)
		for bad in ([], ["t1", "--what"], ["t1", "t2"], ["t1", "--company", "A=A", "--suppliers", "A"]):
			with self.assertRaises(SystemExit):
				seller.parse(bad)


if __name__ == "__main__":
	unittest.main()
