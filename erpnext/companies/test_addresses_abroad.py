"""Tests of the decisions in addresses_abroad.py. Run: python -m unittest erpnext/companies/test_addresses_abroad.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import addresses_abroad as aa  # noqa: E402

# As ERPNext 16.60 ships them.
UNITED_STATES = """{{ address_line1 }}<br>
{% if address_line2 %}{{ address_line2 }}<br>{% endif -%}
{{ city }}, {% if state %}{{ state }}{% endif -%}{% if pincode %} {{ pincode }}{% endif -%}<br>
{% if country != "United States" %}{{ country }}{% endif -%}
"""
GERMANY = "{{ address_line1 }}<br>\n{{ pincode }} {{ city | upper }}<br>\n{{ country | upper }}\n"


class WhatIsLeftOut(unittest.TestCase):
	def test_an_address_without_its_country_and_phone(self):
		self.assertEqual(aa.left_out("1 Sample Street<br>Sampletown", "United States"), ["the country", "the phone"])

	def test_a_country_in_capitals_counts(self):
		self.assertEqual(aa.left_out("10001 SAMPLETOWN<br>GERMANY", "Germany"), ["the phone"])

	def test_a_whole_address_lacks_nothing(self):
		self.assertEqual(aa.left_out(f"Sampletown<br>Ghana<br>Phone: {aa.PHONE}", "Ghana"), [])


class TheTemplateWithBoth(unittest.TestCase):
	def test_the_country_is_no_longer_left_out_at_home(self):
		text = aa.completed(UNITED_STATES, ["the country", "the phone"])
		self.assertNotIn("country !=", text)
		self.assertIn("{{ country }}", text)
		self.assertTrue(text.endswith(aa.WITH_PHONE))
		self.assertIn("{% if state %}{{ state }}{% endif -%}", text)

	def test_only_what_is_missing_is_added(self):
		self.assertEqual(aa.completed(GERMANY, ["the phone"]), GERMANY.rstrip() + "\n" + aa.WITH_PHONE)
		self.assertEqual(aa.completed(GERMANY, []), GERMANY)

	def test_blanks_and_line_ends_make_no_other_text(self):
		self.assertTrue(aa.same(GERMANY, GERMANY.replace("\n", "\r\n") + "  "))
		self.assertFalse(aa.same(GERMANY, GERMANY + "{{ phone }}"))


class TheCommand(unittest.TestCase):
	def test_a_dry_run_is_the_default(self):
		self.assertEqual(aa.parse(["a.site"]), ("a.site", False, False))
		self.assertEqual(aa.parse(["a.site", "--take-back", "--apply"]), ("a.site", True, True))

	def test_a_slip_is_refused(self):
		for argv in ([], ["a", "b"], ["a.site", "--aply"]):
			with self.assertRaises(SystemExit):
				aa.parse(argv)


if __name__ == "__main__":
	unittest.main()
