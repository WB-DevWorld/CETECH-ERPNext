"""Tests of the plain parts of cost_prices.py. Run: python -m unittest erpnext/companies/test_cost_prices.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import cost_prices as c


class Options(unittest.TestCase):
    def test_the_rule_of_cetech_ghana_is_the_start(self):
        site, chosen, on = c.parse(["s", "--out", "l.csv"])
        self.assertEqual((site, chosen["--company"], chosen["--markup"], chosen["--tax"]), ("s", "CETECH Ghana", 30.0, 20.0))
        self.assertEqual(on, set())

    def test_every_step_that_changes_a_price_is_asked_for(self):
        _site, _chosen, on = c.parse(["s", "--out", "l.csv", "--put-on", "--apply"])
        self.assertEqual(on, {"--put-on", "--apply"})

    def test_what_is_refused(self):
        for argv in ([], ["s"], ["s", "--out"], ["s", "--out", "l", "--x"], ["s", "--out", "l", "--markup", "a"], ["s", "--out", "l", "--tax", "-1"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                c.parse(argv)


class Lists(unittest.TestCase):
    def test_the_keep_list(self):
        self.assertEqual(c.read_codes(["item_code,why", " A ,x", ",", "B,", "A,"]), ["A", "B"])
        for lines in ([], ["code", "A"], ["item_code"]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                c.read_codes(lines)

    def test_only_some_items(self):
        _site, chosen, on = c.parse(["s", "--out", "l.csv", "--only", "first.csv", "--work-back"])
        self.assertEqual((chosen["--only"], on), ("first.csv", {"--work-back"}))
        with self.assertRaisesRegex(ValueError, "--only"):
            c.read_codes(["code", "A"], "--only")

    def test_a_line_has_every_column_and_both_prices(self):
        row = c.list_row({"item_code": "A", "price_now": 1560, "landed_cost": 1000, "kept": 1}, 1500)
        self.assertEqual(set(row), set(c.COLUMNS))
        self.assertEqual((row["price_before"], row["price_after"], row["price_is_kept"]), (1500, 1560, "yes"))

    def test_parts(self):
        self.assertEqual([len(p) for p in c.in_parts(list(range(450)))], [200, 200, 50])
        self.assertEqual(c.in_parts([]), [])


class Row:
    def __init__(self, **values):
        self.__dict__.update(values)

    def update(self, values):
        self.__dict__.update(values)


class Policy(Row):
    def __init__(self):
        super().__init__(company=None, enabled=0, margin_basis=None, retail_margin=0, price_lists=[])
        self.extra_percent = self.extra_amount = 0

    def get(self, key):
        return getattr(self, key, None)

    def append(self, _table, values):
        self.price_lists.append(Row(kind=None, prices_include_vat=0, **values))
        return self.price_lists[-1]

    def save(self, ignore_permissions=False):
        pass


class Site:
    def __init__(self):
        self.policy = None

    def get_all(self, *_a, **_k):
        return ["P1"] if self.policy else []

    def get_doc(self, *_a):
        return self.policy

    def new_doc(self, _doctype):
        self.policy = Policy()
        return self.policy


class TheRule(unittest.TestCase):
    engine = Row(ON_TOP="on top", APPLY_AND_FOLLOW="follow")

    def run_it(self, site, markup=30.0, follow=False):
        return c.set_policy(site, self.engine, "CETECH Ghana", "Retail", markup, follow)[1]

    def test_a_second_run_says_the_rule_is_as_it_was(self):
        site = Site()
        self.assertEqual(self.run_it(site), "made")
        self.assertEqual(self.run_it(site), "as it was")

    def test_another_markup_or_following_the_cost_is_a_change(self):
        site = Site()
        self.run_it(site)
        self.assertEqual(self.run_it(site, markup=35.0), "changed")
        self.assertEqual(self.run_it(site, markup=35.0, follow=True), "changed")
        self.assertEqual(self.run_it(site, markup=35.0, follow=True), "as it was")


if __name__ == "__main__":
    unittest.main()
