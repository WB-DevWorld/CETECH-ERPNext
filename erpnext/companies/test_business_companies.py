"""Tests of the decisions in business_companies.py. Run: python -m unittest erpnext/companies/test_business_companies.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import business_companies as bc  # noqa: E402


class CompanyPlan(unittest.TestCase):
	def test_fresh_site_makes_all_seven(self):
		make, right, differs = bc.company_plan(list(bc.BUSINESSES), {"Consolidated Businesses": "CB", "CETECH Ghana": "CG"})
		self.assertEqual(make, list(bc.BUSINESSES))
		self.assertEqual((right, differs), ([], []))

	def test_second_run_changes_nothing(self):
		existing = dict(bc.BUSINESSES)
		make, right, differs = bc.company_plan(list(bc.BUSINESSES), existing)
		self.assertEqual((make, differs), ([], []))
		self.assertEqual(len(right), 7)

	def test_other_abbreviation_is_left_for_a_person(self):
		make, right, differs = bc.company_plan([("KingSales", "KINGSALES")], {"KingSales": "KSL"})
		self.assertEqual((make, right), ([], []))
		self.assertIn("KSL", differs[0][1])

	def test_abbreviation_taken_by_another_company(self):
		make, _, differs = bc.company_plan([("Fullfix", "CB")], {"Consolidated Businesses": "CB"})
		self.assertEqual(make, [])
		self.assertIn("Consolidated Businesses", differs[0][1])

	def test_two_new_companies_cannot_share_an_abbreviation(self):
		make, _, differs = bc.company_plan([("A", "X"), ("B", "x")], {})
		self.assertEqual(make, [("A", "X")])
		self.assertEqual(differs[0][0], "B")

	def test_none_links_only_the_companies_that_exist(self):
		site, _, _, wanted, _, also, _, _ = bc.parse(["s", "--businesses", "none"])
		self.assertEqual((site, wanted, also), ("s", [], ["CETECH Ghana"]))

	def test_an_empty_list_of_businesses_is_refused(self):
		with self.assertRaises(SystemExit):
			bc.parse(["s", "--businesses", ""])

	def test_abbreviations_are_unique(self):
		self.assertEqual(len({a for _, a in bc.BUSINESSES}), len(bc.BUSINESSES))

	def test_dummy_tins_one_per_business_unique(self):
		self.assertEqual(set(bc.DUMMY_TINS), {n for n, _ in bc.BUSINESSES})
		self.assertEqual(len(set(bc.DUMMY_TINS.values())), 7)
		for tin in bc.DUMMY_TINS.values():
			self.assertRegex(tin, r"^C\d{10}$")

	def test_franks_abbreviations(self):
		self.assertEqual(
			[a for _, a in bc.BUSINESSES],
			["KINGSALES", "FLAIROC", "MATSUP", "MAJESTIC", "DESIGNJ", "FULLFIX", "COSMIC"],
		)


class OwnDefault(unittest.TestCase):
	def test_the_same_as_at_the_shop(self):
		self.assertEqual(bc.own_default(["Access Bank", "MTN Mobile Money"], "MTN Mobile Money"), "MTN Mobile Money")

	def test_never_one_that_somebody_else_holds(self):
		names = ["Mobile Money held by CETECH Ghana", "Access Bank"]
		self.assertEqual(bc.own_default(names, "Mobile Money held by CETECH Ghana"), "Access Bank")
		self.assertEqual(bc.own_default(["Cash held by riders", "Cash"], None), "Cash")

	def test_none_left_is_for_a_person(self):
		self.assertIsNone(bc.own_default(["Cash held by riders"], "Cash"))


class Rows(unittest.TestCase):
	def test_missing_rows_keep_order(self):
		self.assertEqual(bc.missing_rows(["B"], ["A", "B", "C"]), ["A", "C"])
		self.assertEqual(bc.missing_rows(["A", "B"], ["A", "B"]), [])


class Parse(unittest.TestCase):
	def test_defaults(self):
		site, apply, shop, wanted, chart, also, adopt, tax_ids = bc.parse(["s"])
		self.assertFalse(adopt)
		self.assertTrue(tax_ids)
		self.assertEqual((site, apply, shop, chart), ("s", False, "Consolidated Businesses", "existing"))
		self.assertEqual(also, ["CETECH Ghana"])
		self.assertEqual(wanted, list(bc.BUSINESSES))

	def test_businesses_option(self):
		_, apply, _, wanted, chart, also, adopt, _ = bc.parse(["s", "--businesses", "KingSales=KS, Fullfix=FX", "--chart", "standard", "--apply", "--also", "", "--adopt"])
		self.assertTrue(adopt)
		self.assertEqual(also, [])
		self.assertEqual(wanted, [("KingSales", "KS"), ("Fullfix", "FX")])
		self.assertTrue(apply)
		self.assertEqual(chart, "standard")

	def test_no_tax_id(self):
		self.assertFalse(bc.parse(["s", "--no-tax-id"])[-1])

	def test_refusals(self):
		for argv in (["s", "--businesses", "KingSales"], ["s", "--chart", "x"], ["s", "--bad"], [], ["s", "--shop", "KingSales"], ["s", "--shop", "CETECH Ghana"]):
			with self.assertRaises(SystemExit):
				bc.parse(argv)


if __name__ == "__main__":
	unittest.main()
