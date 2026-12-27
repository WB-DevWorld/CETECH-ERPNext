"""Tests of the plain parts of order_tags.py. Run: python -m unittest erpnext/bridge/test_order_tags.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import order_tags as ot


class Options(unittest.TestCase):
    def test_a_new_field_offers_the_four_platforms_after_an_empty_one(self):
        self.assertEqual(ot.platform_field("po_date")["options"], "\nERPNext till\nERPNext desk\nMedusa\nWooCommerce")

    def test_right_options_are_left(self):
        self.assertIsNone(ot.options_text("\nERPNext till\nERPNext desk\nMedusa\nWooCommerce"))

    def test_a_platform_added_by_staff_is_kept(self):
        self.assertIsNone(ot.options_text("\nERPNext till\nERPNext desk\nMedusa\nWooCommerce\nShopify"))
        self.assertEqual(ot.options_text("\nShopify\nMedusa"), "\nShopify\nMedusa\nERPNext till\nERPNext desk\nWooCommerce")

    def test_the_first_empty_option_is_put_back(self):
        self.assertEqual(ot.options_text("ERPNext till\nERPNext desk\nMedusa\nWooCommerce"), "\nERPNext till\nERPNext desk\nMedusa\nWooCommerce")


class Fields(unittest.TestCase):
    def test_both_tags_on_the_selling_and_buying_documents(self):
        self.assertEqual(
            set(ot.DOCTYPES),
            {"Sales Order", "Delivery Note", "Sales Invoice", "POS Invoice", "Payment Entry", "Purchase Order", "Purchase Receipt", "Purchase Invoice"},
        )
        self.assertEqual(ot.order_number_field()["insert_after"], ot.PLATFORM)
        self.assertEqual(ot.order_number_field()["search_index"], 1)

    def test_a_buyer_sees_them_only_for_an_online_shop_s_order(self):
        for doctype in ot.DOCTYPES:
            rule = ot.shown(doctype)
            self.assertEqual(bool(rule), doctype.startswith("Purchase"), doctype)
            self.assertEqual(ot.platform_field("supplier_name", rule)["depends_on"], rule)
            self.assertEqual(ot.order_number_field(rule)["depends_on"], rule)
        self.assertIn("doc.store_order_number", ot.FOR_A_STORE_ORDER)

    def test_the_copy_switch_starts_off(self):
        self.assertEqual(ot.supplies_field("abbr")["default"], "0")

    def test_options(self):
        self.assertEqual(ot.parse(["s"]), ("s", False))
        self.assertEqual(ot.parse(["s", "--apply"]), ("s", True))
        with self.assertRaises(SystemExit):
            ot.parse(["s", "--mandatory"])


if __name__ == "__main__":
    unittest.main()
