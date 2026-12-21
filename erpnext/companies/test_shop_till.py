"""Tests of the plain parts of shop_till.py. Run: python -m unittest erpnext/companies/test_shop_till.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import shop_till as st


class PaymentRows(unittest.TestCase):
    def test_default_copied_and_missing_accounts_filled(self):
        rows, add, missing = st.payment_rows(
            [("Cash", 1), ("MoMo", 0), ("Card", 0)],
            {"Cash": "", "MoMo": "", "Card": "Card Settlement Clearing - CB"},
            {"Cash": "Cash - CB", "MoMo": "MTN Mobile Money - CB"},
        )
        self.assertEqual([r["mode_of_payment"] for r in rows], ["Cash", "MoMo", "Card"])
        self.assertEqual([r["default"] for r in rows], [1, 0, 0])
        self.assertEqual(add, [("Cash", "Cash - CB"), ("MoMo", "MTN Mobile Money - CB")])
        self.assertEqual(missing, [])

    def test_a_method_without_an_account_or_candidate_is_named(self):
        _, add, missing = st.payment_rows([("Cash", 1), ("MoMo", 0)], {"Cash": "Cash - CB"}, {})
        self.assertEqual(add, [])
        self.assertEqual(missing, ["MoMo"])

    def test_first_method_is_default_when_none_is(self):
        rows, _, _ = st.payment_rows([("Cash", 0), ("Card", 0)], {"Cash": "a", "Card": "b"}, {})
        self.assertEqual([r["default"] for r in rows], [1, 0])

    def test_candidate_same_name_then_cash(self):
        have = {"MTN Mobile Money - CB"}
        self.assertEqual(
            st.candidate_for("MTN Mobile Money - CETECH", "CB", have.__contains__, "Bank", "Cash - CB"),
            "MTN Mobile Money - CB",
        )
        self.assertEqual(st.candidate_for("Card - CETECH", "CB", have.__contains__, "Bank", "Cash - CB"), "")
        self.assertEqual(st.candidate_for("Till Cash - CETECH", "CB", have.__contains__, "Cash", "Cash - CB"), "Cash - CB")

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
