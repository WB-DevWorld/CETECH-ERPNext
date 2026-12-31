import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import riders  # noqa: E402


class TestRiders(unittest.TestCase):
	def test_only_a_site_that_says_it_is_for_tests(self):
		self.assertTrue(riders.is_a_test_site({riders.MARK: 1}))
		self.assertTrue(riders.is_a_test_site({riders.MARK: "1"}))
		for conf in (None, {}, {riders.MARK: 0}, {riders.MARK: "no"}, {"allow_tests": 1}):
			self.assertFalse(riders.is_a_test_site(conf))

	def test_the_bus_is_added_once_at_the_end(self):
		self.assertEqual(riders.with_the_bus("Yango\nBolt\nUber"), "Yango\nBolt\nUber\nBus station")
		self.assertEqual(riders.with_the_bus(None), "Bus station")
		kept = "bus station\nYango"
		self.assertEqual(riders.with_the_bus(kept), kept)
		self.assertEqual(riders.with_the_bus(riders.with_the_bus("Yango")), "Yango\nBus station")


if __name__ == "__main__":
	unittest.main()
