"""Tests of the decisions in buying_setup.py. Run: python -m unittest erpnext/buying/test_buying_setup.py"""

import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import buying_setup as bs  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SHOP = "Consolidated Businesses"
BOTH = ["CETECH Ghana", SHOP]
PLAIN = {"company": SHOP, "is_group": 0, "disabled": 0, "is_rejected_warehouse": 0}
ITEM = {"disabled": 0, "is_stock_item": 1}
SHELF = {"company": SHOP, "is_group": 0, "disabled": 0}


def line(item="A", warehouse="Stores - CB", level="10", quantity="24"):
	return {"item_code": item, "warehouse": warehouse, "reorder_level": level, "reorder_qty": quantity}


class TheList(unittest.TestCase):
	def test_levels_and_quantities_are_read(self):
		rows = [line(), line("B", level="", quantity="12"), line("A", "Stores - CETECH", "2.5", "6")]
		self.assertEqual(
			bs.read_levels(rows),
			{("A", "Stores - CB"): (10.0, 24.0), ("B", "Stores - CB"): (0.0, 12.0), ("A", "Stores - CETECH"): (2.5, 6.0)},
		)

	def test_an_empty_line_is_passed_over(self):
		self.assertEqual(list(bs.read_levels([line(), line("", "", "", "")])), [("A", "Stores - CB")])

	def test_one_bad_line_refuses_the_whole_list(self):
		for bad in (
			line("B", quantity="0"),
			line("B", quantity=""),
			line("B", level="-1"),
			line("B", level="ten"),
			line("B", quantity="NaN"),
			line("", quantity="5"),
			line("B", warehouse=""),
			line(),
		):
			with self.subTest(bad=bad), self.assertRaises(SystemExit) as refused:
				bs.read_levels([line(), bad])
			self.assertIn("line 3", str(refused.exception))

	def test_an_empty_list_is_refused(self):
		with self.assertRaises(SystemExit):
			bs.read_levels([])

	def test_a_file_without_the_columns_is_refused(self):
		with tempfile.TemporaryDirectory() as folder:
			path = os.path.join(folder, "levels.csv")
			with open(path, "w", encoding="utf-8", newline="") as handle:
				handle.write("item_code,warehouse,level\nA,Stores - CB,10\n")
			with self.assertRaises(SystemExit) as refused:
				bs.read_levels_file(path)
			self.assertIn("reorder_level, reorder_qty", str(refused.exception))
			with self.assertRaises(SystemExit):
				bs.read_levels_file(os.path.join(folder, "not there.csv"))

	def test_a_warehouse_with_a_comma_in_its_name_is_read_whole(self):
		with tempfile.TemporaryDirectory() as folder:
			path = os.path.join(folder, "levels.csv")
			with open(path, "w", encoding="utf-8", newline="") as handle:
				writer = csv.writer(handle)
				writer.writerows([bs.LEVEL_COLUMNS, ("A", "Goods Received, To Check - CB", 1, 2)])
			self.assertEqual(list(bs.read_levels_file(path)), [("A", "Goods Received, To Check - CB")])

	def test_the_sample_holds_made_up_codes_only_and_is_read(self):
		wanted = bs.read_levels_file(os.path.join(HERE, "reorder_levels.sample.csv"))
		self.assertTrue(wanted)
		self.assertTrue(all(item.startswith("EXAMPLE-") for item, _warehouse in wanted))


class Levels(unittest.TestCase):
	wanted = {("A", "Stores - CB"): (10.0, 24.0), ("B", "Stores - CB"): (5.0, 12.0), ("C", "Stores - CB"): (1.0, 2.0)}
	items = {"A": ITEM, "B": ITEM, "C": ITEM}
	places = {"Stores - CB": SHELF}

	def test_what_is_added_corrected_and_right(self):
		have = {("B", "Stores - CB"): (5.0, 6.0), ("C", "Stores - CB"): (1, 2)}
		self.assertEqual(
			bs.levels_plan(self.wanted, self.items, self.places, have, BOTH),
			([("A", "Stores - CB")], [("B", "Stores - CB")], [("C", "Stores - CB")], []),
		)

	def test_a_second_run_changes_nothing(self):
		add, change, right, problems = bs.levels_plan(self.wanted, self.items, self.places, dict(self.wanted), BOTH)
		self.assertEqual((add, change, len(right), problems), ([], [], 3, []))

	def test_unknown_items_and_warehouses_refuse_the_list_and_are_all_named(self):
		wanted = {**self.wanted, ("NOT-THERE", "Stores - CB"): (1.0, 1.0), ("A", "Nowhere - CB"): (1.0, 1.0)}
		add, change, right, problems = bs.levels_plan(wanted, self.items, self.places, {}, BOTH)
		self.assertEqual((add, change, right), ([], [], []))
		self.assertEqual(problems, ["NOT-THERE: no such Item", "Nowhere - CB: no such warehouse (for A)"])

	def test_goods_and_places_that_cannot_be_re_ordered_are_refused(self):
		for items, places, word in (
			({**self.items, "A": {**ITEM, "disabled": 1}}, self.places, "switched off"),
			({**self.items, "A": {**ITEM, "is_stock_item": 0}}, self.places, "not kept in stock"),
			(self.items, {"Stores - CB": {**SHELF, "is_group": 1}}, "group"),
			(self.items, {"Stores - CB": {**SHELF, "disabled": 1}}, "switched off"),
			(self.items, {"Stores - CB": {**SHELF, "company": "KingSales"}}, "was not named"),
		):
			with self.subTest(word=word):
				problems = bs.levels_plan(self.wanted, items, places, {}, BOTH)[3]
				self.assertTrue(problems and word in problems[0], problems)


class Warehouses(unittest.TestCase):
	def test_the_two_places_and_which_is_rejected(self):
		self.assertEqual(bs.WAREHOUSES, {"Goods Received, To Check": 0, "Damaged on Arrival": 1})

	def test_the_shelf_is_never_one_of_them(self):
		self.assertNotIn("Stores", bs.WAREHOUSES)

	def test_a_right_warehouse_is_used(self):
		self.assertIsNone(bs.warehouse_problem(PLAIN, 0, SHOP))
		self.assertIsNone(bs.warehouse_problem({**PLAIN, "is_rejected_warehouse": 1}, 1, SHOP))

	def test_a_wrong_one_is_listed(self):
		for have, rejected in (
			({**PLAIN, "company": "CETECH Ghana"}, 0),
			({**PLAIN, "is_group": 1}, 0),
			({**PLAIN, "disabled": 1}, 1),
			(PLAIN, 1),
			({**PLAIN, "is_rejected_warehouse": 1}, 0),
		):
			self.assertTrue(bs.warehouse_problem(have, rejected, SHOP), (have, rejected))

	def test_only_the_place_where_goods_wait_carries_the_type_receiving(self):
		self.assertEqual(bs.TYPES, {"Goods Received, To Check": "Receiving"})
		self.assertEqual(bs.RECEIVING, "Receiving")
		self.assertNotIn(bs.DAMAGED, bs.TYPES)
		self.assertTrue(set(bs.TYPES) <= set(bs.WAREHOUSES))
		# ERPNext's own type for goods on the road has a rule of its own, and is never the one given here.
		self.assertNotIn("Transit", bs.TYPES.values())

	def test_a_warehouse_without_a_type_gets_it(self):
		for have in (None, "", "  "):
			self.assertEqual(bs.type_plan(have, bs.RECEIVING), ("Receiving", None), have)

	def test_a_second_run_changes_nothing(self):
		self.assertEqual(bs.type_plan("Receiving", bs.RECEIVING), (None, None))

	def test_a_type_a_person_chose_is_listed_and_never_replaced(self):
		give, left = bs.type_plan("Transit", bs.RECEIVING)
		self.assertIsNone(give)
		self.assertIn("Transit", left)
		self.assertIn("Receiving", left)

	def test_a_warehouse_this_script_gives_no_type_keeps_what_it_has(self):
		for have in (None, "", "Transit", "Receiving"):
			self.assertEqual(bs.type_plan(have, bs.TYPES.get(bs.DAMAGED)), (None, None), have)

	def test_the_type_says_what_it_is_for(self):
		self.assertIn("wait to be counted and checked", bs.RECEIVING_IS)
		self.assertIn("Nothing is sold", bs.RECEIVING_IS)


class Market(unittest.TestCase):
	GOOD = {"supplier_group": bs.MARKET_GROUP, "disabled": 0, "is_internal_supplier": 0, **dict.fromkeys(bs.WITHOUT_ORDER_AND_RECEIPT, 1)}

	def test_both_ticks_are_the_ones_erpnext_reads(self):
		self.assertEqual(
			bs.WITHOUT_ORDER_AND_RECEIPT,
			("allow_purchase_invoice_creation_without_purchase_order", "allow_purchase_invoice_creation_without_purchase_receipt"),
		)

	def test_a_right_supplier_is_left(self):
		self.assertEqual(bs.supplier_plan(self.GOOD), ([], None))

	def test_a_missing_tick_is_set(self):
		field = bs.WITHOUT_ORDER_AND_RECEIPT[1]
		self.assertEqual(bs.supplier_plan({**self.GOOD, field: 0}), ([field], None))
		self.assertEqual(bs.supplier_plan({"supplier_group": bs.MARKET_GROUP}), (list(bs.WITHOUT_ORDER_AND_RECEIPT), None))

	def test_another_persons_supplier_is_never_changed(self):
		for wrong in ({"disabled": 1}, {"is_internal_supplier": 1}, {"supplier_group": "Local"}, {"supplier_group": None}):
			ticks, why = bs.supplier_plan({**self.GOOD, **dict.fromkeys(bs.WITHOUT_ORDER_AND_RECEIPT, 0), **wrong})
			self.assertEqual(ticks, [], wrong)
			self.assertTrue(why, wrong)


class Units(unittest.TestCase):
	def test_the_four_units_and_none_of_erpnexts_own(self):
		self.assertEqual(bs.UNITS, ("Piece", "Pack", "Carton", "Pallet"))
		self.assertFalse({"Nos", "Unit", "Box"} & set(bs.UNITS))

	def test_a_unit_sold_in_fractions_or_switched_off_is_listed(self):
		self.assertIsNone(bs.unit_problem({"enabled": 1, "must_be_whole_number": 1}))
		self.assertIn("fractions", bs.unit_problem({"enabled": 1, "must_be_whole_number": 0}))
		self.assertIn("switched off", bs.unit_problem({"enabled": 0, "must_be_whole_number": 1}))


class TheCheck(unittest.TestCase):
	ours = [(reading, 0, 1, bs.PASSES) for reading in bs.READINGS]

	def test_five_plain_readings(self):
		self.assertEqual(len(bs.READINGS), 5)
		self.assertTrue(all(len(reading) <= 140 and description for reading, description in bs.READINGS.items()))

	def test_ours_is_right_in_any_order(self):
		self.assertIsNone(bs.template_problem(self.ours))
		self.assertIsNone(bs.template_problem(list(reversed(self.ours))))

	def test_yes_passes_in_any_letters_and_nothing_else_does(self):
		for answer, passes in (("Yes", True), ("yes", True), (" YES ", True), ("no", False), ("", False), (None, False), ("y", False)):
			self.assertIs(eval(bs.PASSES, {}, {"reading_value": answer}), passes, answer)  # noqa: S307 - our own rule

	def test_the_rows_ask_for_no_number(self):
		rows = bs.template_rows()
		self.assertEqual([row["specification"] for row in rows], list(bs.READINGS))
		self.assertTrue(all(row["numeric"] == 0 and row["formula_based_criteria"] == 1 for row in rows))
		self.assertIsNone(bs.template_problem([tuple(row.values()) for row in rows]))

	def test_one_a_person_changed_is_listed(self):
		self.assertIn("without The right goods", bs.template_problem(self.ours[1:]))
		self.assertIn("with Weight", bs.template_problem([*self.ours, ("Weight", 1, 0, "")]))
		self.assertTrue(bs.template_problem([(self.ours[0][0], 1, 0, ""), *self.ours[1:]]))
		self.assertTrue(bs.template_problem([(self.ours[0][0], 0, 0, None), *self.ours[1:]]))
		self.assertTrue(bs.template_problem([(self.ours[0][0], 0, 1, "True"), *self.ours[1:]]))

	def test_an_item_gets_the_tick_and_keeps_a_template_of_its_own(self):
		self.assertEqual(
			bs.inspection_change({}), {"inspection_required_before_purchase": 1, "quality_inspection_template": bs.TEMPLATE}
		)
		self.assertEqual(bs.inspection_change({"quality_inspection_template": "Own"}), {"inspection_required_before_purchase": 1})
		self.assertEqual(bs.inspection_change({"inspection_required_before_purchase": 1, "quality_inspection_template": "Own"}), {})


class Options(unittest.TestCase):
	def test_defaults_are_a_dry_run_that_inspects_nothing_and_reads_no_list(self):
		self.assertEqual(bs.parse(["s"]), ("s", False, BOTH, ["reorder", "warehouses", "market", "units", "check"], None, []))

	def test_a_list_and_groups_add_their_steps(self):
		site, apply, companies, steps, levels, groups = bs.parse(
			["s", "--companies", "X, Y", "--reorder-levels", "l.csv", "--inspect-item-groups", "Food, Drinks,Food", "--apply"]
		)
		self.assertEqual((site, apply, companies, levels, groups), ("s", True, ["X", "Y"], "l.csv", ["Food", "Drinks"]))
		self.assertEqual(steps, list(bs.STEPS))

	def test_one_step_alone(self):
		self.assertEqual(bs.parse(["s", "--only", "units"])[3], ["units"])
		self.assertEqual(bs.parse(["s", "--only", "check,warehouses"])[3], ["warehouses", "check"])
		self.assertEqual(bs.parse(["s", "--only", "levels", "--reorder-levels", "l.csv"])[3], ["levels"])

	def test_refused(self):
		for argv in (
			[],
			["s", "t"],
			["s", "--no"],
			["s", "--companies"],
			["s", "--companies", ","],
			["s", "--only", "prices"],
			["s", "--only", "levels"],
			["s", "--only", "inspect"],
			["s", "--reorder-levels"],
		):
			with self.subTest(argv=argv), self.assertRaises(SystemExit):
				bs.parse(argv)


if __name__ == "__main__":
	unittest.main()
