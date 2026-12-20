"""Tests of the plain parts of sales_channels.py. Run: python -m unittest erpnext/bridge/test_sales_channels.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import sales_channels as sc


class Channels(unittest.TestCase):
    def test_the_five_channels_of_20_dec(self):
        self.assertEqual(
            sc.CHANNELS, ("Shop till", "Desk", "CETECH web store", "Matlao app", "CETECH Woo")
        )

    def test_woocommerce_of_the_first_run_is_renamed_once(self):
        self.assertEqual(sc.renames(["Desk", "WooCommerce"]), [("WooCommerce", "CETECH Woo")])
        self.assertEqual(sc.renames(["WooCommerce", "CETECH Woo"]), [])
        self.assertEqual(sc.renames(["CETECH Woo"]), [])

    def test_only_missing_channels_are_made(self):
        self.assertEqual(sc.channels_to_make([]), list(sc.CHANNELS))
        self.assertEqual(
            sc.channels_to_make(["Shop  till", "Desk", "Other"]),
            ["CETECH web store", "Matlao app", "CETECH Woo"],
        )
        self.assertEqual(sc.channels_to_make(list(sc.CHANNELS)), [])


class Tills(unittest.TestCase):
    def test_an_empty_till_gets_shop_till_and_another_value_is_left(self):
        plan = sc.till_plan({"B": "", "A": "Shop till", "C": "Desk"}, "sales_channel")
        self.assertEqual(plan, [("A", "Shop till", "ok"), ("B", "", "set"), ("C", "Desk", "leave")])


class Mandatory(unittest.TestCase):
    def test_accounts_already_required_are_left(self):
        self.assertEqual(
            sc.accounts_to_require(["Sales - CB", "Delivery Income - CB"], {"Sales - CB"}),
            ["Delivery Income - CB"],
        )
        self.assertEqual(sc.accounts_to_require(["Sales - CB"], {"Sales - CB"}), [])

    def test_options(self):
        self.assertEqual(sc.parse(["site"]), ("site", False, False))
        self.assertEqual(sc.parse(["site", "--apply", "--mandatory"]), ("site", True, True))
        with self.assertRaises(SystemExit):
            sc.parse(["site", "--other"])


if __name__ == "__main__":
    unittest.main()
