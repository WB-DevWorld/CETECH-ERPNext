"""Ask a shop's pages one at a time, so that its page store is full before customers come.

After a shop's page store was emptied, the first visitor of each page waits until it is built again. This
program is that first visitor: a list of important addresses first, then the shop's own sitemap. One page at
a time, with a pause, and it stops when the shop gets slow. It only reads (GET, no cookies, no key), and it
asks no basket, checkout or account page.

    python3 fill_page_store.py https://shop.example/gh/ --first first.txt --minutes 60

Nothing is asked of a live shop without its owner's yes, and never while another team works there.

Copyright (c) 2026, CETECH Ghana. License: MIT.
"""

import argparse
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

LEFT_OUT = re.compile(r"/(cart|basket|checkout|my-account|wp-admin|wp-json|wp-login\.php)(/|$)|\?")
A_BROWSER = "Mozilla/5.0 (X11; Linux x86_64) CETECH-Page-Filler/1.0"


def ask(address, wait=40):
	"""(state, seconds, text). State 0 when nothing came."""
	started = time.monotonic()
	try:
		request = urllib.request.Request(address, headers={"User-Agent": A_BROWSER, "Accept": "text/html,application/xml"})
		with urllib.request.urlopen(request, timeout=wait) as answer:
			text = answer.read().decode("utf-8", "replace")
			return answer.status, time.monotonic() - started, text
	except urllib.error.HTTPError as error:
		return error.code, time.monotonic() - started, ""
	except (urllib.error.URLError, TimeoutError, OSError):
		return 0, time.monotonic() - started, ""


def belongs(address, shop):
	"""An address under the shop's own, that is a page anybody may read."""
	return address.startswith(shop) and not LEFT_OUT.search(address[len(shop) - 1:])


def in_a_sitemap(text):
	return [address.strip().replace("&amp;", "&") for address in re.findall(r"<loc>\s*([^<]+)</loc>", text)]


def from_the_sitemap(shop, sitemap, ask=ask, rest=lambda: None):
	"""Every page the sitemap names, in its order; a sitemap of sitemaps is followed one step."""
	_, _, text = ask(sitemap)
	pages = []
	for address in in_a_sitemap(text):
		if address.split("?")[0].endswith(".xml"):
			if address.startswith(shop):
				rest()
				pages += in_a_sitemap(ask(address)[2])
		else:
			pages.append(address)
	return pages


def in_order(shop, first, others):
	"""The shop's front page, the important ones, the rest; each once, none that may not be asked."""
	return [address for address in dict.fromkeys([shop, *first, *others]) if belongs(address, shop)]


def fill(pages, home, pause, minutes, slow, ask=ask, sleep=time.sleep, now=time.monotonic, say=print, every=20):
	"""How many pages were asked, and why it ended."""
	end = now() + minutes * 60
	refused = 0
	for number, address in enumerate(pages, 1):
		if now() > end:
			return number - 1, "the time is over"
		state, seconds, _ = ask(address)
		say(f"{number};{state};{seconds:.1f};{address}")
		# A robot check, too many requests or a fault of the shop: one can be a page of its own, three are not.
		refused = refused + 1 if state in (0, 403, 429) or state >= 500 else 0
		if refused == 3:
			return number, "three answers in a row were refusals or faults"
		if number % every == 0:
			sleep(pause)
			state, seconds, _ = ask(home)
			if state != 200 or seconds > slow:
				return number, f"the front page answered {state} in {seconds:.1f} seconds"
		sleep(pause)
	return len(pages), "all pages were asked"


def main(arguments=None):
	words = argparse.ArgumentParser(description=__doc__.split("\n")[0])
	words.add_argument("shop", help="the shop's front page, ending with /")
	words.add_argument("--first", help="a file with important addresses, one on a line")
	words.add_argument("--sitemap", help="default: the shop's sitemap_index.xml")
	words.add_argument("--pause", type=float, default=1.5, help="seconds between two pages")
	words.add_argument("--minutes", type=float, default=30, help="end after so many minutes")
	words.add_argument("--slow", type=float, default=5, help="stop when the front page takes longer")
	words.add_argument("--look", action="store_true", help="only say how many pages there are")
	said = words.parse_args(arguments)
	shop = said.shop.rstrip("/") + "/"
	first = []
	if said.first:
		with open(said.first, encoding="utf-8") as file:
			first = [urllib.parse.urljoin(shop, line.strip()) for line in file if line.strip()]
	others = from_the_sitemap(shop, said.sitemap or shop + "sitemap_index.xml", rest=lambda: time.sleep(said.pause))
	pages = in_order(shop, first, others)
	print(f"{len(pages)} pages, {len(others)} addresses in the sitemap", file=sys.stderr)
	if said.look:
		return 0
	asked, why = fill(pages, shop, said.pause, said.minutes, said.slow)
	print(f"{asked} of {len(pages)} pages asked: {why}", file=sys.stderr)
	return 0 if asked == len(pages) else 1


if __name__ == "__main__":
	sys.exit(main())
