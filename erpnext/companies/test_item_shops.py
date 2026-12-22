"""Tests of the plain parts of item_shops.py. Run: python -m unittest erpnext/companies/test_item_shops.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import item_shops as s


class ReadList(unittest.TestCase):
    def test_a_list_is_read_and_empty_lines_are_skipped(self):
        lines = ["item_code,shop,replaces", "A, Paint Shop ,", ",,", "B,WC Shop,Paint Shop"]
        self.assertEqual(s.read_list(lines), {"A": ("Paint Shop", None), "B": ("WC Shop", "Paint Shop")})

    def test_replaces_may_be_left_out(self):
        self.assertEqual(s.read_list(["item_code,shop", "A,Paint Shop"]), {"A": ("Paint Shop", None)})

    def test_a_list_that_is_not_clear_is_refused(self):
        for lines in ([], ["code,shop", "A,B"], ["item_code,shop"], ["item_code,shop", "A,"], ["item_code,shop", "A,X", "A,Y"]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                s.read_list(lines)


class Plan(unittest.TestCase):
    def test_an_item_with_no_shop_gets_the_one_chosen(self):
        self.assertEqual(s.plan_item(set(), "Paint", None), "Paint")
        self.assertEqual(s.plan_item({None, ""}, "Paint", "Hardware"), "Paint")

    def test_a_shop_already_there_is_kept(self):
        self.assertIsNone(s.plan_item({"Hardware"}, "Paint", None))
        self.assertIsNone(s.plan_item({"WC"}, "Paint", "Hardware"))
        self.assertIsNone(s.plan_item({"Hardware", "WC"}, "Paint", "Hardware"))

    def test_only_the_shop_named_is_replaced_and_once(self):
        self.assertEqual(s.plan_item({"Hardware"}, "Paint", "Hardware"), "Paint")
        self.assertIsNone(s.plan_item({"Paint"}, "Paint", "Hardware"))


class Options(unittest.TestCase):
    def test_options(self):
        self.assertEqual(s.parse(["site", "l.csv"]), ("site", "l.csv", False, s.COMPANY))
        self.assertEqual(s.parse(["site", "l.csv", "--company", "X", "--apply"]), ("site", "l.csv", True, "X"))
        for argv in (["site"], ["site", "l.csv", "--x"], ["site", "l.csv", "--company"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                s.parse(argv)


if __name__ == "__main__":
    unittest.main()
