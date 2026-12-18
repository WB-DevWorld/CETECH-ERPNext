"""Tests of the split's arithmetic. Run: python -m unittest erpnext/consolidated/test_business_split.py"""

import os
import sys
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.dirname(__file__))
import business_split as bs  # noqa: E402

B = {"KingSales - CB", "Matlao - CB", "FLAIROC - CB"}
ACC = {
	"Sales - CB": ("Income", ""),
	"Cash - CB": ("Asset", "Cash"),
	"MoMo - CB": ("Asset", "Bank"),
	"VAT - CB": ("Liability", "Tax"),
	"NHIL - CB": ("Liability", "Tax"),
	"Debtors - CB": ("Asset", "Receivable"),
	"Stock In Hand - CB": ("Asset", "Stock"),
}


def line(no, account, cc, debit=0, credit=0, vt="Sales Invoice"):
	return {"voucher_type": vt, "voucher_no": no, "account": account, "cost_center": cc, "debit": debit, "credit": credit}


def balance(rows):
	return round(sum(r["debit_in_account_currency"] - r["credit_in_account_currency"] for r in rows), 2)


class Arithmetic(unittest.TestCase):
	def test_mixed_basket_split_by_income(self):
		lines = [
			line("S1", "Sales - CB", "KingSales - CB", credit=60),
			line("S1", "Sales - CB", "Matlao - CB", credit=40),
			line("S1", "VAT - CB", "Main - CB", credit=15),
			line("S1", "Cash - CB", "Main - CB", debit=115),
		]
		moves, notes = bs.plan_split(lines, B, ACC)
		self.assertEqual(moves[("Cash - CB", "Main - CB", "KingSales - CB")], Decimal("69.00"))
		self.assertEqual(moves[("Cash - CB", "Main - CB", "Matlao - CB")], Decimal("46.00"))
		self.assertEqual(moves[("VAT - CB", "Main - CB", "KingSales - CB")], Decimal("-9.00"))
		self.assertEqual(moves[("VAT - CB", "Main - CB", "Matlao - CB")], Decimal("-6.00"))
		rows = bs.journal_rows(moves)
		self.assertEqual(balance(rows), 0)
		# every account's own total is unchanged
		for account in ("Cash - CB", "VAT - CB"):
			self.assertEqual(round(sum(r["debit_in_account_currency"] - r["credit_in_account_currency"] for r in rows if r["account"] == account), 2), 0)

	def test_cents_add_up(self):
		lines = [
			line("S2", "Sales - CB", "KingSales - CB", credit=1),
			line("S2", "Sales - CB", "Matlao - CB", credit=1),
			line("S2", "Sales - CB", "FLAIROC - CB", credit=1),
			line("S2", "Cash - CB", "Main - CB", debit=10),
		]
		moves, _ = bs.plan_split(lines, B, ACC)
		self.assertEqual(sum(moves.values()), Decimal("10.00"))

	def test_shared_income_stays(self):
		lines = [
			line("S3", "Sales - CB", "KingSales - CB", credit=50),
			line("S3", "Sales - CB", "Main - CB", credit=50),
			line("S3", "Cash - CB", "Main - CB", debit=100),
		]
		moves, notes = bs.plan_split(lines, B, ACC)
		self.assertEqual(moves, {("Cash - CB", "Main - CB", "KingSales - CB"): Decimal("50.00")})
		self.assertEqual(notes["shared_income"], Decimal("50.00"))

	def test_return_moves_back(self):
		lines = [
			line("R1", "Sales - CB", "Matlao - CB", debit=20),
			line("R1", "VAT - CB", "Main - CB", debit=3),
			line("R1", "Cash - CB", "Main - CB", credit=23),
		]
		moves, _ = bs.plan_split(lines, B, ACC)
		self.assertEqual(moves[("Cash - CB", "Main - CB", "Matlao - CB")], Decimal("-23.00"))
		self.assertEqual(moves[("VAT - CB", "Main - CB", "Matlao - CB")], Decimal("3.00"))

	def test_receivable_and_stock_not_moved(self):
		lines = [
			line("S4", "Sales - CB", "KingSales - CB", credit=100),
			line("S4", "Debtors - CB", "Main - CB", debit=100),
			line("S4", "Stock In Hand - CB", "Main - CB", credit=70),
		]
		moves, notes = bs.plan_split(lines, B, ACC)
		self.assertEqual(moves, {})
		self.assertEqual(notes["receivable_left_shared"], Decimal("100.00"))

	def test_lines_already_on_a_business_are_left(self):
		lines = [
			line("S5", "Sales - CB", "KingSales - CB", credit=10),
			line("S5", "Cash - CB", "KingSales - CB", debit=10),
		]
		self.assertEqual(bs.plan_split(lines, B, ACC)[0], {})

	def test_no_business_income_is_reported(self):
		lines = [line("S6", "Sales - CB", "Main - CB", credit=10), line("S6", "Cash - CB", "Main - CB", debit=10)]
		moves, notes = bs.plan_split(lines, B, ACC)
		self.assertEqual(moves, {})
		self.assertEqual(notes["no_business_income"], ["S6"])

	def test_month_bounds(self):
		self.assertEqual(bs.month_bounds("2027-02"), ("2027-02-01", "2027-02-28"))
		with self.assertRaises(SystemExit):
			bs.month_bounds("Dec")

	def test_parse(self):
		self.assertEqual(bs.parse(["s", "split", "2026-12", "--apply"])[:4], ("s", "split", True, "Consolidated Businesses"))
		self.assertEqual(bs.parse(["s", "cost-centres", "--businesses", "A, B"])[4], ["A", "B"])


if __name__ == "__main__":
	unittest.main()
