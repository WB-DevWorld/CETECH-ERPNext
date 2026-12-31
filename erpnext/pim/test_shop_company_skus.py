"""Tests of the plain parts of shop_company_skus.py. Run: python -m unittest erpnext/pim/test_shop_company_skus.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import shop_company_skus as scs

CG, CB = "CETECH Ghana", "Consolidated Businesses"


def row(surface, sku, approved="2026-12-31"):
    return {"sales_surface": surface, "sku": sku, "approved": approved}


class Plan(unittest.TestCase):
    def test_the_same_item_gets_one_code_for_each_company_that_sells_it(self):
        counts, give, off = scs.plan([("matlao", CB), ("own", CG)], [row("matlao", "S1"), row("own", "S1")], {"S1": 1}, {})
        self.assertEqual(give, [("S1", CB), ("S1", CG)])
        self.assertEqual([count["give"] for count in counts], [1, 1])
        self.assertFalse(off)

    def test_one_company_in_two_shops_has_one_code(self):
        _counts, give, _off = scs.plan([("matlao", CB), ("own", CB)], [row("matlao", "S1"), row("own", "S1")], {"S1": 1}, {})
        self.assertEqual(give, [("S1", CB)])

    def test_a_code_that_is_there_or_switched_off_is_left(self):
        counts, give, off = scs.plan([("own", CG)], [row("own", "S1"), row("own", "S2")], {"S1": 1, "S2": 1}, {("S1", CG): True, ("S2", CG): False})
        self.assertEqual((give, off), ([], {("S2", CG)}))
        self.assertEqual((counts[0]["have"], counts[0]["off"]), (1, 1))

    def test_nothing_for_a_listing_never_approved_or_a_version_switched_off(self):
        counts, give, _off = scs.plan([("own", CG)], [row("own", "S1", None), row("own", "S2")], {"S1": 1, "S2": 0}, {})
        self.assertEqual(give, [])
        self.assertEqual((counts[0]["waiting"], counts[0]["unknown"]), (1, 1))

    def test_packs_and_languages_of_one_version_are_one_and_one_approval_is_enough(self):
        counts, give, _off = scs.plan([("own", CG)], [row("own", "S1", None), row("own", "S1")], {"S1": 1}, {})
        self.assertEqual((give, counts[0]["listed"]), ([("S1", CG)], 1))

    def test_each_pack_of_what_a_company_sells_is_counted_once_and_not_where_it_stopped(self):
        packs = scs.packs_to_give(
            [("S1", CG), ("S1", CG), ("S1", CB), ("S2", CG)],
            {"S1": ["BOX", "CARTON"], "S2": ["BAG"]},
            {("BOX", CG)},
            {("S1", CG): True, ("S2", CG): False},
        )
        self.assertEqual(packs, [("CARTON", CG), ("BOX", CB), ("CARTON", CB)])

    def test_options(self):
        self.assertEqual(scs.parse(["s"]), ("s", None, False))
        self.assertEqual(scs.parse(["s", "--store", "w", "--apply"]), ("s", "w", True))
        for wrong in ([], ["s", "--store"], ["s", "--what"]):
            with self.assertRaises(SystemExit):
                scs.parse(wrong)


if __name__ == "__main__":
    unittest.main()
