"""Tests of the plain parts of item_corrections.py. Run: python -m unittest erpnext/pim/test_item_corrections.py"""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
import item_corrections as s

GROUPS = {"tools": "Tools", "pliers": "Pliers", "uncategorized": "Uncategorized"}


def line(**cells):
    return {"item_code": "A", "item_group": None, "brand": None, "status": None, "price": None, **cells}


def item(**fields):
    return {"name": "A", "item_group": "Uncategorized", "brand": None, "disabled": 0, "has_variants": 0, **fields}


def plan(row, have, template=None, priced=None):
    return s.plan(row, have, template, GROUPS, {"total": "TOTAL"}, priced, "Uncategorized")


class ReadList(unittest.TestCase):
    def test_cells_are_read_and_empty_ones_are_none(self):
        rows = s.read_list(["item_code,brand,status,price", "A, Bosch ,Active,12.5", ",,,", "B,,,"])
        self.assertEqual(rows, [line(brand="Bosch", status="active", price=12.5), line(item_code="B")])

    def test_a_list_that_is_not_clear_is_refused(self):
        for lines in (
            [],
            ["item_code"],
            ["item_code,colour", "A,Red"],
            ["item_code,brand"],
            ["item_code,brand", ",X"],
            ["item_code,brand", "A,X", "A,Y"],
            ["item_code,brand", "A"],
            ["item_code,brand", "A,X,Y"],
            ["item_code,status", "A,maybe"],
            ["item_code,price", "A,0"],
            ["item_code,price", "A,-2"],
            ["item_code,price", "A,nan"],
            ["item_code,price", 'A,"1,250"'],
        ):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                s.read_list(lines)


class Group(unittest.TestCase):
    def test_the_last_level_that_exists_is_used(self):
        self.assertEqual(s.find_group("Hardware > Tools > Pliers", GROUPS), "Pliers")
        self.assertEqual(s.find_group("Hardware > Tools > Tongs", GROUPS), "Tools")
        self.assertIsNone(s.find_group("Garden > Rakes", GROUPS))

    def test_only_the_named_group_is_replaced(self):
        self.assertEqual(plan(line(item_group="Tools > Pliers"), item()), ({"item_group": "Pliers"}, []))
        self.assertEqual(plan(line(item_group="Tools > Pliers"), item(item_group="Tools")), ({}, []))

    def test_a_group_that_is_not_here_is_listed(self):
        write, notes = plan(line(item_group="Garden"), item())
        self.assertEqual((write, len(notes)), ({}, 1))


class Brand(unittest.TestCase):
    def test_a_brand_here_is_found_whatever_its_capitals(self):
        self.assertEqual(plan(line(brand="Total"), item())[0], {"brand": "TOTAL"})
        self.assertEqual(plan(line(brand="Bosch"), item())[0], {"brand": "Bosch"})

    def test_a_brand_somebody_chose_is_kept(self):
        self.assertEqual(plan(line(brand="Total"), item(brand="Ingco")), ({}, []))


class Status(unittest.TestCase):
    def test_active_and_disabled(self):
        self.assertEqual(plan(line(status="active"), item(disabled=1))[0], {"disabled": 0})
        self.assertEqual(plan(line(status="disabled"), item())[0], {"disabled": 1})
        self.assertEqual(plan(line(status="active"), item()), ({}, []))

    def test_a_variant_of_a_disabled_template_stays_disabled(self):
        write, notes = plan(line(status="active"), item(disabled=1), template="disabled")
        self.assertEqual((write, len(notes)), ({}, 1))


class Price(unittest.TestCase):
    def test_a_first_price_is_written(self):
        self.assertEqual(plan(line(price=5.0), item()), ({"price": 5.0}, []))

    def test_a_price_that_is_there_is_kept_and_a_difference_is_listed(self):
        self.assertEqual(plan(line(price=5.0), item(), priced=5.0), ({}, []))
        write, notes = plan(line(price=5.0), item(), priced=6.0)
        self.assertEqual((write, len(notes)), ({}, 1))

    def test_a_template_takes_no_price(self):
        write, notes = plan(line(price=5.0), item(has_variants=1))
        self.assertEqual((write, len(notes)), ({}, 1))


class Options(unittest.TestCase):
    def test_options(self):
        self.assertEqual(s.parse(["site", "l.csv"]), ("site", "l.csv", False, None, "Uncategorized", None))
        self.assertEqual(
            s.parse(["site", "l.csv", "--price-list", "P", "--from-group", "G", "--created-from", "2026-12-22 23:00", "--apply"]),
            ("site", "l.csv", True, "P", "G", datetime(2026, 12, 22, 23, 0)),
        )
        for argv in (["site"], ["site", "l.csv", "--x"], ["site", "l.csv", "--price-list"], ["site", "l.csv", "--created-from", "x"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                s.parse(argv)


if __name__ == "__main__":
    unittest.main()
