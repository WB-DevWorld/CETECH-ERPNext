"""Tests of the decisions in one_payment.py. Run: python -m unittest erpnext/companies/test_one_payment.py"""

import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
import one_payment as op  # noqa: E402

LINE = {
	"medusa_sales_channel": "sc_1",
	"collecting_company": "Shop",
	"company": "Seller",
	"held_account": "Held - S",
	"owed_account": "Owed - SH",
}


class PayOver(unittest.TestCase):
	def test_what_both_books_say_is_sent_over(self):
		amount, why = op.pay_over_plan(120.5, 120.50, [])
		self.assertEqual((float(amount), why), (120.5, None))

	def test_nothing_owed(self):
		self.assertEqual(op.pay_over_plan(0, 0, []), (0, None))

	def test_listed_for_a_person(self):
		for owed, held, waiting, word in ((120, 100, [], "differ"), (120, 120, ["JE-1"], "JE-1"), (-5, -5, [], "nets")):
			amount, why = op.pay_over_plan(owed, held, waiting)
			self.assertEqual(amount, 0)
			self.assertIn(word, why)


class Lines(unittest.TestCase):
	def test_plan(self):
		self.assertEqual(op.line_plan([], LINE), "add")
		self.assertEqual(op.line_plan([{**LINE, "company": "Other"}], LINE), "add")
		self.assertEqual(op.line_plan([LINE], LINE), "right")
		self.assertEqual(op.line_plan([{**LINE, "owed_account": "X"}], LINE), "differs")


class Options(unittest.TestCase):
	def test_read(self):
		site, o = op.parse(["s", "--seller", "A", "--pay-over", "--to", "2027-01-10", "--apply"])
		self.assertEqual((site, o["--seller"], o["--shop"], o["--to"]), ("s", "A", op.SHOP, date(2027, 1, 10)))
		self.assertTrue(o["apply"] and o["pay_over"])

	def test_refused(self):
		seller = ["s", "--seller", "A"]
		for argv in (
			[],
			["s"],
			["s", "--seller", op.SHOP],
			[*seller, "--connection", "m"],
			[*seller, "--to", "2027-01-10"],
			[*seller, "--pay-over", "--to", "soon"],
			[*seller, "--pay-over", "--connection", "m", "--channel", "sc_1"],
			[*seller, "--no"],
			[*seller, "--shop"],
		):
			with self.subTest(argv), self.assertRaises(SystemExit):
				op.parse(argv)


if __name__ == "__main__":
	unittest.main()
