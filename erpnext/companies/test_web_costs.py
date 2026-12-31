"""Tests of the plain parts of web_costs.py. Run: python -m unittest erpnext/companies/test_web_costs.py"""

import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import web_costs as w

HEAD = "product_id,size_id,sku,name,web_price,unit_doubt,hold\n"


class Options(unittest.TestCase):
    def test_a_dry_run_is_the_start(self):
        _site, chosen, apply = w.parse(["s", "--prices", "p.csv", "--out", "o.csv"])
        self.assertFalse(apply)
        self.assertEqual((chosen["--markup"], chosen["--tax"], chosen["--price-list"]), (30.0, 20.0, "Standard Selling"))

    def test_what_is_refused(self):
        for argv in (
            ["s"],
            ["s", "--prices", "p.csv"],
            ["s", "--prices", "p.csv", "--take-back", "o.csv", "--out", "x"],
            ["s", "--prices", "p.csv", "--out", "o.csv", "--put-on"],
            ["s", "--prices", "p.csv", "--out", "o.csv", "--tax", "much"],
        ):
            with self.assertRaises(SystemExit):
                w.parse(argv)


class TheList(unittest.TestCase):
    def test_a_list_is_read(self):
        rows = w.read_prices(io.StringIO(HEAD + "10,11,x,Paint,156.00,,\n12,,12,Brush,,,look\n"))
        self.assertEqual([row["size_id"] for row in rows], ["11", ""])
        self.assertEqual(rows[1]["hold"], "look")

    def test_a_double_or_a_line_without_a_number_refuses_the_list(self):
        for text in ("10,11,,A,1,,\n10,11,,A,2,,\n", "x,,,A,1,,\n"):
            with self.assertRaises(ValueError):
                w.read_prices(io.StringIO(HEAD + text))
        with self.assertRaises(ValueError):
            w.read_prices(io.StringIO("product_id,web_price\n1,2\n"))

    def test_numbers(self):
        self.assertEqual([w.number(t) for t in ("1,280.50", "", None, "-4", "ask")], [1280.5, 0, 0, 0, 0])


class Units(unittest.TestCase):
    def test_the_same_price_ends_every_doubt(self):
        self.assertIsNone(w.why_unit(48, 48, "sold by the box"))

    def test_a_new_web_price_near_the_old_one_is_taken(self):
        self.assertIsNone(w.why_unit(165, 110, ""))

    def test_a_box_against_a_piece_waits_for_a_person(self):
        self.assertTrue(w.why_unit(40, 0.2, ""))
        self.assertTrue(w.why_unit(40, None, "box"))
        self.assertTrue(w.why_unit(55, 40, "box"))

    def test_no_price_and_no_doubt_is_taken(self):
        self.assertIsNone(w.why_unit(6, None, ""))

    def test_two_prices_for_one_item(self):
        self.assertEqual(w.two_prices([("A", 5), ("A", 5.0), ("B", 5), ("B", 6)]), {"B"})


if __name__ == "__main__":
    unittest.main()
