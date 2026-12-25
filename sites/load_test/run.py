"""Load test: twenty staff at work at once on a TEST site, for a chosen number of minutes.

	LOAD_PASSWORD=... python3 run.py http://127.0.0.1:8000 --this-is-a-test-site [--minutes 10] [--users 20]

Python's standard library only. Fill the site first with seed.py beside this file. It refuses unless you say
that this is a test site and the site says so too: seed.py leaves a note on it that only a filled test site has.

Each login does what its job does, one thing after the other, and reads or types in between (--pause seconds
on average). Editors look for a product, open it and save a text and a detail; each editor keeps to products
of its own. Reviewers and Managers open what waits and what is approved. Two stock logins use ERPNext's own
Item list and Item page. Every save is read back from the answer: a save that was not kept counts as an error.

What it does not do: pictures being uploaded, till sales, orders, shops, a slow telephone line, and the
browser's own work. Those have to be tried by themselves.

Ends with 0 when the pass marks are met: no error at all, 95 of 100 readings within 1 second and 95 of 100
saves within 2 seconds. Otherwise 1.
"""

import argparse
import http.client
import json
import os
import random
import re
import statistics
import sys
import threading
import time
from collections import defaultdict
from urllib.parse import urlencode, urlsplit

MARK = "CETECH LOAD TEST SITE"
# The logins of seed.py, in its order.
JOBS = ("editor",) * 12 + ("reviewer",) * 4 + ("manager",) * 2 + ("stock",) * 2
READ_WITHIN, SAVE_WITHIN = 1.0, 2.0
SIMPLE = "cetech_pim.services.simple."


class Fault(Exception):
	pass


def said(body):
	"""The kind of refusal and its first words, from Frappe's answer."""
	try:
		answer = json.loads(body)
		words = json.loads(json.loads(answer.get("_server_messages") or "[]")[0])["message"]
	except (ValueError, IndexError, KeyError, TypeError):
		words = ""
	kind = re.search(r'"exc_type": *"(\w+)"', body)
	return f"{kind[1] if kind else ''} {re.sub('<[^>]+>', '', words)[:160]}"


class Person:
	"""One login with its own cookies. Its connection is used again at once, and opened anew after a pause:
	the server closes one that rests, and a browser then opens another without a word."""

	def __init__(self, base, host, number, password, seen):
		self.parts, self.host = urlsplit(base), host or urlsplit(base).netloc
		self.number, self.password, self.seen = number, password, seen
		self.cookies, self.token, self.line, self.last = {}, "", None, 0
		self.random = random.Random(number)

	def ask(self, method, path, form=None):
		if self.line and time.monotonic() - self.last > 1:
			self.line.close()
			self.line = None
		if self.line is None:
			kind = http.client.HTTPSConnection if self.parts.scheme == "https" else http.client.HTTPConnection
			self.line = kind(self.parts.hostname, self.parts.port, timeout=60)
		headers = {
			"Host": self.host,
			"Accept": "application/json" if not path.startswith("/desk") else "text/html",
			"Cookie": "; ".join(f"{name}={value}" for name, value in self.cookies.items()),
		}
		if form is not None:
			headers |= {
				"Content-Type": "application/x-www-form-urlencoded",
				"X-Frappe-CSRF-Token": self.token,
			}
		try:
			self.line.request(method, path, urlencode(form) if form is not None else None, headers)
			answer = self.line.getresponse()
			body = answer.read().decode()
		except (OSError, http.client.HTTPException) as fault:
			self.line.close()
			self.line = None
			raise Fault(type(fault).__name__) from None
		for name, value in answer.getheaders():
			if name.lower() == "set-cookie":
				name, _, value = value.split(";")[0].partition("=")
				self.cookies[name] = value
		self.last = time.monotonic()
		if answer.status != 200:
			raise Fault(f"HTTP {answer.status} {said(body)}".strip())
		return body

	def timed(self, label, call, check=None):
		"""One thing a person does. An error is counted and the person goes on, as people do."""
		begin, fault, answer = time.monotonic(), None, None
		try:
			answer = call()
			if check and not check(answer):
				fault = "the answer is not what was saved or asked for"
		except (Fault, ValueError, KeyError) as error:
			fault = str(error)
		self.seen(label, time.monotonic() - begin, fault)
		return None if fault else answer

	def get(self, label, method, check=None, **arguments):
		path = f"/api/method/{method}" + (f"?{urlencode(arguments)}" if arguments else "")
		return self.timed(label, lambda: json.loads(self.ask("GET", path))["message"], check)

	def post(self, label, method, check=None, **arguments):
		return self.timed(
			label, lambda: json.loads(self.ask("POST", f"/api/method/{method}", arguments))["message"], check
		)

	def sign_in(self):
		self.ask(
			"POST", "/api/method/login", {"usr": f"load{self.number:02d}@example.com", "pwd": self.password}
		)

	def open_desk(self):
		page = self.timed(
			"open the site", lambda: self.ask("GET", "/desk/pim-home"), lambda page: "csrf_token" in page
		)
		token = re.search(r'csrf_token\s*=\s*"([^"]+)"', page or "")
		self.token = token[1] if token else self.token

	def says_test_site(self):
		found = json.loads(
			self.ask(
				"GET",
				"/api/resource/Note?"
				+ urlencode({"filters": json.dumps([["title", "=", MARK]]), "fields": '["content"]'}),
			)
		)["data"]
		return bool(found) and MARK in (found[0]["content"] or "")

	# ------------------------------------------------------------ what each job does

	def editor(self, pause):
		self.get("start page", SIMPLE + "home")
		pause()
		self.get("product list", SIMPLE + "products", stage="draft")
		pause()
		# Of each five made-up products the first two are drafts. The hundreds are shared out among the editors.
		number = (self.random.randrange(self.products // 100 // 12) * 12 + self.number - 1) * 100
		number += self.random.randrange(20) * 5 + self.random.choice((1, 2))
		name = f"PIM-PM-9{number:06d}"
		self.get("search", SIMPLE + "products", lambda a: a["rows"], search=f"product {number:06d}")
		pause()
		self.get("open a draft", SIMPLE + "product", name=name)
		pause()
		text = f"Load product {number:06d}, words {self.random.randrange(10**9)}"
		self.post(
			"save a text",
			SIMPLE + "save",
			lambda a: a["text"]["title"] == text,
			name=name,
			changes=json.dumps({"text": {"title": text}}),
		)
		pause()
		platform = f"Load test {self.random.randrange(1, 10**6)}"  # a detail that stays free text
		self.post(
			"save a detail",
			SIMPLE + "save",
			lambda a: platform in json.dumps(a),
			name=name,
			changes=json.dumps({"details": {"cordless_platform": platform}}),
		)

	def reviewer(self, pause):
		self.get("start page", SIMPLE + "home")
		pause()
		self.get("product list", SIMPLE + "products", stage="waiting", start=self.random.randrange(20) * 20)
		pause()
		self.get(
			"open one that waits",
			SIMPLE + "product",
			name=f"PIM-PM-9{self.random.randrange(self.products // 5) * 5 + 3:06d}",
		)

	def manager(self, pause):
		self.get("start page", SIMPLE + "home")
		pause()
		self.get("start page of the store app", "cetech_commerce_bridge.simple.home")
		pause()
		self.get("product list", SIMPLE + "products", stage="approved")
		pause()
		self.get(
			"open an approved one",
			SIMPLE + "product",
			name=f"PIM-PM-9{self.random.randrange(self.products // 5) * 5 + 4:06d}",
		)

	def stock(self, pause):
		self.post(
			"ERPNext: Item list",
			"frappe.desk.reportview.get",
			lambda a: a["values"],
			doctype="Item",
			fields='["`tabItem`.`name`", "`tabItem`.`item_name`", "`tabItem`.`item_group`", "`tabItem`.`stock_uom`"]',
			filters=json.dumps(
				[["Item", "item_name", "like", f"%{self.random.randrange(self.products // 10):05d}%"]]
			),
			order_by="`tabItem`.`modified` desc",
			start=0,
			page_length=20,
		)
		pause()
		item = f"LOAD-I-{self.random.randrange(1, self.products + 1):06d}"
		self.timed(
			"ERPNext: open an Item",
			lambda: json.loads(
				self.ask("GET", f"/api/method/frappe.desk.form.load.getdoc?doctype=Item&name={item}")
			)["docs"],
		)


def main():
	parser = argparse.ArgumentParser(
		description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
	)
	parser.add_argument("address", help="the site's base address, such as http://127.0.0.1:8000")
	parser.add_argument("--host", help="the site's name, when the address does not say it")
	parser.add_argument("--this-is-a-test-site", action="store_true")
	parser.add_argument("--minutes", type=float, default=10)
	parser.add_argument("--users", type=int, default=20, choices=range(1, len(JOBS) + 1), metavar="1-20")
	parser.add_argument("--pause", type=float, default=5, help="seconds between two things one person does")
	parser.add_argument("--products", type=int, default=10000, help="as many as seed.py made")
	parser.add_argument("--out", help="also write the figures to this file, as JSON")
	args = parser.parse_args()
	password = os.environ.get("LOAD_PASSWORD")
	if not args.this_is_a_test_site or not password:
		raise SystemExit(
			"REFUSED: give --this-is-a-test-site, and the test logins' password in LOAD_PASSWORD."
		)
	if args.products < 1200:
		raise SystemExit("REFUSED: each editor needs a hundred products of its own. Seed 1,200 or more.")

	taken, faults, lock = defaultdict(list), defaultdict(int), threading.Lock()

	def seen(label, seconds, fault):
		with lock:
			if fault:
				faults[f"{label}: {fault}"] += 1
			else:  # an error that comes quickly must not make the times look better
				taken[label].append(seconds)

	# The first login of each job first, so that a small number of users still does every job.
	order = sorted(range(len(JOBS)), key=lambda i: (JOBS[:i].count(JOBS[i]), i))[: args.users]
	people = [Person(args.address, args.host, i + 1, password, seen) for i in order]
	try:
		people[0].sign_in()
		if not people[0].says_test_site():
			raise SystemExit(
				"REFUSED: the site does not say that it is a load test site. Fill it with seed.py first."
			)
		for person in people:
			person.products = args.products
			person.cookies or person.sign_in()
	except Fault as fault:
		raise SystemExit(f"REFUSED: the first sign-in did not work: {fault}") from None

	begin = time.monotonic()
	end = begin + args.minutes * 60

	def work(person):
		def pause():
			time.sleep(max(0, min(person.random.uniform(0.4, 1.6) * args.pause, end - time.monotonic())))

		time.sleep(person.random.uniform(0, args.pause))
		person.open_desk()
		while time.monotonic() < end:
			pause()
			getattr(person, JOBS[person.number - 1])(pause)

	threads = [threading.Thread(target=work, args=(person,)) for person in people]
	for thread in threads:
		thread.start()
	for thread in threads:
		thread.join()
	sys.exit(report(taken, faults, time.monotonic() - begin, args))


def at(values, share):
	return sorted(values)[min(int(len(values) * share), len(values) - 1)]


def judged(taken, faults):
	"""What the pass marks say, in words. Nothing when they are met."""
	short = []
	for label, limit in (("read", READ_WITHIN), ("save", SAVE_WITHIN)):
		values = [
			each
			for name, all_of in taken.items()
			for each in all_of
			if name.startswith("save") == (label == "save")
		]
		if not values:
			short.append(f"nothing was {'saved' if label == 'save' else 'read'}")
		elif at(values, 0.95) > limit:
			short.append(f"{label}: 95 of 100 took up to {at(values, 0.95):.2f} s, allowed is {limit:.0f} s")
	if faults:
		short.append(f"{sum(faults.values())} errors")
	return short


def report(taken, faults, seconds, args):
	total = sum(len(values) for values in taken.values()) + sum(faults.values())
	print(
		f"{args.users} logins, {seconds / 60:.1f} minutes, {total} requests, {total / seconds:.1f} each second"
	)
	print(f"{'':32s}{'times':>7s}{'middle':>9s}{'95 of 100':>11s}{'slowest':>9s}   (milliseconds)")
	rows = {}
	for label, values in sorted(taken.items()):
		rows[label] = {
			"times": len(values),
			"middle ms": round(statistics.median(values) * 1000),
			"95 of 100 ms": round(at(values, 0.95) * 1000),
			"slowest ms": round(max(values) * 1000),
		}
		print(
			f"{label:32s}{len(values):7d}{rows[label]['middle ms']:9d}{rows[label]['95 of 100 ms']:11d}{rows[label]['slowest ms']:9d}"
		)
	for fault, times in sorted(faults.items()):
		print(f"ERROR {times} times: {fault}")
	short = judged(taken, faults)
	print("PASSED" if not short else "NOT PASSED: " + "; ".join(short))
	if args.out:
		with open(args.out, "w", encoding="utf-8") as f:
			json.dump(
				{
					"logins": args.users,
					"seconds": round(seconds),
					"requests": total,
					"actions": rows,
					"errors": faults,
					"short of the marks": short,
				},
				f,
				indent=1,
			)
	return 1 if short else 0


if __name__ == "__main__":
	main()
