"""Work the costs back from a web shop's live prices, and set them in ERPNext (Frank, 31 Dec 2026).

The web price is the final price: cost + markup + tax. So the cost behind it is known: with 30% and
20%, a price of 156.00 comes from a cost of 100.00. This script sets that cost on the Item each shop
product stands for, marked "Worked back from the price". From then on ERPNext holds the cost, the
markup and the tax, and gives the final price (decision D71 of the PIM, BD-72).

NO SELLING PRICE CHANGES, in ERPNext or at a shop. Real costs are never touched. Nothing is sent.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/web_costs.py <site> --prices web.csv --out /private/list.csv      # dry run
        ../env/bin/python /path/to/web_costs.py <site> --prices web.csv --out /private/list.csv --apply
        ../env/bin/python /path/to/web_costs.py <site> --take-back /private/list.csv [--apply]       # the way back

web.csv has one line for each thing a customer can put in the basket: product_id, size_id (empty for a
product without choices), sku, name, web_price, and two that may be empty: unit_doubt (why the shop may
sell another unit than ERPNext counts) and hold (why a person must look first: the line is only listed).

Which Item a line is, is asked of the store app, exactly as for a web order (--store: the connection).
A line gets no cost, and says why in the list, when: it is held; it has no price; no single Item can be
sold for it; the Item belongs to another company; two shop products with different prices lead to one
Item; or ERPNext's price for one stock unit is so far off (below half, above double), or missing while
the unit is in doubt, that the shop may sell a box of what ERPNext counts in pieces.

It also makes the company's Pricing Policy (cost_prices.py), lets estimates count, and names the company
for Items without an owner where the settings name none. The tax comes from the company's sales tax
template in ERPNext; --tax only checks it.

--apply writes <list>.way_back.json beside the list; the way back needs both. It leaves a cost that a
person changed since. Both files hold costs: keep them private. No cost and no price is printed.

Options: --store (woocommerce_cetech), --company (CETECH Ghana), --price-list (Standard Selling),
--markup (30), --tax (20). Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished,
and some lines wait for a person.
"""

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cost_prices import say, set_policy  # noqa: E402

OPTIONS = {
    "--store": "woocommerce_cetech",
    "--company": "CETECH Ghana",
    "--price-list": "Standard Selling",
    "--markup": "30",
    "--tax": "20",
    "--prices": None,
    "--out": None,
    "--take-back": None,
}
NEEDED = ("product_id", "size_id", "sku", "name", "web_price")
COLUMNS = (
    "product_id", "size_id", "name", "item_code", "stock_unit", "web_price", "pieces_in_one", "erpnext_price",
    "cost_before", "cost", "cost_basis", "price_worked_out", "done", "what", "erpnext_price_differs",
)
SET, SAME, REAL = "cost set", "had this cost", "has a real cost: left"
DONE = (SET, SAME, REAL)
SETTINGS = "ItemProduct Pricing Settings"


def parse(argv):
    args, chosen, apply = [], dict(OPTIONS), False
    it = iter(argv)
    for arg in it:
        if arg == "--apply":
            apply = True
        elif arg in OPTIONS:
            chosen[arg] = next(it, None)
            if not chosen[arg]:
                raise SystemExit(f"{arg} needs a value")
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    back = bool(chosen["--take-back"])
    if len(args) != 1 or (back == bool(chosen["--prices"])) or (not back and not chosen["--out"]):
        raise SystemExit("usage: web_costs.py <site> (--prices web.csv --out list.csv | --take-back list.csv) [--apply]")
    for name in ("--markup", "--tax"):
        try:
            chosen[name] = float(chosen[name])
        except ValueError:
            raise SystemExit(f"{name} needs a number") from None
    return args[0], chosen, apply


def number(text):
    try:
        value = float(str(text or "").replace(",", "").strip() or 0)
    except ValueError:
        return 0.0
    return value if value > 0 else 0.0


def read_prices(handle):
    reader = csv.DictReader(handle)
    missing = [name for name in NEEDED if name not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"the price list has no column {missing[0]}")
    rows, seen = [], set()
    for row in reader:
        key = (row["size_id"] or row["product_id"] or "").strip()
        if not key.isdigit():
            raise ValueError(f"line {reader.line_num}: no product number")
        if key in seen:
            raise ValueError(f"line {reader.line_num}: the number {key} stands there twice")
        seen.add(key)
        rows.append({name: (row.get(name) or "").strip() for name in (*NEEDED, "unit_doubt", "hold")})
    return rows


def why_unit(price, ours, doubt):
    """Why the shop may sell another unit than ERPNext counts, or None. price and ours: one stock unit."""
    if ours and abs(ours - price) < 0.005:
        return None
    if ours and not 0.5 <= price / ours <= 2:
        return "ERPNext's price for one unit is far from the web price: another unit, or a wrong price?"
    if doubt and not ours:
        return f"no ERPNext price to compare, and the unit is in doubt: {doubt}"
    if doubt:
        return f"the prices differ and the unit is in doubt: {doubt}"
    return None


def two_prices(lines):
    """The Items that shop lines lead to with different prices for one stock unit."""
    found = {}
    for item, price in lines:
        found.setdefault(item, set()).add(round(price, 4))
    return {item for item, prices in found.items() if len(prices) > 1}


def prepare(frappe, engine, chosen):
    """The rule, and the two settings it needs. Returns (policy, how it was before)."""
    company, price_list = chosen["--company"], chosen["--price-list"]
    rate = engine.vat_rate(frappe._dict(company=company))
    if abs(rate - chosen["--tax"]) > 0.001:
        raise ValueError(f"the sales tax template of {company} adds {rate:g}%, not {chosen['--tax']:g}%: see ../tax/README.md")
    was = {name: frappe.db.get_single_value(SETTINGS, name) for name in ("use_estimates", "default_company")}
    frappe.db.set_single_value(SETTINGS, "use_estimates", 1)
    # Items without an owner go by this company; ERPNext's own default company may be another one.
    if not was["default_company"]:
        frappe.db.set_single_value(SETTINGS, "default_company", company)
    elif was["default_company"] != company:
        say(f"NOTE: the settings give Items without an owner to {was['default_company']}, so they get no cost here")
    frappe.clear_document_cache(SETTINGS, SETTINGS)
    policy, state = set_policy(frappe, engine, company, price_list, chosen["--markup"], False)
    if policy.extra_percent or policy.extra_amount:
        raise ValueError("the pricing policy also adds an extra cost before the markup: empty those two boxes first")
    if policy.get("apply_floor") == engine.APPLY_AND_FOLLOW or engine.settings().apply_floor != engine.SHOW_ONLY:
        raise ValueError("prices follow the costs on this site already, so new costs would change prices: nothing done")
    say(f"pricing policy: {state}; markup {chosen['--markup']:g}% on the cost, tax {rate:g}% from ERPNext's tax template")
    was["policy_made"] = policy.name if state == "made" else None
    return policy, was


def other_owner(frappe, engine, item, company):
    if engine.item_company(item) != company:
        return True
    if item.get(engine.OWNER_FIELD):
        return False
    owners = {row.company for row in item.get("item_defaults") or [] if row.company}
    return bool(owners) and company not in owners


def set_costs(frappe, rows, chosen, was_after):
    from cetech_commerce_bridge.woocommerce.orders import _line_item

    from cetech_pim.itemproduct_pricing import catalogue, costs, engine

    company, price_list = chosen["--company"], chosen["--price-list"]
    policy, was = prepare(frappe, engine, chosen)
    was_after.update(was)
    ours = catalogue._prices(price_list)
    out = []
    for row in rows:
        line = {"product_id": row["product_id"], "variation_id": row["size_id"], "sku": row["sku"], "name": row["name"]}
        found = dict.fromkeys(COLUMNS, "")
        found.update(product_id=row["product_id"], size_id=row["size_id"], name=row["name"], web_price=row["web_price"])
        code, pieces = _line_item(chosen["--store"], line)
        price = number(row["web_price"])
        item = frappe.get_cached_doc("Item", code) if code else None
        pieces = float(pieces or 1)
        if item:
            found.update(item_code=code, stock_unit=item.stock_uom, pieces_in_one=pieces, erpnext_price=ours.get(code, ""))
        if row["hold"]:
            found["what"] = f"held: {row['hold']}"
        elif not price:
            found["what"] = "no web price"
        elif not item:
            found["what"] = "no single Item for this shop product"
        elif item.has_variants or item.disabled:
            found["what"] = "the Item is a template" if item.has_variants else "the Item is switched off"
        elif other_owner(frappe, engine, item, company):
            found["what"] = "the Item belongs to another company"
        else:
            found["what"] = why_unit(price / pieces, ours.get(code), row["unit_doubt"]) or ""
        found["unit_price"] = price / pieces
        out.append(found)
    doubled = two_prices((row["item_code"], row["unit_price"]) for row in out if not row["what"])
    done = {}
    for row in out:
        code, price = row["item_code"], row.pop("unit_price")
        if row["what"]:
            continue
        if code in doubled:
            row["what"] = "two shop products with different prices lead to this Item"
            continue
        row["erpnext_price_differs"] = "yes" if abs((ours.get(code) or 0) - price) >= 0.005 else ""
        if code in done:
            row.update(done[code])
            continue
        done[code] = one_cost(frappe, engine, costs, code, price, policy, price_list)
        row.update(done[code])
    return out


def one_cost(frappe, engine, costs, code, price, policy, price_list):
    item = frappe.get_cached_doc("Item", code)
    answer = dict(done="yes", cost_before="", what="")
    record = frappe.db.get_value(costs.RECORD, {"item_code": code}, ["name", "landed_cost", "cost_basis"], as_dict=True)
    now = costs.cost_of(item)
    worked_back = record and record.cost_basis == costs.WORKED_BACK
    if now.cost > 0 and not worked_back:
        answer.update(what=REAL, cost=now.cost, cost_basis=now.basis)
    else:
        rate, own_tax = engine.item_vat_rate(item, policy)
        if not rate and not own_tax:
            return dict(done="", what="no tax rate for this Item")
        cost = costs.cost_behind(price, policy.retail_margin, policy, rate, True)
        if worked_back and abs(record.landed_cost - cost) < 0.00001:
            answer["what"] = SAME
        else:
            if worked_back:
                answer["cost_before"] = record.landed_cost
                doc = frappe.get_doc(costs.RECORD, record.name)
            else:
                doc = frappe.new_doc(costs.RECORD)
                doc.update({"item_code": code, "cost_basis": costs.WORKED_BACK})
            doc.update(
                {
                    "total_typed": cost,
                    "cost_date": frappe.utils.nowdate(),
                    "source_note": f"Worked back from the web shop's price of {price:.2f}. Replace it with the real cost.",
                }
            )
            doc.save()
            answer["what"] = SET
        answer.update(cost=cost, cost_basis=costs.WORKED_BACK)
    answer["price_worked_out"] = frappe.db.get_value(engine.FLOOR, {"item_code": code, "price_list": price_list}, "floor_price")
    return answer


def take_back(frappe, rows, was):
    """Undo what --apply did. A cost that a person changed since stays."""
    from cetech_pim.itemproduct_pricing import costs, engine, history

    counts = {"taken away": 0, "put back": 0, "changed since, left": 0}
    seen = set()
    for row in rows:
        # Two shop products may stand for one Item: its cost is taken back once.
        if row["what"] != SET or row["item_code"] in seen:
            continue
        seen.add(row["item_code"])
        name = frappe.db.get_value(
            costs.RECORD, {"item_code": row["item_code"], "cost_basis": costs.WORKED_BACK}, ["name", "landed_cost", "company_currency"], as_dict=True
        )
        if not name or abs(name.landed_cost - float(row["cost"])) >= 0.00001:
            counts["changed since, left"] += 1
        elif row["cost_before"]:
            doc = frappe.get_doc(costs.RECORD, name.name)
            doc.total_typed = float(row["cost_before"])
            doc.save()
            counts["put back"] += 1
        else:
            # Not delete_doc: it leaves a background job for each record, and thousands fill the queue.
            code = row["item_code"]
            stock_uom = frappe.get_cached_value("Item", code, "stock_uom")
            frappe.db.delete(costs.RECORD, {"name": name.name})
            frappe.db.delete(engine.FLOOR, {"item_code": code})
            history.write(
                history.COST, code, name.landed_cost, 0, currency=name.company_currency, uom=stock_uom, reason="Web costs taken back"
            )
            engine.refresh_item_floors(code)
            counts["taken away"] += 1
    if was.get("policy_made") and frappe.db.exists(engine.POLICY, was["policy_made"]):
        frappe.db.set_value(engine.POLICY, was["policy_made"], "enabled", 0)
    for name in ("use_estimates", "default_company"):
        frappe.db.set_single_value(SETTINGS, name, was.get(name))
    frappe.clear_document_cache(SETTINGS, SETTINGS)
    return counts


def prices_now(frappe):
    """Every Item Price with the time it was last changed: the proof that none was touched."""
    return frappe.db.sql("select name, price_list_rate, modified from `tabItem Price` order by name")


def main(argv):
    site, chosen, apply = parse(argv)
    back = chosen["--take-back"]
    try:
        with open(back or chosen["--prices"], encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle)) if back else read_prices(handle)
        if back:
            with open(f"{back}.way_back.json", encoding="utf-8") as handle:
                was = json.load(handle)
            if not all("cost_before" in row and "what" in row for row in rows):
                raise ValueError("this is not a list written by web_costs.py")
        elif os.path.exists(f"{chosen['--out']}.way_back.json"):
            raise ValueError("this list was written by an earlier --apply and is its way back: choose another name for --out")
    except (OSError, ValueError) as error:
        say(f"FAILED: {error}; nothing written")
        return 1
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    try:
        frappe.set_user("Administrator")
        frappe.flags.mute_messages = True
        if not frappe.db.exists("DocType", "Item Landed Cost"):
            raise ValueError("this site's PIM has no prices from the landed cost yet (decision D71): update it first")
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (nothing is kept)'}")
        before, waiting = prices_now(frappe), 0
        if back:
            for what, count in take_back(frappe, rows, was).items():
                say(f"costs {what}: {count}")
        else:
            for doctype, name in (
                ("Company", chosen["--company"]),
                ("Price List", chosen["--price-list"]),
                ("Bridge Store Connection", chosen["--store"]),
            ):
                if not frappe.db.exists(doctype, name):
                    raise ValueError(f"no {doctype} called {name}")
            was = {}
            out = set_costs(frappe, rows, chosen, was)
            with open(chosen["--out"], "w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, COLUMNS)
                writer.writeheader()
                writer.writerows(out)
            waiting = tell(out)
        if prices_now(frappe) != before:
            raise ValueError("a selling price changed on the way")
        say(f"selling prices in ERPNext: {len(before)}, none changed")
        if not apply:
            frappe.db.rollback()
            say("Nothing was written on the site.")
        else:
            if not back:
                with open(f"{chosen['--out']}.way_back.json", "w", encoding="utf-8") as handle:
                    json.dump(was, handle)
            frappe.db.commit()
            say("Written.")
        frappe.clear_document_cache(SETTINGS, SETTINGS)
        return 2 if waiting else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        frappe.clear_document_cache(SETTINGS, SETTINGS)
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


def tell(out):
    say(f"shop lines: {len(out)}")
    counts = {}
    for row in out:
        reason = row["what"].split(":")[0]
        counts[reason] = counts.get(reason, 0) + 1
    for reason, count in sorted(counts.items(), key=lambda pair: -pair[1]):
        say(f"  {reason}: {count}")
    good = [row for row in out if row["done"]]
    off = sum(1 for row in good if row["what"] != REAL and abs(number(row["price_worked_out"]) * row["pieces_in_one"] - number(row["web_price"])) >= 0.01 * row["pieces_in_one"])
    say(f"costs that do not give the web price again: {off}")
    say(f"ERPNext price missing or different from the web price (not changed): {sum(1 for row in good if row['erpnext_price_differs'])}")
    return len(out) - len(good)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
