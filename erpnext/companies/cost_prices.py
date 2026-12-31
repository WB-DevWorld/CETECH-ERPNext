"""Price a business's goods by one rule: landed cost + markup + tax (Frank, 25 Dec 2026).

For CETECH Ghana: landed cost x 1.30 (markup) x 1.20 (VAT 15%, NHIL 2.5%, GETFund 2.5%), in GHS. The
rule lives in the PIM's ItemProduct Pricing (decision D71); this script sets it up for one business,
works every Item out, and writes a list of prices before and after for a person to read.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/cost_prices.py <site> --out /private/list.csv            # dry run
        ../env/bin/python /path/to/cost_prices.py <site> --out /private/list.csv --apply

What it does, in this order:

1. Checks: the PIM has D71, the price list is in the company's currency, and the company's sales tax
   template adds up to --tax percent. If not, it stops. The price list holds prices WITH the tax.
2. The company's general Pricing Policy gets the markup and the price list. It is made when missing.
3. --keep <list.csv> (column item_code): these Items get "Keep This Item's Price As It Is".
4. Every Item with a cost is worked out.
5. --work-back: an Item with a price and no cost gets the cost that price comes from, marked "Worked
   back from the price". It is no real cost, and no price changes by it.
   With --only <list.csv> (column item_code) steps 5 and 6 and the list are about these Items alone.
6. --put-on: the worked-out prices are put on, up and down, except for the Items that are kept.
   --follow: from now on, prices follow the cost by themselves.

Neither --put-on nor --follow: no price changes. Without --apply nothing at all is kept, but the list
is what --apply would give. The list holds costs and margins: keep it private. Nothing secret, no
cost and no price is printed.

Options: --company (CETECH Ghana), --price-list (Standard Selling (incl. VAT)), --markup (30),
--tax (20). Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished, and some Items
have no price that follows the rule yet (most often: no cost).
"""

import csv
import sys

OPTIONS = {
    "--company": "CETECH Ghana",
    "--price-list": "Standard Selling (incl. VAT)",
    "--markup": "30",
    "--tax": "20",
    "--out": None,
    "--keep": None,
    "--only": None,
}
SWITCHES = ("--apply", "--work-back", "--put-on", "--follow")
COLUMNS = (
    "item_code", "item_name", "item_group", "state", "price_before", "price_after", "landed_cost",
    "how_the_cost_is_known", "markup", "price_before_tax", "tax", "worked_out_price", "price_is_kept", "also_missing",
)
AT_ONCE = 200


def say(text):
    print(text, flush=True)


def parse(argv):
    args, chosen, on = [], dict(OPTIONS), set()
    it = iter(argv)
    for arg in it:
        if arg in SWITCHES:
            on.add(arg)
        elif arg in OPTIONS:
            chosen[arg] = next(it, None)
            if not chosen[arg]:
                raise SystemExit(f"{arg} needs a value")
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    if len(args) != 1 or not chosen["--out"]:
        raise SystemExit("usage: cost_prices.py <site> --out <list.csv> [options] [--apply]")
    for name in ("--markup", "--tax"):
        try:
            chosen[name] = float(chosen[name])
        except ValueError:
            raise SystemExit(f"{name} needs a number") from None
        if not 0 <= chosen[name] < 1000:
            raise SystemExit(f"{name} is out of range")
    return args[0], chosen, on


def read_codes(lines, name="--keep"):
    """The item codes of a list. Raises ValueError in plain words."""
    reader = csv.DictReader(lines)
    if "item_code" not in (reader.fieldnames or []):
        raise ValueError(f"the {name} list needs the column item_code")
    codes = [(row.get("item_code") or "").strip() for row in reader]
    codes = list(dict.fromkeys(code for code in codes if code))
    if not codes:
        raise ValueError(f"the {name} list is empty")
    return codes


def list_row(now, price_before):
    """One line of the list, from the PIM's row for an Item and its price at the start."""
    return {
        "item_code": now.get("item_code"),
        "item_name": now.get("item_name"),
        "item_group": now.get("item_group"),
        "state": now.get("state"),
        "price_before": price_before,
        "price_after": now.get("price_now"),
        "landed_cost": now.get("landed_cost"),
        "how_the_cost_is_known": now.get("cost_basis"),
        "markup": now.get("markup"),
        "price_before_tax": now.get("before_tax"),
        "tax": now.get("tax"),
        "worked_out_price": now.get("worked_out"),
        "price_is_kept": "yes" if now.get("kept") else "",
        "also_missing": now.get("not_ready"),
    }


def in_parts(codes, size=AT_ONCE):
    return [codes[start : start + size] for start in range(0, len(codes), size)]


def rule_of(policy, price_list):
    """What this script sets on a policy, to say truthfully whether a run changed it."""
    line = next((row for row in policy.price_lists if row.price_list == price_list), None)
    return (
        policy.company,
        int(policy.enabled or 0),
        policy.margin_basis,
        float(policy.retail_margin or 0),
        policy.get("apply_floor"),
        (line.kind, int(line.prices_include_vat or 0)) if line else None,
    )


def set_policy(frappe, engine, company, price_list, markup, follow):
    names = frappe.get_all(
        "Pricing Policy", filters={"company": company, "item_group": ["is", "not set"], "enabled": 1}, pluck="name"
    )
    policy = frappe.get_doc("Pricing Policy", names[0]) if names else frappe.new_doc("Pricing Policy")
    before = rule_of(policy, price_list)
    policy.update({"company": company, "enabled": 1, "margin_basis": engine.ON_TOP, "retail_margin": markup})
    line = next((row for row in policy.price_lists if row.price_list == price_list), None)
    if not line:
        line = policy.append("price_lists", {"price_list": price_list})
    line.update({"kind": "Retail", "prices_include_vat": 1})
    if follow:
        policy.apply_floor = engine.APPLY_AND_FOLLOW
    policy.save(ignore_permissions=True)
    if not names:
        return policy, "made"
    return policy, "as it was" if rule_of(policy, price_list) == before else "changed"


def main(argv):
    site, chosen, on = parse(argv)
    company, price_list = chosen["--company"], chosen["--price-list"]
    apply = "--apply" in on
    try:
        lists = {"--keep": [], "--only": []}
        for name in lists:
            if chosen[name]:
                with open(chosen[name], encoding="utf-8-sig", newline="") as handle:
                    lists[name] = read_codes(handle, name)
        keep, only = lists["--keep"], set(lists["--only"])
    except (OSError, ValueError) as error:
        say(f"FAILED: {error}; nothing written")
        return 1
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    try:
        frappe.set_user("Administrator")
        if not frappe.db.exists("DocType", "Item Landed Cost"):
            raise ValueError("this site's PIM has no prices from the landed cost yet (decision D71): update it first")
        from cetech_pim.itemproduct_pricing import catalogue, engine

        for doctype, name in (("Company", company), ("Price List", price_list)):
            if not frappe.db.exists(doctype, name):
                raise ValueError(f"no {doctype} called {name}")
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (nothing is kept)'}; {company}; {price_list}")
        view = {"price_list": price_list, "company": company}
        before = {row.item_code: row.price_now for row in catalogue.look(view)}

        # Kept Items first, so that a policy that follows the cost never touches them.
        for name, codes in lists.items():
            unknown = [code for code in codes if not frappe.db.exists("Item", code)]
            if unknown:
                raise ValueError(f"{len(unknown)} codes of the {name} list are no Items, the first is {unknown[0]}")
        for code in keep:
            frappe.db.set_value("Item", code, engine.KEEP_PRICE, 1)
        say(f"Items whose price is kept as it is: {len(keep)}")

        # The tax is checked before the policy is saved: saving it may already set prices.
        rate = engine.vat_rate(frappe._dict(company=company))
        if abs(rate - chosen["--tax"]) > 0.001:
            raise ValueError(f"the sales tax template of {company} adds {rate:g}%, not {chosen['--tax']:g}%: see ../tax/README.md")
        policy, state = set_policy(frappe, engine, company, price_list, chosen["--markup"], "--follow" in on)
        say(f"pricing policy: {state}; markup {chosen['--markup']:g}% on the cost, tax {rate:g}%")
        if policy.extra_percent or policy.extra_amount:
            say("NOTE: this policy also adds an extra cost before the markup; empty those two boxes for the plain rule")
        failed = engine.refresh_many(engine.items_of_policy(policy))

        rows = [row for row in catalogue.look(view) if not only or row.item_code in only]
        if only:
            say(f"only these Items: {len(only)}; {len(only) - len(rows)} of them are not sold")
        if "--work-back" in on:
            codes = [row.item_code for row in rows if row.state == catalogue.NO_COST and row.price_now]
            made = sum(catalogue.work_costs_back(part, price_list)["made"] for part in in_parts(codes))
            say(f"costs worked back from today's price: {made} of {len(codes)}")
        if "--put-on" in on:
            codes = [row.item_code for row in rows if row.state in catalogue.TO_PUT_ON and not row.kept]
            answers = [catalogue.put_prices(part, price_list) for part in in_parts(codes)]
            say(f"prices put on: {sum(a['changed'] for a in answers)}; refused: {sum(a['failed'] for a in answers)}")
        rows = [row for row in catalogue.look(view) if not only or row.item_code in only]

        with open(chosen["--out"], "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, COLUMNS)
            writer.writeheader()
            writer.writerows(list_row(row, before.get(row.item_code)) for row in rows)
        changed = sum(1 for row in rows if row.price_now != before.get(row.item_code))
        say(f"Items that are sold: {len(rows)}; prices {'changed' if apply else 'that would change'}: {changed}")
        for state in catalogue.STATES:
            count = sum(1 for row in rows if row.state == state)
            if count:
                say(f"  {state}: {count}")
        if failed:
            say(f"Items that could not be worked out: {len(failed)}")
        if apply:
            frappe.db.commit()
            say("Written.")
        else:
            frappe.db.rollback()
            say("Nothing was written on the site.")
        return 0 if not failed and all(row.state == catalogue.RIGHT or row.kept for row in rows) else 2
    except Exception as error:  # noqa: BLE001 - one line for the person running it, nothing kept
        frappe.db.rollback()
        say(f"FAILED: {error}; nothing written")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
