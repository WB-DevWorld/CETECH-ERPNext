"""Tests of the plain parts of fiscal_year.py. Run: python -m unittest erpnext/companies/test_fiscal_year.py"""

import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
import fiscal_year as fy

ALL = ["CETECH Ghana", "Consolidated Businesses", "KingSales"]


def year(name, start, end, companies=()):
    return {"name": name, "start": start, "end": end, "companies": list(companies)}


class Plan(unittest.TestCase):
    def test_a_missing_year_is_made_for_every_company(self):
        self.assertEqual(fy.plan(2027, [year("2026", date(2026, 1, 1), date(2026, 12, 31))], ALL), ("make", None))

    def test_a_year_open_to_all_is_right(self):
        self.assertEqual(fy.plan(2026, [year("2026", "2026-01-01", "2026-12-31")], ALL), ("ok", "2026"))

    def test_companies_missing_from_a_listed_year_are_added(self):
        self.assertEqual(
            fy.plan(2027, [year("FY27", "2027-01-01", "2027-12-31", ["CETECH Ghana"])], ALL),
            ("add", ("FY27", ["Consolidated Businesses", "KingSales"])),
        )
        self.assertEqual(fy.plan(2027, [year("FY27", "2027-01-01", "2027-12-31", ALL)], ALL), ("ok", "FY27"))

    def test_a_year_with_other_dates_is_listed_and_nothing_made(self):
        what, why = fy.plan(2027, [year("2026-27", "2026-07-01", "2027-06-30")], ALL)
        self.assertEqual(what, "person")
        self.assertIn("2026-27", why)

    def test_options(self):
        self.assertEqual(fy.parse(["s"]), ("s", False, (2026, 2027)))
        self.assertEqual(fy.parse(["s", "--years", "2028,2027", "--apply"]), ("s", True, (2027, 2028)))
        with self.assertRaises(SystemExit):
            fy.parse(["s", "--years", "x"])


if __name__ == "__main__":
    unittest.main()
