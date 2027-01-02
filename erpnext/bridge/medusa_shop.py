"""One more shop on a Medusa store: our side of it, for a company that sells there itself.

The owner, 2 Jan 2027: a company gets a storefront of its own on the Medusa server that other shops use
already. Medusa's team makes the company and the sales channel there (`add-company.ts`, `new-shop.ts`);
this makes what ERPNext, the PIM and the store app need beside it, for any company and any shop:

  1. the Sales Channel, so that every order says which shop it came from;
  2. the PIM Sales Surface, where staff say which products the shop sells;
  3. on the Store Connection: the line under Sales Channel for Each Medusa Sales Channel, the line under
     Which Company Each Sales Surface Sells For, and the line under Who Sells in Each Shop.

It looks at Medusa first, and refuses before it writes anything when the shop there is not ready: no
such sales channel, no usable stock location of the company, a location that is not linked to the
channel, a channel that lists another company, or accounts that are missing for the company's orders.
What it reads there it only reads.

It switches nothing on, sends nothing, changes no line that is there, and touches no product, price or
stock. A line that is there with another value is listed for a person. A second run changes nothing.

Run from the bench's `sites` folder, as plain Python (never with bench console), after a backup:

        ../env/bin/python /path/to/medusa_shop.py <site> --connection <Store Connection> \
            --channel sc_... --company "<Company>" --sales-channel "<name in ERPNext>" \
            --surface <code> --surface-name "<name for staff>" --price-list "<selling price list>"
        (the same with --apply, then once more without: 0 changes)

The price list holds what the customer pays, tax inside, in the currency of the company's books: an
order in another currency waits for a person. `--country` (default Ghana) is the country whose words
for a product the shop shows.

Way back: take the three lines off the connection, and switch the surface off in the PIM.
Exit codes: 0 finished; 1 refused or failed, nothing written; 2 finished with things listed for a person.
"""

import re
import sys

CONNECTION = "Bridge Store Connection"
CHANNEL = "Sales Channel"
SURFACE = "PIM Sales Surface"
NEEDED = ("connection", "channel", "company", "sales-channel", "surface", "surface-name", "price-list")


def say(text):
    print(text, flush=True)


class Run:
    def __init__(self, apply):
        self.apply, self.changes, self.right, self.notes = apply, 0, 0, 0

    def change(self, text):
        self.changes += 1
        say(f"  {text}: {'made' if self.apply else 'would be made'}")

    def ok(self, text):
        self.right += 1
        say(f"  {text}: already right")

    def note(self, text):
        self.notes += 1
        say(f"  LOOK: {text}")


# ---------------------------------------------------------------- decisions (no database)


def parse(argv):
    opts, rest, apply = {"country": "Ghana"}, [], False
    words = iter(argv)
    for word in words:
        if word == "--apply":
            apply = True
        elif word.startswith("--") and word[2:] in (*NEEDED, "country"):
            value = next(words, "")
            if not value.strip() or value.startswith("--"):
                raise SystemExit(f"{word} needs a value")
            opts[word[2:]] = " ".join(value.split())
        elif word.startswith("--"):
            raise SystemExit(f"unknown option {word}\n{__doc__}")
        else:
            rest.append(word)
    missing = [f"--{key}" for key in NEEDED if key not in opts]
    if len(rest) != 1 or missing:
        raise SystemExit(f"missing: {', '.join(missing) or 'the site'}\n{__doc__}")
    if not re.fullmatch(r"sc_[0-9A-Za-z]+", opts["channel"]):
        raise SystemExit("--channel is Medusa's own id of the sales channel, which starts with sc_")
    if not re.fullmatch(r"[a-z][a-z0-9_]{1,59}", opts["surface"]):
        raise SystemExit("--surface is a code: small letters, digits and _, and it stays for good")
    return rest[0], opts, apply


def not_ready(channel, company, channels, locations, setting):
    """Why the shop at Medusa cannot sell for this company yet, in words.

    channels: {id: name}. locations: [{name, company, word, problem, channels, delivery_account}], as the
    store app reads them. setting: the store's channel_companies, {channel id: [short words]}."""
    if channel not in channels:
        return [f"Medusa has no sales channel {channel}. Staging and production have different ids."]
    own = [row for row in locations if row["company"] == company]
    if not own:
        return [f"no stock location at Medusa names the company {company}. Medusa's team runs add-company first."]
    why = [row["problem"] for row in own if row["problem"]]
    usable = [row for row in own if not row["problem"] and row["word"]]
    if not usable:
        return why or [f"the stock location of {company} has no short word (metadata.company)."]
    if len(usable) > 1:
        return [f"{len(usable)} stock locations stand for {company}: {', '.join(row['name'] for row in usable)}."]
    place = usable[0]
    listed = [str(word).lower() for word in setting.get(channel) or []]
    if place["word"] not in listed:
        why.append(f"the sales channel {channels[channel]} does not list {place['word']} (the store's channel_companies).")
    if others := [word for word in listed if word != place["word"]]:
        why.append(f"the sales channel {channels[channel]} also sells {', '.join(others)}: it is not this company's own shop.")
    if channel not in place["channels"]:
        why.append(f"the stock location {place['name']} is not linked to the sales channel, so nothing would be in stock there.")
    if strangers := [row["name"] for row in locations if row is not place and channel in row["channels"]]:
        why.append(f"the sales channel is also linked to {', '.join(strangers)}: one basket would be split over two places.")
    return why


def line_plan(rows, wanted, keys):
    """What to do with one line of a table: ("add" | "right" | "differs", the line that is there).

    keys: the fields that say which line it is; every other field of `wanted` is then compared."""
    for row in rows:
        if all((row.get(key) or "") == wanted[key] for key in keys):
            same = all((row.get(key) or "") == value for key, value in wanted.items())
            return ("right" if same else "differs"), row
    return "add", None


# ---------------------------------------------------------------- the site


def read_medusa(store):
    from cetech_commerce_bridge.medusa.client import MedusaClient
    from cetech_commerce_bridge.medusa.locations import describe

    client = MedusaClient(store)
    channels = {row["id"]: row.get("name") or row["id"] for row in client.sales_channels()}
    linked = client.location_channels()
    locations = []
    for row in client.stock_locations():
        place = describe(row)
        locations.append(
            {
                "name": place.name,
                "company": place.company,
                "word": place.company_key,
                "problem": place.problem,
                "delivery_account": place.delivery_account,
                "channels": sorted(linked.get(row.get("id")) or []),
            }
        )
    return channels, locations, (client.store().get("metadata") or {}).get("channel_companies") or {}


def check_erpnext(opts):
    """What ERPNext itself lacks for the shop: nothing is written while there is any."""
    import frappe

    why = []
    connection = frappe.db.get_value(CONNECTION, opts["connection"], ["store_kind", "delivery_account"], as_dict=True)
    if not connection:
        raise SystemExit(f"REFUSED: there is no Store Connection {opts['connection']}. Nothing written.")
    if connection.store_kind != "medusa":
        raise SystemExit(f"REFUSED: {opts['connection']} is not a Medusa store. Nothing written.")
    books = frappe.db.get_value("Company", opts["company"], "default_currency")
    if not books:
        why.append(f"there is no Company {opts['company']}.")
    prices = frappe.db.get_value("Price List", opts["price-list"], ["currency", "selling", "enabled"], as_dict=True)
    if not prices or not prices.selling or not prices.enabled:
        why.append(f"{opts['price-list']} is not an enabled selling price list.")
    elif books and prices.currency != books:
        why.append(f"{opts['price-list']} is in {prices.currency}, and {opts['company']} keeps its books in {books}.")
    if not frappe.db.exists("Country", opts["country"]):
        why.append(f"there is no Country {opts['country']}.")
    return why


def check_accounts(run, opts, locations):
    """Without these an order of the shop waits for a person; the shop itself can be set up before."""
    import frappe

    from cetech_commerce_bridge.medusa.tax_lines import tax_accounts

    company = opts["company"]
    place = next(row for row in locations if row["company"] == company and not row["problem"])
    general = frappe.db.get_value(CONNECTION, opts["connection"], "delivery_account")
    if not place["delivery_account"] and frappe.db.get_value("Account", general or "", "company") != company:
        run.note(
            f"an order with a delivery charge waits for a person: the stock location {place['name']} names no "
            f"erpnext_delivery_account of {company} (Medusa's set-location-erpnext)."
        )
    if not tax_accounts(company):
        run.note(f"{company} has no sales tax set up (erpnext/tax/company_tax.py), so its orders have no tax accounts.")
    paid = frappe.get_all("Bridge Payment Account", filters={"parent": opts["connection"]}, pluck="account")
    if not any(frappe.db.get_value("Account", account, "company") == company for account in paid):
        run.note(f"no payment method on the connection has an account of {company}: its payments are entered by hand.")


def ensure_channel(run, name):
    import frappe

    if frappe.db.exists(CHANNEL, name):
        return run.ok(f"Sales Channel {name}")
    run.change(f"Sales Channel {name}")
    if run.apply:
        frappe.get_doc({"doctype": CHANNEL, "channel_name": name}).insert()


def ensure_surface(run, opts):
    import frappe

    there = frappe.db.get_value(SURFACE, opts["surface"], ["external_instance", "enabled", "sells_in_country"], as_dict=True)
    if not there:
        run.change(f"PIM Sales Surface {opts['surface']} ({opts['surface-name']})")
        if run.apply:
            frappe.get_doc(
                {
                    "doctype": SURFACE,
                    "surface_code": opts["surface"],
                    "surface_name": opts["surface-name"],
                    "external_instance": opts["connection"],
                    "surface_kind": "Ecommerce",
                    "enabled": 1,
                    "transactional": 1,
                    "sells_in_country": opts["country"],
                    "allowed_audiences": [{"audience": "retail"}],
                }
            ).insert()
        return
    if there.external_instance != opts["connection"]:
        raise SystemExit(f"REFUSED: the surface {opts['surface']} belongs to {there.external_instance}. Nothing written.")
    if not there.enabled:
        run.note(f"the PIM Sales Surface {opts['surface']} is switched off. A PIM Manager switches it on.")
    elif there.sells_in_country != opts["country"]:
        run.note(f"the PIM Sales Surface {opts['surface']} says it sells in {there.sells_in_country or 'no country'}.")
    else:
        run.ok(f"PIM Sales Surface {opts['surface']}")


def ensure_lines(run, opts):
    import frappe

    connection = frappe.get_doc(CONNECTION, opts["connection"])
    shop = {"medusa_sales_channel": opts["channel"], "sales_channel": opts["sales-channel"], "sales_surface": opts["surface"]}
    sells = {"sales_surface": opts["surface"], "company": opts["company"]}
    seller = {
        "medusa_sales_channel": opts["channel"],
        "sales_surface": opts["surface"],
        "company": opts["company"],
        "price_list": opts["price-list"],
    }
    added = False
    for table, label, wanted, keys in (
        ("medusa_channels", "Sales Channel for Each Medusa Sales Channel", shop, ("medusa_sales_channel",)),
        ("medusa_surfaces", "Which Company Each Sales Surface Sells For", sells, ("sales_surface",)),
        ("medusa_sellers", "Who Sells in Each Shop", seller, ("medusa_sales_channel", "sales_surface", "company")),
    ):
        what, there = line_plan(connection.get(table) or [], wanted, keys)
        said = f"{label}: {', '.join(wanted.values())}"
        if what == "right":
            run.ok(said)
        elif what == "differs":
            now = ", ".join(str(there.get(key) or "nothing") for key in wanted)
            run.note(f"{label} has another line for this shop ({now}). It is left: a System Manager decides.")
        else:
            run.change(said)
            connection.append(table, wanted)
            added = True
    if added and run.apply:
        connection.save()


def run_all(run, opts):
    say("The shop at Medusa (reading only)")
    why = check_erpnext(opts)
    channels, locations, setting = read_medusa(opts["connection"])
    why += not_ready(opts["channel"], opts["company"], channels, locations, setting)
    if why:
        raise SystemExit("REFUSED, nothing written:\n" + "\n".join(f"  - {reason}" for reason in why))
    say(f"  {channels[opts['channel']]} is ready, and sells for {opts['company']} alone")
    say("ERPNext and the PIM")
    ensure_channel(run, opts["sales-channel"])
    ensure_surface(run, opts)
    say(f"Store Connection {opts['connection']}")
    ensure_lines(run, opts)
    say("What the first order needs")
    check_accounts(run, opts, locations)


def main():
    site, opts, apply = parse(sys.argv[1:])
    import frappe

    frappe.init(site=site, sites_path=".")
    frappe.connect()
    frappe.set_user("Administrator")
    run = Run(apply)
    try:
        say(f"site {site}: {'APPLY' if apply else 'DRY RUN (reading only)'}")
        try:
            run_all(run, opts)
        except SystemExit:
            frappe.db.rollback()
            raise
        except Exception as error:  # noqa: BLE001 - any failure: roll back and say so
            frappe.db.rollback()
            say(f"FAILED: {type(error).__name__}: {str(error)[:300]}")
            say("Nothing from this run was kept.")
            raise SystemExit(1) from None
        if apply:
            frappe.db.commit()
        else:
            frappe.db.rollback()
        say(f"{'Applied' if apply else 'Dry run'}: {run.changes} changes, {run.right} already right, {run.notes} for a person.")
        if run.notes:
            raise SystemExit(2)
    finally:
        frappe.destroy()


if __name__ == "__main__":
    main()
