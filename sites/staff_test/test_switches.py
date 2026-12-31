"""The decisions of switches.py, without a bench: python3 -m unittest sites/staff_test/test_switches.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from switches import differences, host, reasons_to_refuse, same_rows  # noqa: E402


class TestSwitches(unittest.TestCase):
	def test_a_live_shop_stops_everything(self):
		addresses = [("Connection a", "https://staging.example.com/"), ("Connection b", "https://example.com/gh")]
		found = reasons_to_refuse(["staging.example.com"], addresses, False, [])
		self.assertEqual(len(found), 1)
		self.assertIn("Connection b leads to example.com", found[0])

	def test_a_host_that_only_begins_or_ends_like_the_test_shop_is_refused(self):
		for address in ("https://staging.example.com.evil.net", "https://notstaging.example.com"):
			self.assertTrue(reasons_to_refuse(["staging.example.com"], [("x", address)], False, []))

	def test_mail_and_a_live_payment_key_stop_it(self):
		self.assertEqual(len(reasons_to_refuse(["a.test"], [], True, [("c", "sk_live_1"), ("d", "sk_test_1"), ("e", "")])), 2)

	def test_a_test_site_passes(self):
		self.assertEqual(reasons_to_refuse(["https://a.test/"], [("c", "a.test")], False, []), [])

	def test_host(self):
		self.assertEqual(host("https://A.test:8443/x"), "a.test")
		self.assertEqual(host(None), "")

	def test_only_real_differences_count(self):
		now = {"a": 1, "b": None, "c": 2.0, "d": 0}
		self.assertEqual(differences(now, {"a": "1", "b": "", "c": 2, "d": False}), {})
		self.assertEqual(differences(now, {"d": 1}), {"d": (0, 1)})

	def test_rows(self):
		self.assertTrue(same_rows([{"warehouse": "S", "idx": 1}], [{"warehouse": "S"}]))
		self.assertFalse(same_rows([], [{"warehouse": "S"}]))


if __name__ == "__main__":
	unittest.main()
