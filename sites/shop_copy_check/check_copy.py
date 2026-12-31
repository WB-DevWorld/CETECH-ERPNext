"""Check a fresh copy of a live WooCommerce shop from outside. It only asks; nothing is changed at either shop.

Why. Whoever makes a copy of a live shop for testing sets it up to stand alone: no real payment, no message to a
customer, nobody told. This program is the second pair of eyes, from outside: is it the copy that answers and not
the live shop, does it hold what the live shop shows, can it take real money, does it tell anybody, and what runs
on it.

    python check_copy.py --copy https://<the copy's address> --live https://<the live shop's address> \
        --copied-at 2026-12-27T15:00:00 --erpnext https://<staging ERPNext's address> --facts /a/private/folder

    python check_copy.py --compare /a/private/folder/facts_live.json /a/private/folder/facts_copy.json

    python check_copy.py --called /a/private/folder/walk.har --copy https://<the copy's address> --live https://<the live shop's address>

The live shop is read as any visitor reads it: its public index and its public product list. That is five
questions with the usual --sample, five seconds apart, none asked twice; and when one answer takes longer than
ten seconds the live shop is asked nothing more in that run, because it is busy with its customers. No key is
ever sent to the address given as --live.

The copy is read as a visitor too, and then with a key made ON THE COPY (WOO_KEY and WOO_SECRET, or asked for
without showing them; --no-key leaves that part out). The key is sent only when the shop that answers at --copy
says that this is its own address. Where the shop's index is closed to visitors, that is the first and only thing
asked with the key until the answer is yes. The key is never an argument and is written nowhere.

Where the web server in front of the copy asks for a name and a password, --let-in asks for them without showing
them (or reads COPY_NAME and COPY_PASSWORD) and the program reads the pages as a person who was let in. They go
to the copy's address only, never together with the key, and are written nowhere.

A copy that is closed to visitors in another way shows this program its closed page only. The pages behind it are walked by a
person who is signed in, and --called reads what their browser called on that walk: a file the browser saved (HAR),
or a list with one address on a line. With --called neither shop is asked anything.

What it prints: one line for each check, as fine, WRONG, LOOK (a person decides) or NOT RUN, with counts, product
numbers, plugin names and host names. It never prints a key, a setting's value, a customer's name, address, phone
or e-mail, or an order's content. --facts keeps what runs on the copy (versions, theme, plugins, counts) in a
file for the report; the folder is refused inside a git repository.

It ends with 0 when no check is WRONG, 1 when one is, 2 when it was refused. Python's own library is all it needs.
"""

import argparse
import base64
import getpass
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal, InvalidOperation
from pathlib import Path

LOCAL = ("127.0.0.1", "localhost")
AGAIN = (429, 500, 502, 503, 504)
STORE = "/wp-json/wc/store/v1/"
API = "/wp-json/wc/v3/"

# Payment methods where the shop itself moves no money: a person collects it or reads a bank statement.
BY_HAND = {"cod", "bacs", "cheque"}
# Delivery choices that are WooCommerce's own and call nobody.
OWN_DELIVERY = {"flat_rate", "free_shipping", "local_pickup", "pickup_location"}
# What a page loads when it reports its visitors to somebody: a staging visit would be counted as a real one.
REPORTERS = {
    "Google Tag Manager": "googletagmanager.com",
    "Google Analytics": "google-analytics.com",
    "Google Ads": "googleadservices.com",
    "Meta pixel": "connect.facebook.net",
    "Microsoft Clarity": "clarity.ms",
    "Hotjar": "hotjar.com",
    "TikTok pixel": "analytics.tiktok.com",
    "Pinterest tag": "pinimg.com/ct/",
    "WordPress.com statistics": "stats.wp.com",
    "WordPress.com pixel": "pixel.wp.com",
    "Mailchimp": "chimpstatic.com",
    "Klaviyo": "static.klaviyo.com",
}
# Hosts of payment providers. A page that loads one of them moves no money; the method's key decides that (C2).
PAYS = {
    "Paystack": "paystack.co",
    "Flutterwave": "flutterwave.com",
    "Stripe": "stripe.com",
    "PayPal": "paypal.com",
    "Hubtel": "hubtel.com",
}
PICTURE_FILES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg", ".ico")
LIVE_KEY = re.compile(r"(?i)(?<![a-z])(?:[sp]k|rk|FLWSECK|FLWPUBK)[_-]live[_-]|(?<![a-z])live_[a-z0-9]{12,}")
TEST_KEY = re.compile(r"(?i)^(?:[sp]k|rk|FLWSECK|FLWPUBK)[_-]test[_-]")
SAYS_TEST = re.compile(r"(?i)test|sandbox")
SECRET_NAME = re.compile(r"(?i)key|secret|token|password|merchant|api")
TEST_WORDS = {"yes", "1", "true", "test", "testing", "sandbox", "staging", "on"}
STATUS_FIELDS = ",".join(
    ["environment." + name for name in ("home_url", "site_url", "version", "wp_version", "php_version",
                                        "mysql_version_string", "wp_cron", "wp_multisite", "language")]
    + ["database", "active_plugins", "inactive_plugins", "dropins_mu_plugins", "theme", "settings", "security",
       "post_type_counts"]
)  # fmt: skip
# Left out on purpose: environment.remote_post_* and remote_get_*, which make the shop call PayPal and woocommerce.com.


class Refused(Exception):
    """Something this program will not do; the words are for a person."""


class Answer:
    def __init__(self, status, headers, body, sent_on=None, left_alone=False, url=""):
        self.status, self.headers, self.body, self.sent_on, self.left_alone, self.url = status, headers, body, sent_on, left_alone, url

    @property
    def text(self):
        return self.body.decode("utf-8", "replace")

    def json(self):
        try:
            return json.loads(self.body)
        except ValueError:
            return None

    @property
    def challenge(self):
        return bool(self.headers.get("cf-mitigated")) or (self.status in (403, 503) and b"Just a moment" in self.body[:4000])

    @property
    def total(self):
        """How many the shop says it has. A list that comes whole carries no count: its rows are counted."""
        try:
            return int(self.headers.get("X-WP-Total"))
        except (TypeError, ValueError):
            rows = self.json() if self.status == 200 else None
            return len(rows) if isinstance(rows, list) else None


class _StayHere(urllib.request.HTTPRedirectHandler):
    """Follow a shop from one of its pages to another, never to another host: a key must not travel there."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).netloc.lower() != urllib.parse.urlsplit(req.full_url).netloc.lower():
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Door:
    """One shop's address. Only ever GET. A key, where it has one, goes to this address and nowhere else.

    With `slow`, a shop that takes longer than that many seconds for one answer is asked nothing more in this run:
    a shop that serves real customers is not leaned on when it is already busy.
    """

    def __init__(self, address, ca=None, pause=0.3, waits=(5, 20), slow=None, patience=90):
        address = address.rstrip("/")
        parts = urllib.parse.urlsplit(address)
        if parts.scheme != "https" and not (parts.scheme == "http" and parts.hostname in LOCAL):
            raise Refused(f"{address}: the address must begin with https://.")
        self.address, self.host, self.path = address, parts.netloc.lower(), parts.path
        handlers = [_StayHere()]
        if parts.scheme == "https":
            handlers.append(urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=ca)))
        self.opener = urllib.request.build_opener(*handlers)
        self.pause, self.waits, self.asked, self.auth, self.pass_ = pause, waits, 0, None, None
        self.slow, self.patience, self.left_alone = slow, patience, False

    def give_key(self, key, secret):
        if not key or not secret:
            raise Refused("No key: set WOO_KEY and WOO_SECRET, type them when asked, or pass --no-key.")
        self.auth = "Basic " + base64.b64encode(f"{key}:{secret}".encode()).decode()

    def let_in(self, name, password):
        """The name and password a web server in front of the shop asks of everybody, before anything of the shop."""
        if not name or not password:
            raise Refused("No name and password: set COPY_NAME and COPY_PASSWORD, type them when asked, or leave --let-in out.")
        self.pass_ = "Basic " + base64.b64encode(f"{name}:{password}".encode()).decode()

    def same_place(self, url):
        """Does this address belong to this shop? `https://shop.example/gh/x` does, `https://shop.example/x` does not."""
        parts = urllib.parse.urlsplit(str(url or ""))
        return parts.netloc.lower() == self.host and (parts.path.rstrip("/") + "/").startswith(self.path.rstrip("/") + "/")

    def get(self, path, keyed=False, whole=False, **params):
        url = (path if whole else self.address + path) + ("?" + urllib.parse.urlencode(params) if params else "")
        if whole and urllib.parse.urlsplit(url).netloc.lower() != self.host:
            raise Refused("This program asks a shop only at its own address.")
        headers = {"Accept": "*/*", "User-Agent": "shop-copy-check (reads only)"}
        if keyed:
            if not self.auth:
                raise Refused("No key was given for this shop.")
            headers["Authorization"] = self.auth
        elif self.pass_:
            headers["Authorization"] = self.pass_
        if self.left_alone:
            return Answer(0, {}, b"", left_alone=True)
        request = urllib.request.Request(url, method="GET", headers=headers)
        for wait in (*self.waits, None):
            time.sleep(self.pause)
            self.asked += 1
            began = time.monotonic()
            try:
                with self.opener.open(request, timeout=self.patience) as got:
                    return self._timed(began, Answer(got.status, got.headers, got.read(), url=got.geturl()))
            except urllib.error.HTTPError as error:
                body = error.read()
                if error.code in (301, 302, 303, 307, 308):
                    to = urllib.parse.urlsplit(urllib.parse.urljoin(url, error.headers.get("Location", "")))
                    return Answer(error.code, error.headers, body, sent_on=to.netloc.lower() + to.path)
                if error.code in AGAIN and wait is not None and not Answer(error.code, error.headers, body).challenge:
                    time.sleep(wait)
                    continue
                return self._timed(began, Answer(error.code, error.headers, body))
            except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
                if wait is None:
                    return self._timed(began, Answer(0, {}, str(getattr(error, "reason", error)).encode()))
                time.sleep(wait)
        return Answer(0, {}, b"")

    def _timed(self, began, answer):
        if self.slow is not None and time.monotonic() - began > self.slow:
            self.left_alone = True
        return answer


class Report:
    def __init__(self, out):
        self.out, self.counts = out, {"fine": 0, "WRONG": 0, "LOOK": 0, "NOT RUN": 0}

    def part(self, title):
        print(f"\n{title}", file=self.out)

    def _line(self, mark, code, words):
        self.counts[mark] += 1
        print(f"  {mark:<8}{code:<4}{words}", file=self.out)

    def fine(self, code, words):
        self._line("fine", code, words)

    def wrong(self, code, words):
        self._line("WRONG", code, words)

    def look(self, code, words):
        self._line("LOOK", code, words)

    def not_run(self, code, words):
        self._line("NOT RUN", code, words)

    def note(self, words):
        print(f"            {words}", file=self.out)


def _some(items, most=12):
    items = [str(item) for item in items]
    return ", ".join(items[:most]) + (f" and {len(items) - most} more" if len(items) > most else "")


def _why_not(answer):
    if answer.left_alone:
        return "the shop answered slowly, so it was asked nothing more"
    if answer.challenge:
        return "the service that guards the shop answered with a challenge page"
    if answer.sent_on:
        return f"the shop sends on to {answer.sent_on}"
    if answer.status == 0:
        return f"the shop could not be reached ({answer.text[:80]})"
    return f"HTTP {answer.status}"


# ---------------------------------------------------------------- A. it is the copy, and it stands alone


NO_SUCH_PAGE = "/shop-copy-check-no-such-page/"
ASKS_PASSWORD = re.compile(r"""<input[^>]+type=["']?password""", re.I)
OWN_ADDRESSES = "environment.home_url,environment.site_url"


def stands_alone(copy, live, report, key=None, let_in=None):
    """Returns (may the key be sent, the copy's index, the first products the copy shows a visitor).

    `key` is (key, secret) or None. It is used here only where the shop's index is closed to visitors: the shop is
    then asked with its key which address it calls its own, and nothing else. `let_in` is (name, password) or None,
    for a web server that asks them of everybody; a stranger's answer is read first, without them.
    """
    report.part("A. It is the copy that answers, and it stands alone")
    front = copy.get("/")
    asks_name = front.status == 401 and "basic" in str(front.headers.get("WWW-Authenticate", "")).lower()
    stranger = None
    if asks_name and let_in:
        copy.let_in(*let_in)
        stranger, front = front, copy.get("/")
        if front.status == 401:
            copy.pass_ = None
    # An open shop says "not found" to a page that cannot exist. A shop closed to visitors gives them its one page.
    nowhere = copy.get(NO_SUCH_PAGE)
    password_page = front.status == 200 and nowhere.status == 200 and bool(ASKS_PASSWORD.search(front.text)) \
        and "wp-login.php" not in front.url
    gate = (front.status in (401, 403) and not front.challenge) or "wp-login.php" in front.url or password_page or stranger is not None
    if stranger is not None and front.status == 401:
        report.not_run("A1", "The web server in front of the shop asks for a name and a password, and refused the ones given. The pages were not read.")
    elif stranger is not None and front.status == 200 and not password_page and "wp-login.php" not in front.url:
        report.fine("A1", "A stranger is refused: the web server asks for a name and a password (HTTP 401). With them the front page "
                    f"answers ({len(front.body) // 1000} kB).")  # fmt: skip
    elif asks_name:
        report.look("A1", "The web server asks for a name and a password before anything of the shop (HTTP 401). With --let-in the program "
                    "is given them and reads the pages; otherwise a person who is let in looks at them.")  # fmt: skip
    elif "wp-login.php" in front.url:
        report.look("A1", "A visitor is sent to the shop's sign-in page. The pages are then looked at by a person who is let in.")
    elif password_page:
        report.look("A1", "A visitor gets a page that asks for a password, whatever is asked for. The pages are then looked at by a "
                    "person who is let in.")  # fmt: skip
    elif front.status == 200:
        report.fine("A1", f"The front page answers ({len(front.body) // 1000} kB).")
    elif front.sent_on:
        whose = " That is the live shop: its address was not replaced." if live and front.sent_on.startswith(live.host) else ""
        report.wrong("A1", f"The front page sends a visitor on to {front.sent_on}.{whose}")
    elif gate:
        report.look("A1", f"A sign-in or an allow-list stands in front of the shop (HTTP {front.status}). The pages are then "
                    "looked at by a person who is let in.")  # fmt: skip
    else:
        report.not_run("A1", f"The front page did not come: {_why_not(front)}.")

    index_answer = copy.get("/wp-json/")
    if front.status == 0 and index_answer.status == 0:
        raise Refused(f"The copy could not be reached at {copy.address} ({front.text[:120]}). Nothing was checked.")
    index = index_answer.json() if index_answer.status == 200 else None
    key_may_go = False
    if not isinstance(index, dict) or "namespaces" not in index:
        index = None
        closed = (index_answer.status in (401, 403) and not index_answer.challenge) or (index_answer.status == 200 and gate)
        if closed and key:
            # The index is closed to visitors. The shop is asked with its key which address is its own, and nothing else.
            copy.give_key(*key)
            own = copy.get(API + "system_status", keyed=True, _fields=OWN_ADDRESSES)
            said = (own.json() or {}).get("environment") if own.status == 200 and isinstance(own.json(), dict) else None
            if not isinstance(said, dict):
                copy.auth = None
                why = "the shop refused the key" if own.status in (401, 403) and not own.challenge else _why_not(own)
                report.not_run("A2", f"The shop's index is closed to visitors, and asked with its key it did not say which address is its own: {why}. "
                               "Nothing more is asked with the key.")  # fmt: skip
            elif copy.same_place(said.get("home_url")) and copy.same_place(said.get("site_url")):
                key_may_go = True
                report.fine("A2", "The shop's index is closed to visitors. Asked with its key, the shop says this is its own address.")
            else:
                copy.auth = None
                whose = "the LIVE shop's" if live and any(live.same_place(said.get(name)) for name in ("home_url", "site_url")) else "another one"
                report.wrong("A2", f"Asked with its key, the shop that answers says its address is {whose}. Nothing more is asked with the key.")
        elif closed:
            report.not_run("A2", f"The shop's index is closed to visitors (HTTP {index_answer.status}). With a key the shop itself is asked which address is its own.")
        else:
            report.not_run("A2", f"The shop's own index did not come: {_why_not(index_answer)}. No key is sent.")
    else:
        said = [str(index.get("home") or ""), str(index.get("url") or "")]
        if all(copy.same_place(address) for address in said):
            key_may_go = True
            report.fine("A2", "The shop that answers says this is its own address.")
        elif live and any(live.same_place(address) for address in said):
            report.wrong("A2", "The shop that answers says its address is the LIVE shop's. The address was not replaced. No key is sent.")
        else:
            report.wrong("A2", "The shop that answers names another address as its own. No key is sent.")

    page = front.text if front.status == 200 else ""
    robots = copy.get("/robots.txt")
    told = []
    if "noindex" in str(front.headers.get("X-Robots-Tag", "")).lower():
        told.append("a header")
    if re.search(r"""<meta[^>]+name=["']robots["'][^>]+noindex""", page, re.I):
        told.append("the page")
    if robots.status == 200 and re.search(r"(?im)^user-agent:\s*\*\s*\n(?:.*\n)*?disallow:\s*/\s*$", robots.text):
        told.append("robots.txt")
    if told and gate:
        report.fine("A3", f"Search engines are told to stay away ({_some(told)}), and a sign-in or a password stands in front for the robots that do not listen.")
    elif told:
        report.fine("A3", f"Search engines are told to stay away ({_some(told)}).")
        report.note("A robot that does not listen is kept out only by a sign-in or an allow-list in front.")
    elif gate:
        report.fine("A3", "Search engines cannot get in: a sign-in or a password stands in front.")
    elif front.status == 200:
        report.wrong("A3", "Nothing tells search engines to stay away, and the page is open to them.")
    else:
        report.not_run("A3", "The page did not come, so this was not read.")

    # One product's page as well: the front page of a shop is often the least typical one.
    pages, shown = [page], copy.get(STORE + "products").json()
    if isinstance(shown, list) and shown and isinstance(shown[0], dict) and copy.same_place(shown[0].get("permalink")):
        answer = copy.get(shown[0]["permalink"], whole=True)
        pages.append(answer.text if answer.status == 200 else "")
    read = [p for p in pages if p]
    # A shop closed to visitors gives them one page, whatever they ask for. That page is not the shop's pages.
    only = None
    if "wp-login.php" in front.url:
        only = "sign-in page"
    elif password_page:
        only = "password page"
    elif read and all("woocommerce-coming-soon" in p for p in read):
        only = '"Coming soon" page'
    if read:
        seen = sorted(name for name, mark in REPORTERS.items() if any(mark in p for p in read))
        if seen:
            report.wrong("A4", f"The copy's pages report their visitors to: {_some(seen)}. A staging visit is counted as a real one.")
        elif only:
            report.look("A4", f"Only the shop's {only} came, and it reports to none of the usual counters and advertisers. "
                        "That says nothing about the pages behind it.")  # fmt: skip
        else:
            report.fine("A4", f"The {len(read)} pages read report to none of the usual counters and advertisers.")
            if any("woocommerce-coming-soon" in p for p in read):
                report.note('One page was the shop\'s "Coming soon" page: the page behind it is looked at by a person who is signed in.')
    else:
        report.not_run("A4", "No page came, so its counters and advertisers were not read.")
    leans_on_live(copy, live, pages, report, only)
    if only or (gate and not read):
        report.note("The pages behind are walked by a person who is signed in; --called then reads what their browser called.")
    return key_may_go, index, shown if isinstance(shown, list) else []


def _live_place(live):
    """The live shop's address as it is written in a page or in data: with or without www, its slashes escaped or not."""
    slash = r"\\?/"
    return re.compile(slash + slash + r"(?:www\.)?" + re.escape(live.host) + re.escape(live.path).replace("/", slash) + r"(?![\w.-])")


def leans_on_live(copy, live, pages, report, only=None):
    if not live:
        report.not_run("A5", "No --live address was given, so the pages were not searched for it.")
        return
    if not any(pages):
        report.not_run("A5", "No page of the copy came, so none was searched for the live shop's address.")
        return
    place = _live_place(live)
    forms = scripts = pictures = links = other = 0
    for page in pages:
        for found in place.finditer(page):
            before = page[max(0, found.start() - 400): found.start()]
            tag = before[before.rfind("<"):] if "<" in before else ""
            if found.group(0).startswith("\\") or re.match(r"<script\b[^>]*$", tag, re.I | re.S):
                scripts += 1
            elif re.match(r"<form\b", tag, re.I):
                forms += 1
            elif re.match(r"<(img|source|link|video|audio)\b", tag, re.I):
                pictures += 1
            elif re.match(r"<(a|meta)\b", tag, re.I):
                links += 1
            else:
                other += 1
    if forms or scripts or pictures or other:
        report.wrong("A5", f"The copy's pages still use the live shop's address: {forms} in forms, {scripts} in scripts and "
                     f"their settings, {pictures} in pictures and styles, {other} elsewhere, {links} in plain links and descriptions.")  # fmt: skip
    elif links:
        report.look("A5", f"{links} plain links or descriptions on the copy's pages name the live shop's address. Nothing is loaded "
                    "from there, but the address was not replaced everywhere.")  # fmt: skip
    elif only:
        report.look("A5", f"The live shop's address is not in the shop's {only}, the one page that came. That says nothing about "
                    "the pages behind it.")  # fmt: skip
    else:
        report.fine("A5", f"The live shop's address is in none of the {len([p for p in pages if p])} pages read.")


# ---------------------------------------------------------------- B. it holds what the live shop shows


def _money(prices, name):
    try:
        return Decimal(str(prices.get(name))).scaleb(-int(prices.get("currency_minor_unit", 2)))
    except (InvalidOperation, TypeError, ValueError):
        return None


def _shown(product):
    """What a visitor is shown of a product, in a form that compares."""
    prices = product.get("prices") or {}
    return {
        "name": product.get("name"),
        "code": product.get("sku"),
        "kind": product.get("type"),
        "price": _money(prices, "price"),
        "usual price": _money(prices, "regular_price"),
        "sale price": _money(prices, "sale_price"),
        "currency": prices.get("currency_code"),
        "pictures": len(product.get("images") or []),
        "categories": sorted(c.get("id") for c in product.get("categories") or []),
        "choices": len(product.get("variations") or []),
    }


def _as_shown(product):
    """A product as WooCommerce's API with a key gives it, in the shape a visitor's list has."""
    def minor(name):
        value = product.get(name) or product.get("price") or ""
        try:
            return str(int(Decimal(str(value)).scaleb(2)))
        except (InvalidOperation, ValueError):
            return None
    return {
        "id": product.get("id"), "name": product.get("name"), "sku": product.get("sku"), "type": product.get("type"),
        "permalink": product.get("permalink"), "images": product.get("images") or [],
        "prices": {"price": minor("price"), "regular_price": minor("regular_price"), "sale_price": minor("sale_price"), "currency_minor_unit": 2},
        "categories": product.get("categories") or [], "variations": product.get("variations") or [],
    }  # fmt: skip


def same_as_live(copy, live, index, sample, report):
    """Returns the copy's products that were read, for the picture check."""
    report.part("B. It holds what the live shop shows")
    if not live:
        report.not_run("B1", "No --live address was given, so nothing was held against the live shop.")
        return []
    live_index = live.get("/wp-json/")
    theirs = live_index.json() if live_index.status == 200 else None
    if not index or not isinstance(theirs, dict) or "namespaces" not in theirs:
        report.not_run("B1", f"The plugins seen from outside were not compared: {_why_not(live_index) if index else 'the copy gave no index'}.")
    else:
        def groups(one):
            return {str(n).split("/")[0] for n in one.get("namespaces", [])}
        missing, extra = sorted(groups(theirs) - groups(index)), sorted(groups(index) - groups(theirs))
        if not missing and not extra:
            report.fine("B1", f"Seen from outside, the same {len(groups(index))} plugins and parts answer on both.")
        else:
            report.look("B1", "Seen from outside the two differ. Each line below should be in the copy maker's list of what differs on purpose.")
            if missing:
                report.note(f"Answers on the live shop, not on the copy: {_some(missing, 30)}")
            if extra:
                report.note(f"Answers on the copy, not on the live shop: {_some(extra, 30)}")

    first = live.get(STORE + "products", orderby="id", order="asc")
    closed = copy.get(STORE + "products").total is None and bool(copy.auth)
    by_key = " The copy does not show its products to a visitor, so it was read with its key, which counts and prices a little differently." if closed else ""
    for code, what, path in (("B2", "products", "products"), ("B3", "product categories", "products/categories")):
        there = first if path == "products" else live.get(STORE + path)
        if closed:
            here = copy.get(API + path, keyed=True, per_page=1, **({"status": "publish"} if path == "products" else {"hide_empty": "true"}))
        else:
            here = copy.get(STORE + path)
        if here.total is None or there.total is None:
            report.not_run(code, f"The number of {what} a visitor is shown was not compared: "
                           f"{_why_not(there) if there.total is None else _why_not(here)}.")  # fmt: skip
        elif here.total == there.total:
            report.fine(code, f"A visitor is shown {here.total} {what} on both.")
        else:
            report.look(code, f"A visitor is shown {there.total} {what} on the live shop and {here.total} on the copy. "
                        f"The live shop may have changed since the copy.{by_key}")  # fmt: skip

    pages_there = int(first.headers.get("X-WP-TotalPages") or 0) if first.status == 200 else 0
    if not pages_there or not isinstance(first.json(), list):
        report.not_run("B4", f"No products were compared one by one: {_why_not(first)}.")
        return []
    sample = max(1, sample)
    wanted = (list(range(1, pages_there + 1)) if pages_there <= sample
              else sorted({1 + round(n * (pages_there - 1) / max(1, sample - 1)) for n in range(sample)}))  # fmt: skip
    theirs_by_id = {}
    for number in wanted:
        answer = first if number == 1 else live.get(STORE + "products", orderby="id", order="asc", page=number)
        if answer.left_alone:
            report.note("The live shop answered slowly, so its remaining pages were not asked for. Fewer products are compared.")
            break
        if answer.status != 200 or not isinstance(answer.json(), list):
            report.note(f"Page {number} of the live shop's products did not come ({_why_not(answer)}); it is left out.")
            continue
        theirs_by_id.update({p["id"]: p for p in answer.json() if isinstance(p, dict) and "id" in p})
    ours_by_id, ids = {}, sorted(theirs_by_id)
    for start in range(0, len(ids), 10):
        some = ",".join(str(i) for i in ids[start: start + 10])
        if closed:
            answer = copy.get(API + "products", keyed=True, include=some, per_page=10, status="publish")
        else:
            answer = copy.get(STORE + "products", include=some, orderby="include")
        if answer.status != 200 or not isinstance(answer.json(), list):
            report.not_run("B4", f"The copy did not give its products ({_why_not(answer)}), so none were compared one by one.")
            return []
        ours_by_id.update({p["id"]: _as_shown(p) if closed else p for p in answer.json() if isinstance(p, dict) and "id" in p})
    gone = [i for i in ids if i not in ours_by_id]
    differ = {}
    for number in ids:
        if number in ours_by_id:
            here, there = _shown(ours_by_id[number]), _shown(theirs_by_id[number])
            fields = [name for name in here if here[name] != there[name] and not (name == "currency" and None in (here[name], there[name]))]
            if fields:
                differ[number] = fields
    if gone:
        report.wrong("B4", f"{len(gone)} of {len(ids)} products read on the live shop are not shown on the copy: numbers {_some(gone)}.")
    elif differ:
        report.look("B4", f"{len(differ)} of {len(ids)} products differ from the live shop (name, code, kind, prices, "
                    f"pictures, categories and choices were compared). The live shop may have changed since the copy.{by_key}")  # fmt: skip
        for number in list(differ)[:10]:
            report.note(f"Product {number}: {_some(differ[number])}")
    else:
        report.fine("B4", f"{len(ids)} products, taken evenly from the whole list, are the same on both: name, code, kind, "
                    "prices, number of pictures, categories and choices.")  # fmt: skip
    return list(ours_by_id.values())


def pictures(copy, live, products, most, report):
    products = [p for p in products if isinstance(p, dict)]
    with_picture = [p for p in products if p.get("images")][:most]
    without = sum(1 for p in products if not p.get("images"))
    bare = f" {without} of the {len(products)} products read have no picture at all; B4 says whether the live shop shows one for them." if without else ""
    if not products:
        report.not_run("B5", "No product was read, so no picture was fetched.")
        return
    if not with_picture:
        report.look("B5", f"None of the {len(products)} products read has a picture, so none was fetched. If the live shop shows pictures for them, they were not copied.")
        return
    from_live, elsewhere, through, failed, behind, good = [], {}, {}, [], [], 0
    live_place = (live.host + live.path).rstrip("/") + "/" if live else None
    for product in with_picture:
        source = urllib.parse.urlsplit(str(product["images"][0].get("src") or ""))
        host, inside_path = source.netloc.lower(), source.path.lstrip("/").lower()
        if live and host in (live.host, "www." + live.host):
            from_live.append(product["id"])
        elif host == copy.host:
            answer = copy.get(source.geturl(), whole=True)
            kind = str(answer.headers.get("Content-Type", ""))
            if answer.status == 200 and kind.startswith("image/") and answer.body:
                good += 1
            elif (answer.status in (401, 403) and not answer.challenge) or (answer.status == 200 and kind.startswith("text/html")):
                behind.append(product["id"])  # the shop's door answered in place of the file
            else:
                failed.append(product["id"])
        elif live_place and inside_path.startswith((live_place, "www." + live_place)):
            from_live.append(product["id"])  # a picture service that fetches the file from the live shop
        elif inside_path.startswith((copy.host + copy.path).rstrip("/") + "/"):
            through.setdefault(host, []).append(product["id"])  # a picture service that fetches the file from the copy
        else:
            elsewhere.setdefault(host, []).append(product["id"])
    if from_live:
        report.wrong("B5", f"The first picture of {len(from_live)} products comes from the LIVE shop's files, not from the copy's: products {_some(from_live)}.")
    if failed:
        report.wrong("B5", f"The first picture of {len(failed)} products does not load from the copy: products {_some(failed)}.")
    for host, numbers in sorted(through.items()):
        report.look("B5", f"The first picture of {len(numbers)} products is the copy's own file, served through a picture service outside "
                    f"the shop, {host}. That is a connection of the copy to a service outside: its maker says whose account it is.")  # fmt: skip
    for host, numbers in sorted(elsewhere.items()):
        report.look("B5", f"The first picture of {len(numbers)} products is served by another host, {host}. If that is the "
                    "live shop's picture store, the copy leans on it.")  # fmt: skip
    if behind:
        report.look("B5", f"The first picture of {len(behind)} products is the copy's own file, but a visitor is not given it: the sign-in or "
                    "password in front of the shop answers instead. A person who is let in sees whether the pictures load.")  # fmt: skip
    if good and not from_live and not failed:
        report.fine("B5", f"The first picture of {good} products loads from the copy itself.{bare}")


def _named_in(value, place):
    if isinstance(value, str):
        return bool(place.search(value))
    if isinstance(value, dict):
        return any(_named_in(inner, place) for inner in value.values())
    if isinstance(value, list):
        return any(_named_in(inner, place) for inner in value)
    return False


def in_the_data(copy, live, numbers, sample, report):
    """Is the live shop's address still written in what the copy itself holds of its products?

    A page is made from this data, so what is wrong here is wrong on every page behind a sign-in too. It is read
    with the key: the products compared with the live shop, or the copy's own first ones where none were compared.
    """
    if not live:
        report.not_run("B6", "No --live address was given, so the products' own data was not searched for it.")
        return
    if not copy.auth:
        report.not_run("B6", "Without a key the products' own data was not searched for the live shop's address.")
        return
    asks = [{"include": ",".join(str(n) for n in numbers[start: start + 10])} for start in range(0, len(numbers), 10)] \
        or [{"page": page, "orderby": "id", "order": "asc"} for page in range(1, max(1, sample) + 1)]
    rows = []
    for ask in asks:
        answer = copy.get(API + "products", keyed=True, per_page=10, **ask)
        if answer.status != 200 or not isinstance(answer.json(), list):
            report.not_run("B6", f"The copy did not give its products' data with the key ({_why_not(answer)}), so it was not searched.")
            return
        rows += [row for row in answer.json() if isinstance(row, dict)]
    if not rows:
        report.not_run("B6", "The copy gave no product with the key, so no data was searched for the live shop's address.")
        return
    place, leads, written, where = _live_place(live), [], [], set()
    for row in rows:
        fields = {str(name) for name, value in row.items() if _named_in(value, place)}
        if fields & {"permalink", "images"}:
            leads.append(row.get("id"))
        elif fields:
            written.append(row.get("id"))
            where |= fields
    if leads:
        report.wrong("B6", f"In the copy's own data {len(leads)} of {len(rows)} products have their page or their pictures at the LIVE shop's "
                     f"address: products {_some(leads)}.")  # fmt: skip
    if written:
        report.look("B6", f"The live shop's address is still written in the data of {len(written)} of {len(rows)} products (in: {_some(sorted(where))}): "
                    f"products {_some(written)}. A link there takes a tester to the live shop.")  # fmt: skip
    if not leads and not written:
        report.fine("B6", f"The live shop's address is nowhere in the data the copy holds of {len(rows)} products: texts, fields, page and picture addresses.")


# ---------------------------------------------------------------- C. inside, with a key made on the copy


def _facts(status, orders, customers):
    environment = status.get("environment") or {}
    theme = status.get("theme") or {}
    extra = status.get("dropins_mu_plugins") or {}
    settings = status.get("settings") or {}

    def plugins(rows):
        return {str(row.get("plugin")): {"name": row.get("name"), "version": row.get("version")} for row in rows or []}
    return {
        "WordPress": environment.get("wp_version"),
        "WooCommerce": environment.get("version"),
        "PHP": environment.get("php_version"),
        "database server": environment.get("mysql_version_string"),
        "several sites in one WordPress": environment.get("wp_multisite"),
        "language": environment.get("language"),
        "WooCommerce's tables are of version": (status.get("database") or {}).get("wc_database_version"),
        "theme": {"name": theme.get("name"), "version": theme.get("version"), "is a child theme": theme.get("is_child_theme"),
                  "parent": theme.get("parent_name"), "parent version": theme.get("parent_version")},  # fmt: skip
        "plugins switched on": plugins(status.get("active_plugins")),
        "plugins switched off": plugins(status.get("inactive_plugins")),
        "must-use plugins": sorted(str(row.get("plugin")) for row in extra.get("mu_plugins") or []),
        "drop-ins": sorted(str(row.get("plugin")) for row in extra.get("dropins") or []),
        "currency": settings.get("currency"),
        "orders kept in WooCommerce's own order tables": settings.get("HPOS_enabled"),
        "rows by kind": {str(row.get("type")): int(row.get("count") or 0) for row in status.get("post_type_counts") or []},
        "orders": orders,
        "customer accounts": customers,
    }


def inside(copy, args, report):
    """Returns the facts of the copy, or None when the key part could not start."""
    report.part("C. Inside the copy, with a key made on the copy")
    answer = copy.get(API + "system_status", keyed=True, _fields=STATUS_FIELDS)
    status = answer.json() if answer.status == 200 else None
    if not isinstance(status, dict):
        why = ("the shop refused the key. It needs a key made on the copy, of an administrator"
               if answer.status in (401, 403) and not answer.challenge else _why_not(answer))  # fmt: skip
        report.not_run("C1", f"The shop's own status did not come: {why}.")
        return None
    environment = status.get("environment") or {}
    if copy.same_place(environment.get("home_url")) and copy.same_place(environment.get("site_url")):
        report.fine("C1", "WordPress's two addresses are the copy's own.")
    else:
        report.wrong("C1", "WordPress's home or site address is not the copy's own.")
    if environment.get("wp_cron") is False:
        report.note("WordPress's timed jobs are switched off. Right until the checks are done; the shop's own jobs wait until they are on again.")
    else:
        report.note("WordPress's timed jobs run. Whatever waited in the live shop's queue runs too, unless the copy's maker cleared it.")

    # Money.
    gateways = copy.get(API + "payment_gateways", keyed=True).json()
    if not isinstance(gateways, list):
        report.not_run("C2", "The payment methods did not come.")
    else:
        on = [g for g in gateways if g.get("enabled")]
        risky, unknown, with_live_key, one_tick = [], [], [], []
        for gateway in gateways:
            values = {str(k): v.get("value") for k, v in (gateway.get("settings") or {}).items() if isinstance(v, dict)}
            # A test key that somebody put into the live key's box, so that the box is not empty, is a test key.
            holds_live = any(isinstance(v, str) and LIVE_KEY.search(v) for v in values.values()) or any(
                "live" in k.lower() and SECRET_NAME.search(k) and v and not TEST_KEY.search(str(v)) for k, v in values.items())  # fmt: skip
            holds_any = any(SECRET_NAME.search(k) and v for k, v in values.items())
            in_test = any(SAYS_TEST.search(k) and str(v).strip().lower() in TEST_WORDS for k, v in values.items()) or any(
                k.lower() in ("mode", "environment", "env") and SAYS_TEST.search(str(v)) for k, v in values.items())  # fmt: skip
            if holds_live:
                with_live_key.append(gateway.get("id"))
            if gateway.get("enabled") and gateway.get("id") not in BY_HAND:
                if (holds_live or holds_any) and not in_test:
                    risky.append(gateway.get("id"))
                elif holds_live:
                    one_tick.append(gateway.get("id"))
                elif not in_test:
                    unknown.append(gateway.get("id"))
        names = _some(sorted(str(g.get("id")) for g in on)) or "none"
        if risky:
            report.wrong("C2", f"A buyer could be charged real money: {_some(risky)} is switched on, holds a key and is not shown to be "
                         f"in test mode. Switched on: {names}.")  # fmt: skip
        elif unknown:
            report.look("C2", f"Switched on with no key in it and no test mode to read: {_some(unknown)}. A method where staff confirm the "
                        f"money by hand is fine; a person reads what each does. Switched on: {names}.")  # fmt: skip
        else:
            report.fine("C2", f"No payment method that moves money by itself is switched on outside its test mode. Switched on: {names}.")
        # What a buyer may choose can be less than what is switched on: a plugin of the copy can hold a method back.
        basket = copy.get(STORE + "cart")
        offered = basket.json().get("payment_methods") if basket.status == 200 and isinstance(basket.json(), dict) else None
        if isinstance(offered, list):
            report.note(f"With an empty basket the checkout offers a visitor: {_some(sorted(str(m) for m in offered)) or 'nothing'}. "
                        "A method can hide itself until there is something to pay for.")  # fmt: skip
        else:
            report.note(f"What the checkout offers a visitor was not read: {_why_not(basket)}.")

        idle = sorted(str(g) for g in with_live_key if g not in risky and g not in one_tick)
        if one_tick:
            also = f" Switched off, but holding one too: {_some(idle)}." if idle else ""
            report.wrong("C3", f"In test mode, but what looks like a live key is kept beside it: {_some(one_tick)}. One tick in its settings "
                         f"and a tester charges real money. Take the key out.{also}")  # fmt: skip
        elif idle:
            report.look("C3", f"Switched off, but still holding what looks like a live key: {_some(idle)}. Take the keys out.")
        else:
            report.fine("C3", "No payment method holds what looks like a live key.")

    # Who is told.
    allowed = urllib.parse.urlsplit(args.erpnext).netloc.lower() if args.erpnext else None
    hooks, read = [], True
    for state in ("active", "paused", "disabled"):
        rows = copy.get(API + "webhooks", keyed=True, status=state, per_page=100).json()
        if not isinstance(rows, list):
            read = False
            break
        hooks += [(state, str(row.get("topic")), urllib.parse.urlsplit(str(row.get("delivery_url"))).netloc.lower()) for row in rows]
    if not read:
        report.not_run("C4", "The webhooks did not come.")
    else:
        active = [h for h in hooks if h[0] == "active"]
        strangers = sorted({f"{topic} to {host}" for _, topic, host in active if host != allowed})
        if strangers:
            report.wrong("C4", f"{len(strangers)} webhooks are switched on and tell somebody other than staging ERPNext: {_some(strangers)}.")
        else:
            to = f", all {len(active)} to staging ERPNext" if active else ""
            report.fine("C4", f"No webhook tells anybody but staging ERPNext ({len(active)} switched on{to}; {len(hooks) - len(active)} kept switched off).")

    groups = copy.get(API + "settings", keyed=True).json()
    if not isinstance(groups, list):
        report.not_run("C5", "WooCommerce's e-mails were not read.")
    else:
        on = 0
        mails = [str(g.get("id")) for g in groups if str(g.get("id", "")).startswith("email_")]
        for group in mails:
            options = copy.get(API + f"settings/{group}", keyed=True).json()
            on += any(o.get("id") == "enabled" and o.get("value") == "yes" for o in options if isinstance(o, dict)) if isinstance(options, list) else 0
        blocks = sorted(str(row.get("plugin")) for row in (status.get("dropins_mu_plugins") or {}).get("mu_plugins") or [])
        report.look("C5", f"{on} of WooCommerce's {len(mails)} e-mails are switched on. Whether mail is stopped below them cannot be "
                    "seen from outside. Proof: one test order with an address ending in .test, and the record of the mail that was stopped.")  # fmt: skip
        report.note(f"Must-use plugins on the copy: {_some(blocks) or 'none'}")

    zones = copy.get(API + "shipping/zones", keyed=True).json()
    if not isinstance(zones, list):
        report.not_run("C6", "The delivery choices did not come.")
    else:
        ways = set()
        for zone in sorted({0} | {z.get("id") for z in zones if isinstance(z, dict) and isinstance(z.get("id"), int)}):
            methods = copy.get(API + f"shipping/zones/{zone}/methods", keyed=True).json()
            ways |= {str(m.get("method_id")) for m in methods if isinstance(m, dict) and m.get("enabled")} if isinstance(methods, list) else set()
        others = sorted(ways - OWN_DELIVERY)
        if others:
            report.look("C6", f"Delivery choices at the checkout that are not WooCommerce's own: {_some(others)}. "
                        "Their makers confirm that no real courier, rider or message is called from the copy.")  # fmt: skip
        else:
            report.fine("C6", f"The checkout offers only WooCommerce's own delivery choices ({_some(sorted(ways)) or 'none'}), which call nobody.")

    # Orders: how many, and which of them are tests.
    newest = copy.get(API + "orders", keyed=True, per_page=1, orderby="id", order="desc")
    orders, highest = newest.total, None
    if isinstance(newest.json(), list) and newest.json():
        highest = newest.json()[0].get("id")
    customers = copy.get(API + "customers", keyed=True, per_page=1, role="all").total
    if orders is None:
        report.not_run("C7", "The orders were not counted.")
    else:
        report.look("C7", f"The copy holds {orders} orders and {customers if customers is not None else 'an unknown number of'} "
                    f"accounts. Highest order number: {highest}.")  # fmt: skip
        if args.copied_at:
            since = copy.get(API + "orders", keyed=True, per_page=1, after=args.copied_at).total
            report.note(f"Orders placed on the copy since {args.copied_at}: {since if since is not None else 'not read'}. "
                        "Only those are test orders: no older order is completed, refunded, cancelled or re-sent.")  # fmt: skip
    if args.above is not None:
        newest_product = copy.get(API + "products", keyed=True, per_page=1, orderby="id", order="desc", status="any").json()
        product_id = newest_product[0].get("id") if isinstance(newest_product, list) and newest_product else None
        own_numbers = isinstance(newest.json(), list) and newest.json() and str(newest.json()[0].get("number")) != str(highest)
        reached = max([n for n in (highest, product_id) if isinstance(n, int)], default=None)
        if own_numbers:
            report.look("C8", f"This shop numbers its orders by a rule of its own (the newest order's number is not its row number). "
                        f"A person reads whether the next order's number is above {args.above}.")  # fmt: skip
        elif reached is None:
            report.not_run("C8", "The copy's newest order and product were not read, so its next order number is not known.")
        elif reached > args.above:
            report.fine("C8", f"A new order gets a number above {args.above}: the copy's rows are already numbered up to at least {reached}.")
        elif orders == 0:
            report.look("C8", f"The copy holds no order, and its newest product is numbered {reached}, so its next order number can't be told from here. "
                        f"A person reads the number of the first new order before ERPNext reads any: it has to be above {args.above}.")  # fmt: skip
        else:
            report.wrong("C8", f"A new order could get a number at or below {args.above}, which ERPNext already holds for another order: "
                         f"the newest order and product seen are numbered {reached}.")  # fmt: skip
    totals = copy.get(API + "reports/orders/totals", keyed=True).json()
    if isinstance(totals, list):
        waiting = {str(row.get("slug")): row.get("total") for row in totals if row.get("slug") in ("pending", "processing", "on-hold") and row.get("total")}
        if waiting:
            report.note("Orders still open: " + ", ".join(f"{n} {state}" for state, n in sorted(waiting.items())))
    return _facts(status, orders, customers)


# ---------------------------------------------------------------- facts: keep, and hold two shops' against each other


def keep(facts, folder, name):
    folder = Path(folder).expanduser().resolve()
    for place in (folder, *folder.parents):
        if (place / ".git").exists():
            raise Refused(f"{folder} is inside a git repository. What runs on a shop is not kept there.")
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = folder / name
    path.write_text(json.dumps(facts, indent=1, sort_keys=True, default=str), encoding="utf-8")
    os.chmod(path, 0o600)
    return path


def compare(first, second, out):
    """Hold two shops' facts against each other. Returns how many lines differ."""
    one, two = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (first, second))
    lines = []
    for name in sorted(set(one) | set(two)):
        a, b = one.get(name), two.get(name)
        if a == b:
            continue
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(set(a) | set(b)):
                if a.get(key) != b.get(key):
                    def say(value):
                        return "not there" if value is None else (value.get("version") if isinstance(value, dict) else value)
                    lines.append(f"{name}, {key}: {say(a.get(key))} | {say(b.get(key))}")
        elif isinstance(a, list) and isinstance(b, list):
            lines.append(f"{name}: only in the first {sorted(set(a) - set(b))} | only in the second {sorted(set(b) - set(a))}")
        else:
            lines.append(f"{name}: {a} | {b}")
    print(f"{len(lines)} lines differ (first | second)." if lines else "The two are the same in everything kept.", file=out)
    for line in lines:
        print("  " + line, file=out)
    return len(lines)


# ---------------------------------------------------------------- D. what a signed-in browser called


def addresses_in(path):
    """The addresses in a file that a walk in a browser left: a HAR file, or a list with an address on each line."""
    text = Path(path).expanduser().read_text(encoding="utf-8-sig", errors="replace")
    try:
        entries = json.loads(text)["log"]["entries"]
        words = [str(entry["request"]["url"]) for entry in entries if isinstance(entry, dict) and isinstance(entry.get("request"), dict)]
    except (ValueError, KeyError, TypeError):
        words = [word.strip("\"'<>,;()[]") for line in text.splitlines() for word in line.split()]
    # Only what went over the network: a picture written into the page itself (data:) called nobody.
    return [word for word in words if re.match(r"(?i)(https?|wss?)://", word)]


def called(copy, live, files, report):
    """What the browser of a signed-in person called while they walked the copy. Nobody is asked anything here."""
    report.part("D. What a signed-in browser called while a person walked the copy")
    addresses = [address for path in files for address in addresses_in(path)]
    if not addresses:
        report.not_run("D1", "No address was found in what was given with --called: a file the browser saved (HAR), or a list with one address on a line.")
        return
    live_place = (live.host + live.path).rstrip("/") + "/" if live else None
    own, to_live, through_live, reporters, payers, others = 0, {}, 0, {}, set(), {}
    for address in addresses:
        parts = urllib.parse.urlsplit(address)
        host, path = parts.netloc.lower().rsplit("@", 1)[-1], parts.path
        place = host + path
        if live and host in (live.host, "www." + live.host) and (path.rstrip("/") + "/").startswith(live.path.rstrip("/") + "/") \
                and not copy.same_place(address):
            kind = "pictures" if path.lower().endswith(PICTURE_FILES) else "scripts" if path.lower().endswith(".js") else \
                "styles and fonts" if path.lower().endswith((".css", ".woff", ".woff2", ".ttf")) else "pages and requests"
            to_live[kind] = to_live.get(kind, 0) + 1
            continue
        if host == copy.host:
            own += 1
            continue
        name = next((name for name, mark in REPORTERS.items() if mark in place), None)
        if name:
            reporters[name] = reporters.get(name, 0) + 1
            continue
        if live_place and path.lstrip("/").lower().startswith((live_place, "www." + live_place)):
            through_live += 1  # a picture service that fetches the file from the live shop
            continue
        payers.update(name for name, mark in PAYS.items() if host == mark or host.endswith("." + mark))
        others[host] = others.get(host, 0) + 1

    report.fine("D1", f"{len(addresses)} calls were read: {own} to the copy itself, {len(addresses) - own} to others.")
    if to_live or through_live:
        kinds = ", ".join(f"{n} {kind}" for kind, n in sorted(to_live.items()))
        service = f"{through_live} through a picture service that fetches the live shop's files" if through_live else ""
        report.wrong("D2", "While it showed the copy's pages the browser called the LIVE shop: " + "; ".join(x for x in (kinds, service) if x) + ".")
    else:
        report.fine("D2", "No call went to the live shop." if live else "No --live address was given, so calls to the live shop are among the other hosts (D4).")
    if reporters:
        report.wrong("D3", "The copy's pages reported this visit to: " + ", ".join(f"{name} ({n})" for name, n in sorted(reporters.items()))
                     + ". A staging visit, and a practice order, is counted as a real one.")  # fmt: skip
    else:
        report.fine("D3", "No call went to the usual counters and advertisers.")
    if others:
        by_calls = sorted(others.items(), key=lambda item: (-item[1], item[0]))
        report.look("D4", "Other hosts the pages called, with how often: " + _some([f"{host} ({n})" for host, n in by_calls], most=30)
                    + ". A person says for each whose it is and whether a staging page may call it.")  # fmt: skip
        if payers:
            report.note(f"Among them a payment provider's own scripts or pages: {_some(sorted(payers))}. Loading them moves no money; "
                        "whether the method could charge is what C2 says.")  # fmt: skip
    else:
        report.fine("D4", "The pages called nobody but the copy itself.")


# ---------------------------------------------------------------- the run


def run(args, out=sys.stdout, key=None, secret=None, let_in=None):
    if args.compare:
        compare(*args.compare, out)
        return 0
    if args.facts_of:
        shop = Door(args.facts_of, ca=args.ca, pause=args.pause)
        shop.give_key(key, secret)
        index = shop.get("/wp-json/").json()
        if not isinstance(index, dict) or not shop.same_place(index.get("home")):
            raise Refused("The shop that answers at this address does not name it as its own. No key was sent.")
        status = shop.get(API + "system_status", keyed=True, _fields=STATUS_FIELDS).json()
        if not isinstance(status, dict) or "environment" not in status:
            raise Refused("The shop did not give its status. It needs a Read key of an administrator.")
        orders = shop.get(API + "orders", keyed=True, per_page=1).total
        customers = shop.get(API + "customers", keyed=True, per_page=1, role="all").total
        print(f"Kept: {keep(_facts(status, orders, customers), args.facts or '.', args.name or 'facts.json')}", file=out)
        return 0
    if not args.copy:
        raise Refused("Give --copy with the copy's address.")
    copy = Door(args.copy, ca=args.ca, pause=args.pause)
    live = Door(args.live, ca=args.ca, pause=args.live_pause, waits=(), slow=args.live_slow, patience=30) if args.live else None
    if live and (live.host, live.path) == (copy.host, copy.path):
        raise Refused("--copy and --live are the same address. A copy has an address of its own.")
    report = Report(out)
    if args.called:
        print(f"Reading what a browser called on the copy at {copy.address}. Neither shop is asked anything.", file=out)
        called(copy, live, args.called, report)
        c = report.counts
        print(f"\n{sum(c.values())} checks: {c['fine']} fine, {c['WRONG']} WRONG, {c['LOOK']} for a person to look at, {c['NOT RUN']} not run.", file=out)
        return 1 if c["WRONG"] else 0
    print(f"Checking the copy at {copy.address}" + (f" against the live shop at {live.address}" if live else ""), file=out)

    key_may_go, index, shown = stands_alone(copy, live, report, key=None if args.no_key else (key, secret), let_in=let_in)
    if key_may_go and not args.no_key:
        copy.give_key(key, secret)
    compared = same_as_live(copy, live, index, args.sample, report)
    pictures(copy, live, compared or shown, 20, report)
    in_the_data(copy, live, [p["id"] for p in compared if p.get("id")], args.sample, report)

    facts = None
    if args.no_key:
        report.part("C. Inside the copy, with a key made on the copy")
        report.not_run("C1", "--no-key: nothing inside the copy was read.")
    elif not key_may_go:
        report.part("C. Inside the copy, with a key made on the copy")
        report.not_run("C1", "No key was sent, because the shop that answers did not name this address as its own (A2).")
    else:
        facts = inside(copy, args, report)
    if facts and args.facts:
        print(f"\nWhat runs on the copy is kept in {keep(facts, args.facts, args.name or 'facts_copy.json')}", file=out)
    elif facts:
        print(f"\nOn the copy: WordPress {facts['WordPress']}, WooCommerce {facts['WooCommerce']}, PHP {facts['PHP']}, theme "
              f"{facts['theme']['name']} {facts['theme']['version']}, {len(facts['plugins switched on'])} plugins switched on. "
              "--facts keeps the whole list.", file=out)  # fmt: skip

    c = report.counts
    print(f"\n{sum(c.values())} checks: {c['fine']} fine, {c['WRONG']} WRONG, {c['LOOK']} for a person to look at, {c['NOT RUN']} not run. "
          f"Asked the copy {copy.asked} times" + (f" and the live shop {live.asked} times" if live else "") + ", each time with GET.", file=out)  # fmt: skip
    return 1 if c["WRONG"] else 0


def arguments(argv=None):
    parser = argparse.ArgumentParser(description="Check a fresh copy of a live WooCommerce shop from outside. It only asks.")
    parser.add_argument("--copy", help="the copy's address")
    parser.add_argument("--live", help="the live shop's address; read as a visitor, never with a key")
    parser.add_argument("--erpnext", help="the one ERPNext address a webhook of the copy may tell")
    parser.add_argument("--copied-at", help="the moment the live shop was read, like 2026-12-27T15:00:00, to count orders placed since")
    parser.add_argument("--above", type=int, help="the highest order number ERPNext already holds for this connection: a new order must get a higher one")
    parser.add_argument("--sample", type=int, default=3, help="pages of ten products compared one by one (default 3)")
    parser.add_argument("--no-key", action="store_true", help="only what a visitor can read")
    parser.add_argument("--let-in", action="store_true",
                        help="the web server in front of the copy asks for a name and a password: they are asked for without showing "
                             "them, or read from COPY_NAME and COPY_PASSWORD")
    parser.add_argument("--facts", help="a private folder for the list of what runs on the shop")
    parser.add_argument("--name", help="the file's name in --facts")
    parser.add_argument("--facts-of", help="keep the facts of one shop, with a Read key typed by its owner; nothing else is read")
    parser.add_argument("--compare", nargs=2, metavar="FACTS", help="hold two facts files against each other")
    parser.add_argument("--called", nargs="+", metavar="FILE",
                        help="what a signed-in browser called on a walk of the copy: a HAR file, or a list with one address on a line; "
                             "with --copy and --live; neither shop is asked anything")
    parser.add_argument("--pause", type=float, default=0.3, help="seconds between two questions to the copy")
    parser.add_argument("--live-pause", type=float, default=5.0, help="seconds between two questions to the live shop (default 5)")
    parser.add_argument("--live-slow", type=float, default=10.0,
                        help="the live shop is asked nothing more once one answer takes longer than this many seconds (default 10)")
    parser.add_argument("--ca", help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def main(argv=None):
    args = arguments(argv)
    try:
        key = secret = let_in = None
        if args.let_in and args.copy and not args.compare and not args.called:
            let_in = (os.environ.get("COPY_NAME") or getpass.getpass("Name that lets a person in to the copy (not shown): "),
                      os.environ.get("COPY_PASSWORD") or getpass.getpass("Its password (not shown): "))  # fmt: skip
        if not args.compare and not args.called and not args.no_key and (args.copy or args.facts_of):
            key = os.environ.get("WOO_KEY") or getpass.getpass("Consumer key (made on the shop that is asked; not shown): ")
            secret = os.environ.get("WOO_SECRET") or getpass.getpass("Consumer secret (not shown): ")
        return run(args, key=key, secret=secret, let_in=let_in)
    except Refused as refused:
        print(f"Refused: {refused}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
