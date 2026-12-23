"""Tests of the plain parts of pim_first.py. Run: python -m unittest erpnext/pim/test_pim_first.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import pim_first as p


def row(parent, centre, company="A"):
    return {"parent": parent, "company": company, "selling_cost_center": centre}


class Options(unittest.TestCase):
    def test_options(self):
        self.assertEqual(p.parse(["site"]), ("site", {}, False, False))
        self.assertEqual(
            p.parse(["site", "--unit", "Pieces", "--owner", "X", "--apply"]),
            ("site", {"new_item_stock_uom": "Pieces", "default_owning_business": "X"}, True, False),
        )
        self.assertEqual(p.parse(["site", "--off", "--apply"]), ("site", {}, True, True))

    def test_what_is_not_clear_is_refused(self):
        for argv in ([], ["a", "b"], ["site", "--x"], ["site", "--unit"], ["site", "--unit", "--apply"], ["site", "--off", "--unit", "X"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                p.parse(argv)


class Version(unittest.TestCase):
    def test_versions_compare_as_numbers(self):
        self.assertEqual(p.version("0.29.1"), (0, 29, 1))
        self.assertEqual(p.version("1.0"), (1, 0, 0))
        self.assertEqual(p.version("0.27.0-rc1"), (0, 27, 0))
        self.assertLess(p.version("0.9.0"), p.OLDEST)


class WithoutAShop(unittest.TestCase):
    def test_one_row_that_counts_is_enough(self):
        asked = []

        def why_not(centre, company):
            asked.append((centre, company))
            return None if centre == "Paint" else "no shop"

        rows = [row("I1", "Main"), row("I1", "Paint"), row("I2", "Main"), row("I3", None), row("I4", "Paint")]
        self.assertEqual(p.without_a_shop(["I1", "I2", "I3", "I4", "I5"], rows, why_not), ["I2", "I3", "I5"])
        self.assertEqual(asked, [("Main", "A"), ("Paint", "A")])


class Shorten(unittest.TestCase):
    def test_a_long_list_says_how_many_more(self):
        self.assertEqual(p.shorten(["a", "b"]), "a, b")
        self.assertTrue(p.shorten([str(n) for n in range(p.SHOWN + 3)]).endswith(" and 3 more"))


if __name__ == "__main__":
    unittest.main()
