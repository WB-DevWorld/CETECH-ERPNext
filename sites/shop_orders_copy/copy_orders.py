"""Keep a copy of a WooCommerce shop's orders, with a Read key. It only asks; nothing at the shop is changed.

Why. Before a shop's orders are removed (a restart, a move to another shop), the business still needs them: for
refunds and returns, for customers who ask, and for the accounts. The shop's own backup is the first copy. This
makes a second one that needs no WordPress to open: one line of JSON for each order as the shop gives it, tables
that a spreadsheet opens, and the counts and sums to check it by.

    WOO_KEY=... WOO_SECRET=... python copy_orders.py https://shop.example/path --out /a/private/folder
    python copy_orders.py --check /a/private/folder/orders_copy_20261227_101500

The key and its secret are read from WOO_KEY and WOO_SECRET, or asked for without showing them. They are not
taken as arguments, which other programs on the machine can read, and they are written nowhere.

What it keeps, in a new folder `orders_copy_<day>_<time>` under --out:

    orders.jsonl      every order that is not in the shop's bin, as the shop's API gives it
    binned.jsonl      the orders in the shop's bin
    refunds.jsonl     every refund of an order that has any, with its lines
    notes.jsonl       with --notes: the notes on each order (one question to the shop for each order: slow)
    customers.jsonl   every customer account, with what other plugins keep on it (a wholesale group, say)
    coupons.jsonl     every coupon
    orders.csv, order_lines.csv, refunds.csv    the same for a spreadsheet
    SUMMARY.json      counts, sums by month and by state, how the orders were made (the checkout, the shop's
                      admin, a till, another program), how many are sales at the shop's own till, by the
                      till's mark, the first and last order, each file's sha256

The files hold customers' names, addresses and phone numbers. So --out is refused inside a git repository, the
folder is made for its owner alone, and nothing but counts is printed.

It ends with 0 when every count agrees with what the shop said it has, 1 when one does not, 2 when it was
refused. Python's own library is all it needs.
"""

import argparse
import base64
import csv
import getpass
import hashlib
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

API = "/wp-json/wc/v3/"
PAGE = 100
AGAIN = (429, 500, 502, 503, 504)
WAITS = (5, 15, 45, 120)
LOCAL = ("127.0.0.1", "localhost")
FORMULA = ("=", "+", "-", "@", "\t", "\r")
# How a shop's own till marks a sale. WooCommerce's Point of Sale writes a word in the order's `created_via`; the
# plugin Vitepos leaves that empty and writes a hidden field of the order with the value that says yes. The store
# app leaves such sales out of its reading by the same two lists (TILL_MARKS and TILL_FIELDS in
# cetech_commerce_bridge/woocommerce/orders.py): keep these in step with them.
TILL_WORDS = frozenset({"pos-rest-api"})
TILL_FIELDS = {"_is_vitepos": "y"}

ORDER_COLUMNS = [
    "number", "id", "status", "date_created", "date_paid", "date_completed", "customer_id", "billing_name",
    "billing_company", "billing_email", "billing_phone", "billing_address", "shipping_name", "shipping_address",
    "currency", "total", "total_tax", "shipping_total", "discount_total", "refunded", "payment_method",
    "payment_method_title", "transaction_id", "customer_note",
]  # fmt: skip
LINE_COLUMNS = ["order_number", "order_id", "kind", "line_id", "product_id", "variation_id", "sku", "name",
                "quantity", "subtotal", "total", "total_tax"]  # fmt: skip
REFUND_COLUMNS = ["order_id", "refund_id", "date_created", "amount", "reason", "refunded_by", "refunded_payment"]


class Refused(Exception):
    """Something this program will not do, or the shop would not; the words are for a person."""


class _NoOtherAddress(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        to = urllib.parse.urlsplit(newurl)
        raise Refused(
            f"The shop sent this program on to another address ({to.scheme}://{to.netloc}). "
            "Give the shop's own address, so that the key goes nowhere else."
        )


class Shop:
    def __init__(self, address, key, secret, ca=None, pause=0.3, waits=None):
        address = address.rstrip("/")
        parts = urllib.parse.urlsplit(address)
        if parts.scheme != "https" and not (parts.scheme == "http" and parts.hostname in LOCAL):
            raise Refused("The shop's address must begin with https://, or the key would travel in the open.")
        if not key or not secret:
            raise Refused("No key: set WOO_KEY and WOO_SECRET, or type them when asked.")
        self.address = address
        self.base = address + API
        self.auth = "Basic " + base64.b64encode(f"{key}:{secret}".encode()).decode()
        handlers = [_NoOtherAddress()]
        if parts.scheme == "https":
            handlers.append(urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=ca)))
        self.opener = urllib.request.build_opener(*handlers)
        self.pause, self.waits, self.asked = pause, WAITS if waits is None else waits, 0

    def get(self, path, **params):
        """One question to the shop. Only ever GET."""
        url = self.base + path + ("?" + urllib.parse.urlencode(params) if params else "")
        request = urllib.request.Request(
            url,
            method="GET",
            headers={"Authorization": self.auth, "Accept": "application/json", "User-Agent": "shop-orders-copy"},
        )
        for wait in (*self.waits, None):
            time.sleep(self.pause)
            self.asked += 1
            try:
                with self.opener.open(request, timeout=90) as answer:
                    status, headers, body = answer.status, answer.headers, answer.read()
            except urllib.error.HTTPError as error:
                status, headers, body = error.code, error.headers, error.read()
            except (urllib.error.URLError, TimeoutError) as error:
                if wait is None:
                    raise Refused(f"The shop could not be reached: {getattr(error, 'reason', error)}") from None
                time.sleep(wait)
                continue
            if status == 200:
                try:
                    return json.loads(body), headers
                except ValueError:
                    raise Refused(f"The shop's answer for {path} is not what its API gives. Nothing more was asked.") from None
            if headers.get("cf-mitigated") or (status == 403 and b"Just a moment" in body[:3000]):
                raise Refused(
                    "The service that guards the shop answered with a challenge page in place of the shop. "
                    "Its owner has to let this machine's address through to the shop's WooCommerce API addresses."
                )
            if status in (401, 403):
                raise Refused(
                    f"The shop refused the key for {path} (HTTP {status}). It needs a key made for Read, "
                    "of a user who may see orders and customers: an administrator or a shop manager."
                )
            if status in AGAIN and wait is not None:
                time.sleep(_seconds(headers.get("Retry-After"), wait))
                continue
            raise Refused(f"The shop answered HTTP {status} for {path}. Nothing more was asked.")
        raise Refused(f"The shop did not answer for {path}.")

    def every(self, path, **params):
        """Each record of a list, lowest number first, then what the shop said the list holds."""
        page, seen = 1, set()
        while True:
            records, headers = self.get(path, per_page=PAGE, page=page, orderby="id", order="asc", **params)
            if not isinstance(records, list):
                raise Refused(f"The shop's answer for {path} is not a list. Nothing more was asked.")
            for record in records:
                if record.get("id") in seen:
                    continue
                seen.add(record.get("id"))
                yield record
            pages = int(headers.get("X-WP-TotalPages") or 0)
            if not records or page >= pages:
                self.said = int(headers.get("X-WP-Total") or len(seen))
                return
            page += 1


def _seconds(text, otherwise):
    try:
        return min(float(text), 300.0)
    except (TypeError, ValueError):
        return otherwise


def _amount(text):
    try:
        return Decimal(str(text or "0"))
    except InvalidOperation:
        return Decimal("0")


def _cell(value):
    """A cell a spreadsheet shows as typed: what a customer wrote is never run as a formula."""
    if value is None:
        return ""
    text = str(value)
    return "'" + text if text.startswith(FORMULA) else text


def _name(part):
    return " ".join(x for x in (part.get("first_name"), part.get("last_name")) if x)


def _place(part):
    keys = ("address_1", "address_2", "city", "state", "postcode", "country")
    return ", ".join(str(part[k]) for k in keys if part.get(k))


def order_row(order):
    billing, shipping = order.get("billing") or {}, order.get("shipping") or {}
    refunded = sum((_amount(r.get("total")) for r in order.get("refunds") or []), Decimal("0"))
    return {
        "number": order.get("number") or order.get("id"),
        "id": order.get("id"),
        "status": order.get("status"),
        "date_created": order.get("date_created"),
        "date_paid": order.get("date_paid"),
        "date_completed": order.get("date_completed"),
        "customer_id": order.get("customer_id"),
        "billing_name": _name(billing),
        "billing_company": billing.get("company"),
        "billing_email": billing.get("email"),
        "billing_phone": billing.get("phone"),
        "billing_address": _place(billing),
        "shipping_name": _name(shipping),
        "shipping_address": _place(shipping),
        "currency": order.get("currency"),
        "total": order.get("total"),
        "total_tax": order.get("total_tax"),
        "shipping_total": order.get("shipping_total"),
        "discount_total": order.get("discount_total"),
        "refunded": str(-refunded) if refunded else "",
        "payment_method": order.get("payment_method"),
        "payment_method_title": order.get("payment_method_title"),
        "transaction_id": order.get("transaction_id"),
        "customer_note": order.get("customer_note"),
    }


def line_rows(order):
    first = {"order_number": order.get("number") or order.get("id"), "order_id": order.get("id")}
    for line in order.get("line_items") or []:
        yield {**first, "kind": "product", "line_id": line.get("id"), "product_id": line.get("product_id"),
               "variation_id": line.get("variation_id"), "sku": line.get("sku"), "name": line.get("name"),
               "quantity": line.get("quantity"), "subtotal": line.get("subtotal"), "total": line.get("total"),
               "total_tax": line.get("total_tax")}  # fmt: skip
    for kind, key, name in (("delivery", "shipping_lines", "method_title"), ("fee", "fee_lines", "name")):
        for line in order.get(key) or []:
            yield {**first, "kind": kind, "line_id": line.get("id"), "name": line.get(name),
                   "total": line.get("total"), "total_tax": line.get("total_tax")}  # fmt: skip


def till_mark(order):
    """The mark that says the shop made this order at its own till, or None."""
    made = str(order.get("created_via") or "").strip().lower()
    if made in TILL_WORDS:
        return made
    for field in order.get("meta_data") or []:
        if not isinstance(field, dict):
            continue
        name = str(field.get("key") or "").strip().lower()
        if name in TILL_FIELDS and str(field.get("value") or "").strip().lower() == TILL_FIELDS[name]:
            return name
    return None


class Sums:
    """What the summary says of the orders: enough for an accountant to see that the copy is whole."""

    def __init__(self):
        self.states = defaultdict(int)
        self.methods = defaultdict(int)
        self.made = defaultdict(int)
        self.tills = defaultdict(int)
        self.months = defaultdict(lambda: {"orders": 0, "total": Decimal("0"), "tax": Decimal("0")})
        self.refunded = defaultdict(lambda: Decimal("0"))
        self.first = self.last = None

    def add(self, order):
        self.states[order.get("status") or ""] += 1
        self.methods[order.get("payment_method") or "(none)"] += 1
        self.made[order.get("created_via") or "(not said)"] += 1
        if till_mark(order):
            self.tills[till_mark(order)] += 1
        key = f"{(order.get('date_created') or '')[:7]} {order.get('currency') or ''}".strip()
        month = self.months[key]
        month["orders"] += 1
        month["total"] += _amount(order.get("total"))
        month["tax"] += _amount(order.get("total_tax"))
        for refund in order.get("refunds") or []:
            self.refunded[order.get("currency") or ""] -= _amount(refund.get("total"))
        mark = {"id": order.get("id"), "number": order.get("number"), "date_created": order.get("date_created")}
        self.first = self.first or mark
        self.last = mark

    def told(self):
        return {
            "by_state": dict(sorted(self.states.items())),
            "by_payment_method": dict(sorted(self.methods.items())),
            "by_how_it_was_made": dict(sorted(self.made.items())),
            "sold_at_the_shops_own_till": dict(sorted(self.tills.items())),
            "by_month_and_currency": {
                k: {"orders": v["orders"], "total": str(v["total"]), "tax": str(v["tax"])}
                for k, v in sorted(self.months.items())
            },
            "refunded_by_currency": {k: str(v) for k, v in sorted(self.refunded.items())},
            "first_order": self.first,
            "last_order": self.last,
        }


def _private_folder(out):
    out = Path(out).expanduser().resolve()
    for folder in (out, *out.parents):
        if (folder / ".git").exists():
            raise Refused(f"{out} is inside a git repository ({folder}). Customers' details never go into one.")
    if not out.is_dir():
        raise Refused(f"{out} is not a folder. Make a private one first.")
    folder = out / ("orders_copy_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S"))
    folder.mkdir(mode=0o700)
    return folder


def _jsonl(folder, name):
    return open(folder / name, "w", encoding="utf-8", newline="\n")  # noqa: SIM115


def _table(folder, name, columns):
    handle = open(folder / name, "w", encoding="utf-8-sig", newline="")  # noqa: SIM115
    writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    return handle, writer


def _write(handle, record):
    handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")


def _files(folder):
    told = {}
    for path in sorted(folder.iterdir()):
        if path.name == "SUMMARY.json" or not path.is_file():
            continue
        digest, lines = hashlib.sha256(), 0
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
                lines += chunk.count(b"\n")
        told[path.name] = {"bytes": path.stat().st_size, "lines": lines, "sha256": digest.hexdigest()}
    return told


def copy(shop, out, notes=False, after=None, before=None, say=print):
    folder = _private_folder(out)
    between = {k: v for k, v in (("after", after), ("before", before)) if v}
    lists, sums, with_refunds, order_ids = {}, Sums(), [], []

    orders_table, orders_csv = _table(folder, "orders.csv", ORDER_COLUMNS)
    lines_table, lines_csv = _table(folder, "order_lines.csv", LINE_COLUMNS)
    with _jsonl(folder, "orders.jsonl") as kept, orders_table, lines_table:
        count = 0
        for order in shop.every("orders", status="any", **between):
            _write(kept, order)
            orders_csv.writerow({k: _cell(v) for k, v in order_row(order).items()})
            for row in line_rows(order):
                lines_csv.writerow({k: _cell(v) for k, v in row.items()})
            sums.add(order)
            order_ids.append(order.get("id"))
            if order.get("refunds"):
                with_refunds.append(order.get("id"))
            count += 1
            if count % 1000 == 0:
                say(f"  {count} orders so far")
        lists["orders"] = {"kept": count, "shop_said": shop.said}
    say(f"orders: {count} kept, the shop said {shop.said}")

    with _jsonl(folder, "binned.jsonl") as kept:
        count = 0
        for order in shop.every("orders", status="trash", **between):
            _write(kept, order)
            count += 1
        lists["orders_in_the_bin"] = {"kept": count, "shop_said": shop.said}
    say(f"orders in the bin: {count} kept, the shop said {shop.said}")

    refunds_table, refunds_csv = _table(folder, "refunds.csv", REFUND_COLUMNS)
    with _jsonl(folder, "refunds.jsonl") as kept, refunds_table:
        count = 0
        for order_id in with_refunds:
            for refund in shop.every(f"orders/{order_id}/refunds"):
                _write(kept, {"order_id": order_id, **refund})
                refunds_csv.writerow({k: _cell(v) for k, v in {
                    "order_id": order_id, "refund_id": refund.get("id"), "date_created": refund.get("date_created"),
                    "amount": refund.get("amount"), "reason": refund.get("reason"),
                    "refunded_by": refund.get("refunded_by"), "refunded_payment": refund.get("refunded_payment"),
                }.items()})  # fmt: skip
                count += 1
        expected = sum(1 for _ in _refund_marks(folder))
        lists["refunds"] = {"kept": count, "shop_said": expected}
    say(f"refunds: {count} kept, the orders name {expected}")

    if notes:
        with _jsonl(folder, "notes.jsonl") as kept:
            count = 0
            for order_id in order_ids:
                found, _ = shop.get(f"orders/{order_id}/notes")
                for note in found if isinstance(found, list) else []:
                    _write(kept, {"order_id": order_id, **note})
                    count += 1
            lists["notes"] = {"kept": count, "shop_said": count}
        say(f"notes: {count} kept")

    for name, path, params in (("customers", "customers", {"role": "all"}), ("coupons", "coupons", {})):
        with _jsonl(folder, f"{name}.jsonl") as kept:
            count = 0
            for record in shop.every(path, **params):
                _write(kept, record)
                count += 1
            lists[name] = {"kept": count, "shop_said": shop.said}
        say(f"{name}: {count} kept, the shop said {shop.said}")

    for told in lists.values():
        told["agrees"] = told["kept"] == told["shop_said"]
    summary = {
        "shop": shop.address,
        "made_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "only_orders": between or "all",
        "questions_asked": shop.asked,
        "lists": lists,
        "orders": sums.told(),
        "files": _files(folder),
    }
    with open(folder / "SUMMARY.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)
    for path in folder.iterdir():
        os.chmod(path, 0o600)
    return folder, summary


def _refund_marks(folder):
    """The refunds the orders themselves name: what the refunds file is checked against."""
    with open(folder / "orders.jsonl", encoding="utf-8") as handle:
        for line in handle:
            yield from json.loads(line).get("refunds") or []


def check(folder, say=print):
    """Is a copy still what it was when it was made? Reads the files again; asks the shop nothing."""
    folder = Path(folder)
    try:
        with open(folder / "SUMMARY.json", encoding="utf-8") as handle:
            summary = json.load(handle)
    except (OSError, ValueError):
        raise Refused(f"{folder} has no readable SUMMARY.json: it is not a copy made by this program.") from None
    now, then, right = _files(folder), summary.get("files") or {}, True
    for name in sorted(set(now) | set(then)):
        if name not in now:
            right = False
            say(f"  MISSING  {name}")
        elif name not in then:
            say(f"  extra    {name} (not part of the copy)")
        elif now[name]["sha256"] != then[name]["sha256"]:
            right = False
            say(f"  CHANGED  {name}")
        else:
            say(f"  whole    {name} ({now[name]['lines']} lines)")
    for name, told in (summary.get("lists") or {}).items():
        if not told.get("agrees"):
            right = False
            say(f"  SHORT    {name}: {told.get('kept')} kept, the shop said {told.get('shop_said')}")
    return right


def main(argv=None, say=print):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("shop", nargs="?", help="the shop's address, as a visitor opens it")
    parser.add_argument("--out", help="a private folder that exists; the copy gets a folder of its own in it")
    parser.add_argument("--check", metavar="FOLDER", help="read a copy again and say whether it is whole")
    parser.add_argument("--notes", action="store_true", help="also the notes on each order (slow)")
    parser.add_argument("--after", help="only orders placed after this moment, as 2026-01-01T00:00:00")
    parser.add_argument("--before", help="only orders placed before this moment")
    parser.add_argument("--ca", help="a certificate authority file, for a practice shop")
    parser.add_argument("--pause", type=float, default=0.3, help="seconds between two questions to the shop")
    args = parser.parse_args(argv)
    try:
        if args.check:
            right = check(args.check, say)
            say("The copy is whole." if right else "The copy is NOT whole.")
            return 0 if right else 1
        if not args.shop or not args.out:
            parser.error("give the shop's address and --out, or --check")
        key = os.environ.get("WOO_KEY") or getpass.getpass("Consumer key (not shown): ")
        secret = os.environ.get("WOO_SECRET") or getpass.getpass("Consumer secret (not shown): ")
        shop = Shop(args.shop, key.strip(), secret.strip(), ca=args.ca, pause=args.pause)
        folder, summary = copy(shop, args.out, notes=args.notes, after=args.after, before=args.before, say=say)
    except Refused as refused:
        say(f"Refused: {refused}")
        return 2
    short = [name for name, told in summary["lists"].items() if not told["agrees"]]
    say(f"Kept in {folder}")
    if short:
        say("NOT whole: " + ", ".join(short) + ". The shop changed while it was read, or stopped early. Run it again.")
        return 1
    say("Every count agrees with what the shop said it has.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
