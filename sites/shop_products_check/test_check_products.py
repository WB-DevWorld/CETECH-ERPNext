"""The rules of check_products.py, without a site: which rows a visitor can buy, and what stops an order."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_products as check

HEAD = ["ID", "Type", "SKU", "Name", "Published", "Regular price", "In stock?", "Parent"]


def item(**changes):
    return SimpleNamespace(**{"disabled": 0, "has_variants": 0, "is_sales_item": 1, **changes})


class TestBuyable(unittest.TestCase):
    def rows(self, *lines):
        return [dict(zip(HEAD, line, strict=True)) for line in lines]

    def test_a_visitor_buys_what_is_published_priced_and_in_stock(self):
        rows = self.rows(
            ["1", "simple", "A", "", "1", "5", "1", ""],
            ["2", "simple, virtual", "B", "", "1", "5", "backorder", ""],
            ["3", "simple", "C", "", "0", "5", "1", ""],
            ["4", "simple", "D", "", "1", "", "1", ""],
            ["5", "simple", "E", "", "1", "5", "0", ""],
        )
        self.assertEqual([sku for _row, sku in check.buyable(rows)], ["A", "B"])

    def test_a_choice_needs_its_product_and_carries_its_sku_when_it_has_none(self):
        rows = self.rows(
            ["1", "variable", "P", "", "1", "", "1", ""],
            ["2", "variation", "P-RED", "", "1", "5", "1", "id:1"],
            ["3", "variation", "", "", "1", "5", "1", "P"],
            ["4", "variable", "Q", "", "0", "", "1", ""],
            ["5", "variation", "Q-RED", "", "1", "5", "1", "Q"],
            ["6", "variation", "LOST", "", "1", "5", "1", "id:99"],
        )
        self.assertEqual([sku for _row, sku in check.buyable(rows)], ["P-RED", "P"])


class TestJudge(unittest.TestCase):
    def test_each_reason(self):
        self.assertEqual(check.judge("", None, False), check.NO_SKU)
        self.assertEqual(check.judge("A", None, False), check.NO_ITEM)
        self.assertEqual(check.judge("A", item(), False), check.FINE)
        self.assertEqual(check.judge("A", item(), True), check.ANOTHER)
        self.assertEqual(check.judge("A", item(disabled=1), False), check.SWITCHED_OFF)
        self.assertEqual(check.judge("A", item(has_variants=1), False), check.TEMPLATE)
        self.assertEqual(check.judge("A", item(is_sales_item=0), False), check.NOT_SOLD)


class TestExport(unittest.TestCase):
    def test_a_file_that_is_not_the_export_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "export.csv"
            with path.open("w", encoding="utf-8-sig", newline="") as f:
                csv.writer(f).writerows([["ID", "SKU"], ["1", "A"]])
            with self.assertRaises(SystemExit):
                check.read_export(path)


if __name__ == "__main__":
    unittest.main()
