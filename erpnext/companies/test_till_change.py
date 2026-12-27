"""Tests of the plain parts of till_change.py. Run: python -m unittest erpnext/companies/test_till_change.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import till_change as tc


class CashAccount(unittest.TestCase):
    def test_the_tills_own_cash(self):
        ways = [("MoMo", "Bank", 0), ("Cash", "Cash", 1)]
        self.assertEqual(tc.cash_account(ways, {"MoMo": "MoMo - CB", "Cash": "Cash - CB"}, "Other - CB"), "Cash - CB")

    def test_the_cash_the_till_starts_with_comes_first(self):
        ways = [("Petty", "Cash", 0), ("Cash", "Cash", 1)]
        self.assertEqual(tc.cash_account(ways, {"Petty": "Petty - CB", "Cash": "Cash - CB"}, ""), "Cash - CB")

    def test_without_an_account_the_companys_own(self):
        self.assertEqual(tc.cash_account([("Cash", "Cash", 1)], {"Cash": None}, "Cash - CB"), "Cash - CB")
        self.assertEqual(tc.cash_account([], {}, None), "")


class Judge(unittest.TestCase):
    ACCOUNTS = {"Cash - CB", "MoMo - CB"}

    def judge(self, present, of, wanted="Cash - CB"):
        return tc.judge(present, of, "CB", self.ACCOUNTS, wanted)[0]

    def test_empty_is_filled(self):
        self.assertEqual(tc.judge("", None, "CB", self.ACCOUNTS, "Cash - CB"), ("fill", "Cash - CB"))

    def test_nothing_to_fill_it_with(self):
        self.assertEqual(self.judge(None, None, ""), "stuck")

    def test_what_a_person_chose_is_never_changed(self):
        self.assertEqual(self.judge("Cash - CETECH", "CETECH"), "note")
        self.assertEqual(self.judge("Petty - CB", "CB"), "note")

    def test_right(self):
        self.assertEqual(self.judge("Cash - CB", "CB"), "right")


class LeftInCash(unittest.TestCase):
    def test_change_on_an_account_nobody_paid_to(self):
        self.assertTrue(tc.left_in_cash({"change": 5, "account": "Cash - CETECH"}, {"Cash - CB"}))
        self.assertTrue(tc.left_in_cash({"change": 5, "account": None}, {"Cash - CB"}))

    def test_change_from_the_same_cash_or_none(self):
        self.assertFalse(tc.left_in_cash({"change": 5, "account": "Cash - CB"}, {"Cash - CB"}))
        self.assertFalse(tc.left_in_cash({"change": 0, "account": "Cash - CETECH"}, {"Cash - CB"}))


class Parse(unittest.TestCase):
    def test_options(self):
        self.assertEqual(tc.parse(["s.local"]), ("s.local", False, False))
        self.assertEqual(tc.parse(["s.local", "--apply", "--sales"]), ("s.local", True, True))

    def test_unknown_option_refused(self):
        with self.assertRaises(SystemExit):
            tc.parse(["s.local", "--aply"])


if __name__ == "__main__":
    unittest.main()
