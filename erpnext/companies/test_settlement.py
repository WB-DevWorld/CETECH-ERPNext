"""Tests of the plain parts of settlement.py. Run: python -m unittest erpnext/companies/test_settlement.py"""

import os
import sys
import unittest
from datetime import date
from decimal import Decimal

sys.path.insert(0, os.path.dirname(__file__))
import settlement as st


class ToPay(unittest.TestCase):
    def test_open_invoices_and_returns_are_netted(self):
        rows, total = st.to_pay([("PI-1", 233.0), ("PI-2", 465.6), ("RET-1", -116.4)], set())
        self.assertEqual(total, Decimal("582.20"))
        self.assertEqual([n for n, _ in rows], ["PI-1", "PI-2", "RET-1"])

    def test_an_invoice_already_on_a_payment_is_left(self):
        rows, total = st.to_pay([("PI-1", 233.0), ("PI-2", 465.6)], {"PI-1"})
        self.assertEqual((rows, total), ([("PI-2", Decimal("465.60"))], Decimal("465.60")))

    def test_nothing_open_is_nothing_to_pay(self):
        self.assertEqual(st.to_pay([("PI-1", 0)], set()), ([], Decimal(0)))


class Options(unittest.TestCase):
    def test_defaults_and_values(self):
        site, o = st.parse(["s"])
        self.assertEqual((site, o["shop"], o["to"], o["apply"]), ("s", st.SHOP, None, False))
        site, o = st.parse(["s", "--to", "2027-01-10", "--business", "KingSales", "--receive-in", "Cash - KINGSALES", "--apply"])
        self.assertEqual((o["to"], o["business"], o["apply"]), (date(2027, 1, 10), "KingSales", True))

    def test_bad_options_are_refused(self):
        for argv in (["s", "--to", "10 Jan"], ["s", "--receive-in", "Cash"], ["s", "--nope"], ["s", "--to"]):
            with self.assertRaises(SystemExit):
                st.parse(argv)


if __name__ == "__main__":
    unittest.main()
