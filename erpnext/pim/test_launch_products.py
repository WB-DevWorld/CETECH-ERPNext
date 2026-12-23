import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import launch_products as lp  # noqa: E402

CONTENT = {
	"attribute_group": ["facts", "Facts"],
	"attributes": [
		{"code": "width", "name": "Width", "type": "Measurement", "units": ["Inch"], "options": []},
		{"code": "base", "name": "Base", "type": "Select", "units": [], "options": [["b22", "B22 (pin)"]]},
		{"code": "spare", "name": "Spare", "type": "Text", "units": [], "options": []},
	],
	"families": [
		{"code": "brushes", "name": "Brushes", "attributes": [{"attribute": "width", "required": 1}]},
		{"code": "bulbs", "name": "Bulbs", "attributes": [{"attribute": "base", "required": 1}, {"attribute": "spare", "required": 0}]},
	],
	"categories": [
		{"code": "brush", "name": "Brush", "parent": "tools", "is_group": 0},
		{"code": "tools", "name": "Tools", "parent": None, "is_group": 1},
		{"code": "light", "name": "Light", "parent": None, "is_group": 0},
	],
	"products": [
		{
			"item": "A1", "name": "Brush", "title": "Brush", "family": "brushes", "category": "brush", "offer": "1 piece",
			"short_description": "A brush.", "long_description": "<p>A brush.</p>", "details": {"width": {"value": 1.5, "unit": "Inch"}},
			"pictures": ["https://example.com/a%C2%BD.jpg"], "verdict": "ready",
		},
		{
			"item": "B2", "name": "Bulb", "title": "Bulb", "family": "bulbs", "category": "light", "offer": "1 piece",
			"short_description": "A bulb.", "long_description": "<p>A bulb.</p>", "details": {}, "pictures": [], "verdict": "answer",
		},
	],
}


class TestContent(unittest.TestCase):
	def setUp(self):
		self.content = copy.deepcopy(CONTENT)

	def test_good_file(self):
		self.assertEqual(lp.check_content(self.content), [])

	def test_each_mistake_is_named(self):
		brush, bulb = self.content["products"]
		brush["title"] = " "
		brush["pictures"] = ["http://example.com/a.jpg", "https://example.com/½.jpg"]
		brush["details"]["base"] = "B22 (pin)"
		bulb["details"]["base"] = "E27"
		bulb["category"] = "tools"
		self.content["products"].append(dict(bulb, family="none"))
		text = "\n".join(lp.check_content(self.content))
		for part in ("title is empty", "http://example.com", "½.jpg", "base is not a detail of brushes", "'E27' is not a choice", "tools is a group", "B2 is in the file twice", "no family none"):
			self.assertIn(part, text)

	def test_brands_once(self):
		rows = [{"brand": "Max"}, {"brand": "MAX"}, {"brand": None}, {}, {"brand": "Cica"}]
		self.assertEqual(lp.brands(rows), ["Max", "Cica"])

	def test_wrong_unit(self):
		self.content["products"][0]["details"]["width"]["unit"] = "Yard"
		self.assertIn("'Yard' is not a unit of width", lp.check_content(self.content)[0])


class TestChoice(unittest.TestCase):
	def test_all_takes_only_ready_ones(self):
		self.assertEqual([p["item"] for p in lp.choose(CONTENT, "all")], ["A1"])

	def test_named_ones_whatever_their_verdict(self):
		self.assertEqual([p["item"] for p in lp.choose(CONTENT, "B2, A1")], ["A1", "B2"])

	def test_unknown_code_refuses_everything(self):
		with self.assertRaises(SystemExit) as stop:
			lp.choose(CONTENT, "A1,C3")
		self.assertIn("C3", str(stop.exception))

	def test_only_what_the_products_need_parents_first(self):
		families, attributes, categories = lp.needed(CONTENT, [CONTENT["products"][0]])
		self.assertEqual([f["code"] for f in families], ["brushes"])
		self.assertEqual([a["code"] for a in attributes], ["width"])
		self.assertEqual([c["code"] for c in categories], ["tools", "brush"])


class TestValues(unittest.TestCase):
	def test_rows(self):
		attributes = {a["code"]: a for a in CONTENT["attributes"]}
		self.assertEqual(
			lp.value_row("width", {"value": 2, "unit": "Inch"}, attributes),
			{"attribute": "width", "measurement_value": 2.0, "measurement_uom": "Inch"},
		)
		self.assertEqual(lp.value_row("base", "B22 (pin)", attributes)["value_option"], "base-b22")
		self.assertEqual(lp.value_row("spare", "x", attributes)["value_text"], "x")


class TestOptions(unittest.TestCase):
	def test_dry_run_unless_apply(self):
		site, apply, send, opts = lp.parse(["s", "--content", "f.json", "--only", "A1"])
		self.assertEqual((site, apply, send, opts["--surface"], opts["--prices"]), ("s", False, False, "", "Standard Selling"))

	def test_needs_a_choice(self):
		with self.assertRaises(SystemExit):
			lp.parse(["s", "--content", "f.json"])


if __name__ == "__main__":
	unittest.main()
