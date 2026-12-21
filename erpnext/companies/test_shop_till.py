"""Tests of the plain parts of shop_till.py. Run: python -m unittest erpnext/companies/test_shop_till.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import shop_till as st


class PaymentRows(unittest.TestCase):
    def test_default_copied_and_cash_given_the_cash_account(self):
        rows, add, missing = st.payment_rows(
            [("Cash", 1), ("MoMo", 0), ("Card", 0)],
            {"Cash": "", "MoMo": "MoMo Clearing - CB", "Card": "Card Clearing - CB"},
            {"Cash": "Cash", "MoMo": "Bank", "Card": "Bank"},
            "Cash - CB",
        )
        self.assertEqual([r["mode_of_payment"] for r in rows], ["Cash", "MoMo", "Card"])
        self.assertEqual([r["default"] for r in rows], [1, 0, 0])
        self.assertEqual(add, [("Cash", "Cash - CB")])
        self.assertEqual(missing, [])

    def test_a_bank_method_without_an_account_is_named(self):
        _, add, missing = st.payment_rows(
            [("Cash", 1), ("MoMo", 0)], {"Cash": "Cash - CB"}, {"Cash": "Cash", "MoMo": "Bank"}, "Cash - CB"
        )
        self.assertEqual(add, [])
        self.assertEqual(missing, ["MoMo"])

    def test_first_method_is_default_when_none_is(self):
        rows, _, _ = st.payment_rows(
            [("Cash", 0), ("Card", 0)], {"Cash": "a", "Card": "b"}, {}, None
        )
        self.assertEqual([r["default"] for r in rows], [1, 0])

    def test_default_name(self):
        self.assertEqual(st.default_till_name("Consolidated Businesses"), "Consolidated Businesses Till")


class Parse(unittest.TestCase):
    def test_defaults_and_options(self):
        site, opts, apply = st.parse(["s.local", "--name", "Front till", "--apply"])
        self.assertEqual(site, "s.local")
        self.assertEqual(opts["--company"], "Consolidated Businesses")
        self.assertEqual(opts["--name"], "Front till")
        self.assertTrue(apply)

    def test_unknown_option_refused(self):
        with self.assertRaises(SystemExit):
            st.parse(["s.local", "--bogus"])


if __name__ == "__main__":
    unittest.main()
