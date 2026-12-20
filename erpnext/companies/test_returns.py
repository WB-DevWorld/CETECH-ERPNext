"""Tests of the plain parts of returns.py. Run: python -m unittest erpnext/companies/test_returns.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import returns as rt


class Lines(unittest.TestCase):
    def test_item_quantity_pairs(self):
        self.assertEqual(rt.parse_lines("CT-1=2, CT-2=1,CT-1=1"), {"CT-1": 3.0, "CT-2": 1.0})
        for bad in ("CT-1", "CT-1=0", "=2", "CT-1=two", ""):
            with self.assertRaises(SystemExit):
                rt.parse_lines(bad)

    def test_never_more_back_than_is_left_on_the_invoice(self):
        lines = [("r1", "CT-1", 2), ("r2", "CT-1", 3), ("r3", "CT-2", 1)]
        self.assertEqual(rt.trim(lines, {"CT-1": 4}), ({"r1": -2, "r2": -2}, []))
        self.assertEqual(rt.trim(lines, {"CT-2": 2})[1], ["CT-2: 1 more than is left on the invoice"])

    def test_options(self):
        self.assertEqual(rt.parse(["s", "--invoice", "SI-1", "--return", "A=1"]), ("s", "SI-1", {"A": 1.0}, False))
        with self.assertRaises(SystemExit):
            rt.parse(["s", "--return", "A=1"])


if __name__ == "__main__":
    unittest.main()
