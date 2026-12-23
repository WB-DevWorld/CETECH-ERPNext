"""Tests of the decisions in customer_returns.py. Run: python -m unittest erpnext/companies/test_customer_returns.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import customer_returns as cr  # noqa: E402


class Options(unittest.TestCase):
	def test_a_return(self):
		got = cr.parse(["s", "--invoice", "SI-1", "--return", "A=1,B=2"])
		self.assertEqual((got["invoice"], got["return"], got["apply"], got["company"]), ("SI-1", {"A": 1.0, "B": 2.0}, False, cr.SHOP))

	def test_a_check(self):
		got = cr.parse(["s", "--checked", "A=1", "--write-off", "--apply", "--company", "X"])
		self.assertEqual((got["checked"], got["where"], got["apply"], got["company"]), ({"A": 1.0}, "write-off", True, "X"))
		self.assertEqual(cr.parse(["s", "--checked", "A=1", "--to-shelf"])["where"], "to-shelf")

	def test_refused(self):
		for argv in (
			[],
			["s"],
			["s", "--invoice", "SI-1"],
			["s", "--return", "A=1"],
			["s", "--checked", "A=1"],
			["s", "--to-shelf"],
			["s", "--checked", "A=1", "--to-shelf", "--write-off"],
			["s", "--invoice", "SI-1", "--return", "A=1", "--checked", "A=1", "--to-shelf"],
			["s", "--return", "A=0", "--invoice", "SI-1"],
			["s", "t", "--invoice", "SI-1", "--return", "A=1"],
			["s", "--nope"],
			["s", "--invoice"],
		):
			with self.assertRaises(SystemExit, msg=argv):
				cr.parse(argv)


class WhatIsLeft(unittest.TestCase):
	def test_earlier_returns_and_drafts_are_taken_off_row_by_row(self):
		items = [("r1", "A", 2), ("r2", "A", 3), ("r3", "B", 1)]
		self.assertEqual(cr.left_to_return(items, {}), items)
		self.assertEqual(cr.left_to_return(items, {"A": 3}), [("r2", "A", 2), ("r3", "B", 1)])
		self.assertEqual(cr.left_to_return(items, {"A": 5, "B": 1}), [])


class Routes(unittest.TestCase):
	def test_how_the_goods_come_back(self):
		self.assertEqual(cr.stock_route(1, set()), "invoice")
		self.assertEqual(cr.stock_route(0, {"DN-1"}), "delivery note")
		self.assertEqual(cr.stock_route(0, set()), "none")

	def test_after_the_check(self):
		self.assertEqual(cr.stock_entry_plan("to-shelf", "CB"), ("Material Transfer", "Returns Quarantine - CB", "Stores - CB"))
		self.assertEqual(cr.stock_entry_plan("write-off", "CB"), ("Material Issue", "Returns Quarantine - CB", None))


if __name__ == "__main__":
	unittest.main()
