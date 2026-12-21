"""Tests of the plain parts of copy_accounts.py. Run: python -m unittest erpnext/companies/test_copy_accounts.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import copy_accounts as ca


def acc(name, parent, kind=""):
    return {"account_name": name, "parent_name": parent, "account_type": kind, "account_currency": "GHS", "tax_rate": 0}


SOURCE = [
    acc("MTN Mobile Money", "Bank Accounts", "Bank"),
    acc("Access Bank", "Bank Accounts", "Bank"),
    acc("Cash", "Cash In Hand", "Cash"),
    acc("Till Cash", "Cash In Hand", "Cash"),
    acc("Odd One", "Special Group"),
]
TARGET_GROUPS = {"Bank Accounts": "Bank Accounts - CB", "Cash In Hand": "Cash In Hand - CB"}


class Plan(unittest.TestCase):
    def test_copies_missing_under_same_group(self):
        make, skipped = ca.plan(SOURCE, {"Cash", "Bank Accounts", "Cash In Hand"}, TARGET_GROUPS, {"Access Bank"})
        self.assertEqual([(a["account_name"], a["parent_account"], a["account_type"]) for a in make], [
            ("MTN Mobile Money", "Bank Accounts - CB", "Bank"),
            ("Till Cash", "Cash In Hand - CB", "Cash"),
        ])
        self.assertEqual([n for n, _ in skipped], ["Access Bank", "Odd One"])

    def test_second_run_makes_nothing(self):
        have = {"Cash", "MTN Mobile Money", "Till Cash", "Bank Accounts", "Cash In Hand"}
        make, _ = ca.plan(SOURCE, have, TARGET_GROUPS, {"Access Bank"})
        self.assertEqual(make, [])


class Parse(unittest.TestCase):
    def test_needs_to(self):
        with self.assertRaises(SystemExit):
            ca.parse(["s.local"])

    def test_defaults(self):
        self.assertEqual(ca.parse(["s.local", "--to", "Consolidated Businesses"]), ("s.local", "CETECH Ghana", "Consolidated Businesses", False))

    def test_same_company_refused(self):
        with self.assertRaises(SystemExit):
            ca.parse(["s.local", "--to", "CETECH Ghana"])


if __name__ == "__main__":
    unittest.main()
