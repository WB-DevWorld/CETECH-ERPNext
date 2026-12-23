"""Tests of the decisions in launch_stock.py. Run: python -m unittest erpnext/companies/test_launch_stock.py"""

import os
import sys
import unittest
from decimal import Decimal as D

sys.path.insert(0, os.path.dirname(__file__))
import launch_stock as ls  # noqa: E402


def row(item="A", counted="10", cost="4", to_shop="6"):
	return {"item_code": item, "counted": counted, "cost": cost, "to_shop": to_shop}


class TheList(unittest.TestCase):
	def test_quantities_and_cost_are_read(self):
		self.assertEqual(ls.read_rows([row(), row("B", to_shop="")]), {"A": (D(10), D(4), D(6)), "B": (D(10), D(4), D(0))})

	def test_an_empty_line_is_passed_over(self):
		self.assertEqual(list(ls.read_rows([row(), row("", "", "", "")])), ["A"])

	def test_one_bad_row_refuses_the_whole_list(self):
		for bad in (row("B", counted="0"), row("B", cost=""), row("B", counted="ten"), row("B", counted="NaN"), row("B", to_shop="11"), row("B", to_shop="-1"), row("A"), row("")):
			with self.assertRaises(SystemExit, msg=str(bad)):
				ls.read_rows([row(), bad])

	def test_an_empty_list_is_refused(self):
		with self.assertRaises(SystemExit):
			ls.read_rows([])


class Plans(unittest.TestCase):
	rows = {"A": (D(10), D(4), D(6)), "B": (D(5), D(2), D(5)), "C": (D(3), D(1), D(0))}

	def test_the_count_is_booked_once(self):
		self.assertEqual(ls.count_plan(self.rows, {"B": 5.0}, {"C": "SR-1"}, {"B": 2.0}), (["A"], ["B"], [("C", "already on SR-1")]))

	def test_stock_without_a_cost_is_booked_with_the_cost_of_the_list(self):
		there = {"A": 10.0, "B": 5.0, "C": 3.0}
		book, right, listed = ls.count_plan(self.rows, there, {}, {"A": 0.0, "B": 2.5, "C": 1.0})
		self.assertEqual((book, right, [item for item, _why in listed]), (["A"], ["C"], ["B"]))

	def test_only_what_the_shop_buys_is_sold(self):
		lines, right, listed = ls.sell_plan(self.rows, {"A": 10.0, "B": 5.0, "C": 3.0}, {"A": D("8.08"), "B": D("3.00")}, {"B": "SI-1"})
		self.assertEqual((lines, right, listed), ([("A", D(6), D("8.08"))], [("B", "SI-1")], []))

	def test_goods_not_in_stock_or_without_a_price_are_listed(self):
		lines, _right, listed = ls.sell_plan(self.rows, {"A": 5.0, "B": 5.0}, {"A": D(8)}, {})
		self.assertEqual((lines, [item for item, _why in listed]), ([], ["A", "B"]))


class Options(unittest.TestCase):
	def test_all_options(self):
		site, apply, opts = ls.parse(["s", "--list", "f.csv", "--step", "sell", "--apply"])
		self.assertEqual((site, apply, opts["--owner"], opts["--shop"]), ("s", True, "CETECH Ghana", "Consolidated Businesses"))

	def test_refused(self):
		for argv in ([], ["s"], ["s", "--list", "f"], ["s", "--list", "f", "--step", "all"], ["s", "--list", "f", "--step", "sell", "--submit"]):
			with self.assertRaises(SystemExit):
				ls.parse(argv)


if __name__ == "__main__":
	unittest.main()
