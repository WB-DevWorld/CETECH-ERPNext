"""The sample products' content file and command line, checked without a site. Run: python -m unittest test_load_samples.py"""

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load_samples import chosen, cost_of, in_words, parse, problems_of  # noqa: E402

GOOD = {
	"products": [
		{
			"family": "hand_tools",
			"title": "SAMPLE Hammer",
			"short": "A hammer.",
			"long": "A sample hammer.",
			"features": ["Heavy"],
			"category": "Hammers",
			"google_category": "3101",
			"picture": "https://example.com/hammer.jpg",
			"details": {"material": ["steel"]},
			"versions": [
				{"item": "SAMPLE-HAMMER-1", "price": 65, "values": {"model_size": "16 oz"}},
				{"item": "SAMPLE-HAMMER-2", "price": 78, "values": {"model_size": "20 oz"}},
			],
		}
	]
}


def changed(change):
	content = copy.deepcopy(GOOD)
	change(content["products"][0])
	return problems_of(content)


WRONG = [
	(lambda p: p.update(title="Hammer"), "must start with SAMPLE"),
	(lambda p: p["versions"][0].update(item="HAMMER"), "does not start with SAMPLE-"),
	(lambda p: p["versions"][1].update(item="SAMPLE-HAMMER-1"), "is there twice"),
	(lambda p: p["versions"][1].update(values={"model_size": "16 oz"}), "two versions are the same"),
	(lambda p: p["versions"][0].update(price=0), "has no price"),
	(lambda p: p.update(picture="http://example.com/a.jpg"), "https"),
	(lambda p: p.update(versions=[]), "no versions"),
	(lambda p: p.update(long=""), "long is empty"),
]


class Words(unittest.TestCase):
	def test_a_plain_text_gets_words_and_never_a_code(self):
		choices = {"6_months": "6 months", "steel": "Steel", "rubber": "Rubber"}
		self.assertEqual(in_words("6_months", choices), "6 months")
		self.assertEqual(in_words(["steel", "rubber"], choices), "Steel, Rubber")
		self.assertEqual(in_words("half a year", choices), "half a year")
		self.assertEqual(in_words(["steel"], {}), ["steel"])
		self.assertEqual(in_words(5, choices), 5)


class ContentFile(unittest.TestCase):
	def test_a_right_file_has_no_problems(self):
		self.assertEqual(problems_of(GOOD), [])

	def test_an_empty_file_is_refused(self):
		self.assertEqual(problems_of({"products": []}), ["no products"])

	def test_what_is_wrong_is_said(self):
		for change, words in WRONG:
			with self.subTest(words):
				self.assertTrue(any(words in problem for problem in changed(change)))


class CommandLine(unittest.TestCase):
	def test_a_family_is_asked_for_by_its_code(self):
		self.assertEqual([p["family"] for p in chosen(GOOD, "hand_tools")], ["hand_tools"])
		with self.assertRaisesRegex(SystemExit, "not in the content file"):
			chosen(GOOD, "hand_tools,paint")

	def test_each_word_says_what_it_needs(self):
		word, site, apply, opts = parse(["state", "a.site", "--content", "x.json"])
		self.assertEqual((word, site, apply, opts["--pieces"]), ("state", "a.site", False, "20"))
		for word in ("load", "send", "go"):
			with self.subTest(word), self.assertRaises(SystemExit):
				parse([word, "a.site", "--content", "x.json"])

	def test_a_sample_may_say_its_own_cost(self):
		self.assertEqual([cost_of({"price": 100}), cost_of({"price": 100, "cost": 54}), cost_of({})], [64, 54, 12.8])


if __name__ == "__main__":
	unittest.main()
