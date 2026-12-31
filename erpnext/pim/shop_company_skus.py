"""Give every item in a shop the SKU of the company that sells it there.

Frank, 31 Dec 2026: the PIM SKU tells apart the same item sold by different companies, on the same or
on different storefronts. The PIM keeps such a code for each company (PIM Company SKU, its decision
D73) and gives it at the press General details are done, to the owner of the goods only. A product
made before that press, or sold by a company that does not own it, has none, and a shop can only be
told what is there. This fills them in, for every shop at once, WooCommerce and Medusa alike.

Who sells is read from the site, never guessed:

- a Medusa store: Which Company Each Sales Surface Sells For, and Who Sells in Each Shop;
- a WooCommerce store: the one company its orders are booked for, its market's first.

What gets a code: each version whose listing for that shop is switched on and has been approved once.
The PIM gives the code itself (its own counter, one code for a company and version, for good). A PIM
that keeps a code for each pack too (after 0.44.0) gives those in the same step, also for packs of a
version that has its code already; they are counted on a line of their own.

What it never does: change or switch on a code that is there, change a product, an Item, a price or
an approval, or send anything to a shop. A code that a person switched off stays off and is listed.
A code is never given twice and never taken back, so read the dry run before --apply.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/shop_company_skus.py <site>                    # dry run
        ../env/bin/python /path/to/shop_company_skus.py <site> --store <connection>   # one shop only
        ../env/bin/python /path/to/shop_company_skus.py <site> --apply

A second run gives nothing. It writes in groups of 100, so a run that was stopped is simply started
again. Exit codes: 0 finished; 1 failed or not ready; 2 finished with lines listed for a person.
"""

import sys

CONNECTION = "Bridge Store Connection"
SURFACE = "PIM Sales Surface"
CODES = "PIM Company SKU"
PACK_CODES = "PIM Company Pack SKU"
GROUP = 100
SHOWN = 20


def say(text):
    print(text, flush=True)


def parse(argv):
    args, store, apply = [], None, False
    it = iter(argv)
    for arg in it:
        if arg == "--apply":
            apply = True
        elif arg == "--store":
            store = next(it, None)
            if not store or store.startswith("--"):
                raise SystemExit("--store needs the name of a store connection")
        elif arg.startswith("--"):
            raise SystemExit(f"unknown option {arg}")
        else:
            args.append(arg)
    if len(args) != 1:
        raise SystemExit("usage: shop_company_skus.py <site> [--store <connection>] [--apply]")
    return args[0], store, apply


def shorten(names):
    names = sorted(names)
    more = len(names) - SHOWN
    return ", ".join(names[:SHOWN]) + (f" and {more} more" if more > 0 else "")


def plan(sells, listings, versions, codes):
    """What each (surface, company) lacks.

    ``sells``: (surface, company) pairs. ``listings``: rows with sales_surface, sku, approved.
    ``versions``: {PIM SKU: enabled}. ``codes``: {(PIM SKU, company): enabled}.
    Returns (one row of counts for each pair, the (PIM SKU, company) pairs to give, those switched off)."""
    on = {}
    for row in listings:
        on.setdefault(row["sales_surface"], {}).setdefault(row["sku"], False)
        on[row["sales_surface"]][row["sku"]] |= bool(row["approved"])
    counts, give, off = [], {}, set()
    for surface, company in dict.fromkeys(sells):
        count = {"surface": surface, "company": company, "listed": 0, "have": 0, "give": 0, "off": 0, "waiting": 0, "unknown": 0}
        for sku, approved in sorted(on.get(surface, {}).items(), key=lambda pair: str(pair[0])):
            count["listed"] += 1
            pair = (sku, company)
            if pair in codes:
                count["have" if codes[pair] else "off"] += 1
                if not codes[pair]:
                    off.add(pair)
            elif not versions.get(sku):
                count["unknown"] += 1
            elif not approved:
                count["waiting"] += 1
            else:
                count["give"] += 1
                give[pair] = None
        counts.append(count)
    return counts, list(give), off


def packs_to_give(versions, offers, given, codes):
    """[(pack, company)] without a code, for the (PIM SKU, company) pairs that sell and are not switched off.

    ``offers``: {PIM SKU: [its packs of several units]}. ``given``: (pack, company) pairs that have one."""
    return [
        (pack, company)
        for sku, company in dict.fromkeys(versions)
        if codes.get((sku, company), True)
        for pack in offers.get(sku, ())
        if (pack, company) not in given
    ]


def packs_of(frappe, skus):
    """({PIM SKU: [packs]}, {(pack, company)}), or ({}, set()) with a PIM that has no codes for packs."""
    if not frappe.db.exists("DocType", PACK_CODES):
        return {}, set()
    from cetech_pim.services.sku_codes import is_single_unit

    offers = {}
    for row in frappe.get_all("PIM Sellable Offer", filters={"enabled": 1}, fields=["name", "sku", "quantity"], order_by="name", limit=0):
        if row.sku in skus and not is_single_unit(row):
            offers.setdefault(row.sku, []).append(row.name)
    return offers, set(frappe.get_all(PACK_CODES, fields=["sellable_offer", "company"], as_list=True, limit=0))


def who_sells(frappe, only=None):
    """[(connection, surface, company)], and a line for each shop whose seller is not known."""
    from cetech_commerce_bridge.markets import store_values

    found, unknown = [], []
    for store in frappe.get_all(CONNECTION, filters={"name": only} if only else {}, fields=["name", "store_kind"], order_by="name"):
        if store.store_kind == "medusa":
            rows = []
            for table, surface in (("Bridge Medusa Surface", "sales_surface"), ("Bridge Medusa Seller", "sales_surface")):
                rows += frappe.get_all(
                    table,
                    filters={"parent": store.name, "parenttype": CONNECTION},
                    fields=[f"{surface} as surface", "company"],
                    order_by="idx",
                )
            pairs = [(row.surface, row.company) for row in rows if row.surface and row.company]
        else:
            company = store_values(store.name, ["order_company"], as_dict=True).get("order_company")
            surfaces = frappe.get_all(SURFACE, filters={"external_instance": store.name, "enabled": 1}, pluck="name", order_by="name")
            pairs = [(surface, company) for surface in surfaces] if company else []
        if not pairs:
            unknown.append(f"{store.name}: no sales surface with a company that sells there")
        found += [(store.name, *pair) for pair in dict.fromkeys(pairs)]
    return found, unknown


def main(argv):
    site, only, apply = parse(argv)
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    try:
        if not frappe.db.exists("DocType", CODES):
            raise ValueError("the PIM here has no company SKUs yet; it must be 0.37.0 or later")
        if only and not frappe.db.exists(CONNECTION, only):
            raise ValueError(f"there is no store connection {only}")
        from cetech_pim.services.company_skus import company_sku

        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
        sells, listed = who_sells(frappe, only)
        surfaces = sorted({surface for _store, surface, _company in sells})
        listings = [
            {"sales_surface": row.sales_surface, "sku": row.sku, "approved": row.approved_on}
            for row in frappe.get_all(
                "PIM Listing",
                filters={"enabled": 1, "sku": ["is", "set"], "sales_surface": ["in", surfaces or [""]]},
                fields=["sales_surface", "sku", "approved_on"],
                limit=0,
            )
        ]
        versions = dict(frappe.get_all("PIM SKU", fields=["name", "enabled"], as_list=True, limit=0))
        codes = {(row.sku, row.company): bool(row.enabled) for row in frappe.get_all(CODES, fields=["sku", "company", "enabled"], limit=0)}
        counts, give, off = plan([(surface, company) for _store, surface, company in sells], listings, versions, codes)
        for count in counts:
            shops = ", ".join(sorted({store for store, surface, company in sells if (surface, company) == (count["surface"], count["company"])}))
            say(
                f"{shops} / {count['surface']} / {count['company']}: {count['listed']} versions; "
                f"{count['have']} have the company's SKU, {count['give']} {'get' if apply else 'would get'} one, "
                f"{count['waiting']} never approved yet, {count['off']} switched off, {count['unknown']} whose version is switched off or gone"
            )
        if off:
            listed.append(f"{len(off)} company SKUs were switched off by a person and stay off: " + shorten(f"{sku} ({company})" for sku, company in off))
        for line in listed:
            say(f"LISTED: {line}")
        # Every version that a company sells here and that has a code or gets one now.
        sold = give + [
            (row["sku"], company)
            for _store, surface, company in sells
            for row in listings
            if row["sales_surface"] == surface and codes.get((row["sku"], company))
        ]
        offers, have = packs_of(frappe, {sku for sku, _company in sold})
        packs = packs_to_give(sold, offers, have, codes)
        if offers:
            say(f"packs of these versions: {len(packs)} {'get' if apply else 'would get'} a company's SKU of their own")
        of_pack = {pack: sku for sku, names in offers.items() for pack in names}
        steps = list(dict.fromkeys(give + [(of_pack[pack], company) for pack, company in packs]))
        given = 0
        if apply:
            for start in range(0, len(steps), GROUP):
                for sku, company in steps[start : start + GROUP]:
                    company_sku(sku, company, make=True)
                    given += 1
                frappe.db.commit()
        else:
            frappe.db.rollback()
        say(f"{len(give)} company SKUs for versions and {len(packs)} for packs " + (f"given ({given} steps)." if apply else "to give. Nothing was written."))
        return 2 if listed else 0
    except Exception as error:  # noqa: BLE001 - one line for the person running it
        frappe.db.rollback()
        say(f"FAILED: {error}; whole groups of {GROUP} written before this stay, start it again")
        return 1
    finally:
        frappe.destroy()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
