"""Tests of the plain parts of cost_prices.py. Run: python -m unittest erpnext/companies/test_cost_prices.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import cost_prices as c


class Options(unittest.TestCase):
    def test_the_rule_of_cetech_ghana_is_the_start(self):
        site, chosen, on = c.parse(["s", "--out", "l.csv"])
        self.assertEqual((site, chosen["--company"], chosen["--markup"], chosen["--tax"]), ("s", "CETECH Ghana", 30.0, 20.0))
        self.assertEqual(on, set())

    def test_every_step_that_changes_a_price_is_asked_for(self):
        _site, _chosen, on = c.parse(["s", "--out", "l.csv", "--put-on", "--apply"])
        self.assertEqual(on, {"--put-on", "--apply"})

    def test_what_is_refused(self):
        for argv in ([], ["s"], ["s", "--out"], ["s", "--out", "l", "--x"], ["s", "--out", "l", "--markup", "a"], ["s", "--out", "l", "--tax", "-1"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                c.parse(argv)


class Lists(unittest.TestCase):
    def test_the_keep_list(self):
        self.assertEqual(c.read_keep(["item_code,why", " A ,x", ",", "B,", "A,"]), ["A", "B"])
        for lines in ([], ["code", "A"], ["item_code"]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                c.read_keep(lines)

    def test_a_line_has_every_column_and_both_prices(self):
        row = c.list_row({"item_code": "A", "price_now": 1560, "landed_cost": 1000, "kept": 1}, 1500)
        self.assertEqual(set(row), set(c.COLUMNS))
        self.assertEqual((row["price_before"], row["price_after"], row["price_is_kept"]), (1500, 1560, "yes"))

    def test_parts(self):
        self.assertEqual([len(p) for p in c.in_parts(list(range(450)))], [200, 200, 50])
        self.assertEqual(c.in_parts([]), [])


if __name__ == "__main__":
    unittest.main()
