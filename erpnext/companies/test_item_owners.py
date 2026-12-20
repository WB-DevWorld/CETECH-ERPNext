"""Tests of the plain parts of item_owners.py. Run: python -m unittest erpnext/companies/test_item_owners.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import item_owners as io

CG, CB, KS = "CETECH Ghana", "Consolidated Businesses", "KingSales"
WAREHOUSES = {CG: "Stores - CETECH", CB: "Stores - CB", KS: "Stores - KINGSALES"}
SUPPLIERS = {CG: "CETECH Ghana", KS: "KingSales", CB: None}


def plan(owner_now, rows):
    return io.plan_item("CT-1", owner_now, rows, CG, CB, WAREHOUSES, SUPPLIERS)


class Plan(unittest.TestCase):
    def test_an_item_with_no_owner_becomes_cetech_ghana_s_with_both_rows(self):
        owner, changes, notes = plan(None, {})
        self.assertEqual(owner, CG)
        self.assertEqual(
            changes,
            {CG: {"default_warehouse": "Stores - CETECH"}, CB: {"default_warehouse": "Stores - CB", "default_supplier": "CETECH Ghana"}},
        )
        self.assertEqual(notes, [])

    def test_an_owner_already_set_is_kept_and_its_rows_used(self):
        owner, changes, _ = plan(KS, {})
        self.assertIsNone(owner)
        self.assertEqual(set(changes), {KS, CB})
        self.assertEqual(changes[CB]["default_supplier"], "KingSales")

    def test_filled_boxes_are_never_overwritten_and_a_right_item_needs_nothing(self):
        rows = {
            CG: {"default_warehouse": "Shelf - CETECH"},
            CB: {"default_warehouse": "Front - CB", "default_supplier": "Someone"},
        }
        self.assertEqual(plan(CG, rows), (None, {}, []))

    def test_only_empty_boxes_are_completed(self):
        rows = {CG: {"default_warehouse": "Shelf - CETECH"}, CB: {"default_warehouse": None, "default_supplier": "Someone"}}
        self.assertEqual(plan(CG, rows)[1], {CB: {"default_warehouse": "Stores - CB"}})

    def test_the_shop_s_own_items_get_no_supplier_row(self):
        owner, changes, _ = plan(CB, {})
        self.assertEqual(changes, {CB: {"default_warehouse": "Stores - CB"}})

    def test_a_missing_warehouse_or_supplier_is_listed_not_invented(self):
        owner, changes, notes = io.plan_item("CT-1", KS, {}, CG, CB, {CB: "Stores - CB"}, {})
        self.assertEqual(changes, {KS: {}, CB: {"default_warehouse": "Stores - CB"}})
        self.assertEqual(sorted(notes), ["Consolidated Businesses: no supplier to give", "KingSales: no warehouse to give"])

    def test_options(self):
        self.assertEqual(io.parse(["s"]), ("s", False, CG, CB, None, None))
        self.assertEqual(
            io.parse(["s", "--owner", KS, "--only", "B,A", "--apply"]), ("s", True, KS, CB, ["A", "B"], None)
        )
        with self.assertRaises(SystemExit):
            io.parse(["s", "--owner"])


if __name__ == "__main__":
    unittest.main()
