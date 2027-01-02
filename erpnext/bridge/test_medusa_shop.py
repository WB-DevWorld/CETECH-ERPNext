"""Tests of the plain parts of medusa_shop.py. Run: python -m unittest erpnext/bridge/test_medusa_shop.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import medusa_shop as ms

ASKED = ["site", "--connection", "shop", "--channel", "sc_1", "--company", "New  Company", "--sales-channel", "New store"]
ASKED += ["--surface", "new_shop", "--surface-name", "New shop", "--price-list", "New (GHS)"]
CHANNELS = {"sc_1": "New shop", "sc_2": "Old shop"}


def place(**more):
    row = {"name": "New store", "company": "New Company", "word": "new", "problem": "", "channels": ["sc_1"], "delivery_account": ""}
    return {**row, **more}


OLD = place(name="Old store", company="Old Company", word="old", channels=["sc_2"])


class Words(unittest.TestCase):
    def test_what_is_asked_is_read(self):
        site, opts, apply = ms.parse([*ASKED, "--apply"])
        self.assertEqual((site, opts["company"], opts["country"], apply), ("site", "New Company", "Ghana", True))
        self.assertFalse(ms.parse(ASKED)[2])

    def test_what_is_missing_or_wrong_is_refused(self):
        for wrong in (ASKED[1:], ASKED[:-2], [*ASKED, "--aply"], [*ASKED[:-1], "--apply"], [*ASKED, "--channel", "pk_1"], [*ASKED, "--surface", "New-Shop"]):
            with self.subTest(wrong), self.assertRaises(SystemExit):
                ms.parse(wrong)


class Ready(unittest.TestCase):
    def why(self, *locations, channel="sc_1", setting=None):
        return " ".join(ms.not_ready(channel, "New Company", CHANNELS, list(locations), {"sc_1": ["new"]} if setting is None else setting))

    def test_a_shop_of_the_company_alone_is_ready(self):
        self.assertEqual(self.why(place(), OLD), "")

    def test_each_thing_that_is_missing_is_named(self):
        for words, said in (
            (self.why(place(), channel="sc_9"), "no sales channel sc_9"),
            (self.why(OLD), "add-company first"),
            (self.why(place(problem="its warehouse is unknown")), "its warehouse is unknown"),
            (self.why(place(word="")), "no short word"),
            (self.why(place(), place(name="Second")), "2 stock locations"),
            (self.why(place(), setting={}), "does not list new"),
            (self.why(place(channels=[])), "not linked to the sales channel"),
        ):
            with self.subTest(said):
                self.assertIn(said, words)

    def test_a_shop_that_others_sell_in_too_is_refused(self):
        self.assertIn("also sells old", self.why(place(), OLD, setting={"sc_1": ["new", "old"]}))
        self.assertIn("also linked to Old store", self.why(place(), {**OLD, "channels": ["sc_1", "sc_2"]}))


class Lines(unittest.TestCase):
    def test_a_line_is_added_left_or_shown_to_a_person(self):
        wanted = {"sales_surface": "new_shop", "company": "New Company"}
        other = {"sales_surface": "old_shop", "company": "Old Company"}
        for rows, what in (([other], "add"), ([other, dict(wanted)], "right"), ([{**wanted, "company": None}], "differs")):
            with self.subTest(what):
                self.assertEqual(ms.line_plan(rows, wanted, ("sales_surface",))[0], what)


if __name__ == "__main__":
    unittest.main()
