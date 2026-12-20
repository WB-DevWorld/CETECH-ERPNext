"""Tests of the plain parts of company_tax.py. Run: python -m unittest erpnext/tax/test_company_tax.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import company_tax as ct

ACCOUNTS = [
    ("Output VAT Payable - CB", 15.0),
    ("Output NHIL Payable - CB", 2.5),
    ("Output GETFund Payable - CB", 2.5),
]
EXC = "Exclusive - Ghana Standard Sales 2026 - CB"
INC = "Inclusive - Ghana Standard Sales 2026 - CB"


def templates(exc_disabled, exc_default, inc_disabled):
    return {
        "exclusive": {"name": EXC, "disabled": exc_disabled, "is_default": exc_default},
        "inclusive": {"name": INC, "disabled": inc_disabled},
    }


class Rows(unittest.TestCase):
    def test_three_taxes_on_the_net_total(self):
        rows = ct.tax_rows(ACCOUNTS, included=True)
        self.assertEqual([r["rate"] for r in rows], [15.0, 2.5, 2.5])
        self.assertTrue(
            all(
                r["charge_type"] == "On Net Total" and r["included_in_print_rate"] == 1
                for r in rows
            )
        )
        self.assertEqual(rows[0]["description"], "Output VAT Payable")

    def test_rows_differ_ignores_order_and_spots_a_missing_tax(self):
        want = ct.tax_rows(ACCOUNTS, included=False)
        self.assertFalse(ct.rows_differ(list(reversed(want)), want))
        self.assertTrue(ct.rows_differ(want[:1], want))
        self.assertTrue(ct.rows_differ(ct.tax_rows(ACCOUNTS, included=True), want))


class Switch(unittest.TestCase):
    def test_off_empties_the_till_before_disabling_its_template(self):
        plan = ct.switch_plan("off", templates(0, 1, 0), {"Till 1": INC, "Till 2": ""})
        self.assertEqual(plan[0], ("POS Profile", "Till 1", "taxes_and_charges", ""))
        self.assertEqual(
            plan[1:],
            [
                (ct.SALES_TEMPLATE, EXC, "is_default", 0),
                (ct.SALES_TEMPLATE, EXC, "disabled", 1),
                (ct.SALES_TEMPLATE, INC, "disabled", 1),
            ],
        )

    def test_on_enables_templates_before_a_till_names_one(self):
        plan = ct.switch_plan("on", templates(1, 0, 1), {"Till 1": ""})
        self.assertEqual(plan[-1], ("POS Profile", "Till 1", "taxes_and_charges", INC))
        self.assertLess(
            plan.index((ct.SALES_TEMPLATE, INC, "disabled", 0)), len(plan) - 1
        )

    def test_a_second_run_changes_nothing(self):
        self.assertEqual(ct.switch_plan("off", templates(1, 0, 1), {"Till 1": ""}), [])
        self.assertEqual(ct.switch_plan("on", templates(0, 1, 0), {"Till 1": INC}), [])

    def test_off_leaves_a_till_with_another_template(self):
        plan = ct.switch_plan(
            "off",
            templates(0, 1, 0),
            {"Export till": "Zero-rated - Ghana Sales 2026 - CB"},
        )
        self.assertNotIn("POS Profile", [p[0] for p in plan])


class PurchaseRows(unittest.TestCase):
    def test_input_taxes_on_net_total_added(self):
        import company_tax as ct

        rows = ct.purchase_rows([("Input VAT Recoverable - CB", 15.0), ("Input NHIL Recoverable - CB", 2.5)])
        self.assertEqual([r["rate"] for r in rows], [15.0, 2.5])
        for r in rows:
            self.assertEqual((r["charge_type"], r["category"], r["add_deduct_tax"]), ("On Net Total", "Total", "Add"))
        self.assertEqual(rows[0]["description"], "Input VAT Recoverable")
        self.assertEqual(sum(r for _, r in ct.INPUT_TAXES), sum(r for _, r in ct.OUTPUT_TAXES))


if __name__ == "__main__":
    unittest.main()
