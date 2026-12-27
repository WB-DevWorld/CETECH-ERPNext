"""Which pages are asked, in what order, and when it stops. No shop is asked."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fill_page_store as program

SHOP = "https://shop.example/gh/"


def run(answer, pages=60, minutes=60):
	clock = [0]

	def sleep(seconds):
		clock[0] += seconds

	return program.fill([f"{SHOP}{n}/" for n in range(pages)], SHOP, 1, minutes, 5, ask=answer, sleep=sleep, now=lambda: clock[0], say=lambda line: None)


class FillTest(unittest.TestCase):
	def test_only_the_shops_own_pages_once_and_the_front_page_first(self):
		pages = program.in_order(SHOP, [SHOP + "buy/a/"], [SHOP + "buy/a/", SHOP + "cart/", SHOP + "my-account/", SHOP + "?s=x", "https://other.example/gh/b/", SHOP + "buy/cart-wheel/"])
		self.assertEqual(pages, [SHOP, SHOP + "buy/a/", SHOP + "buy/cart-wheel/"])

	def test_a_sitemap_of_sitemaps_is_followed(self):
		answers = {"index": f"<loc>{SHOP}p.xml</loc><loc>https://other.example/q.xml</loc>", SHOP + "p.xml": f"<loc>{SHOP}buy/a/</loc>\n<loc> {SHOP}buy/b/ </loc>"}
		self.assertEqual(program.from_the_sitemap(SHOP, "index", ask=lambda address: (200, 0, answers[address])), [SHOP + "buy/a/", SHOP + "buy/b/"])

	def test_it_goes_to_the_end_and_a_missing_page_is_no_reason_to_stop(self):
		self.assertEqual(run(lambda address: (404 if address.endswith("3/") else 200, 1, "")), (60, "all pages were asked"))

	def test_it_stops_when_the_front_page_is_slow_when_it_is_refused_and_when_time_is_over(self):
		self.assertEqual(run(lambda address: (200, 9 if address == SHOP else 1, ""))[0], 20)
		self.assertEqual(run(lambda address: (429, 1, ""))[0], 3)
		self.assertLess(run(lambda address: (200, 1, ""), minutes=0.5)[0], 60)


if __name__ == "__main__":
	unittest.main()
