"""The toothbrush of the staff path: what a person needs on the practice site to walk a product from the
request to the hand-over as staff do, through the pages and not through functions.

The owner asked for the staff path to be proven with one made-up toothbrush that comes in two colours,
among enough look-alikes that the first row of a list is never the right one by luck (his tests A to G;
`docs/runbooks/STAFF_PATH_ON_STAGING.md` has them in short). This file puts those records on a practice
system that start.sh built. From the bench's `sites` folder:

    ../env/bin/python toothbrush.py <site> --this-is-a-test-site
    ../env/bin/python toothbrush.py <site> --this-is-a-test-site --again 2

It makes only what is missing, by name, so a second run changes nothing and a record a person has walked
on with is left as that person left it. A walk uses things up: the general details can be finished once,
and the carton can be received once. `--again` with a short word makes the five toothbrushes, their stock
items, the place their carton arrives at and its order a second time, with that word in every name.

What it makes, each by the login whose work it is and with the functions behind the pages:

- a kind of product with a colour choice, a kind without one, a category, and a second Editor;
- five toothbrushes of one family, each stopped at another point: only its name, photos only, general
  details done, the words for Ghana in English done, sent for checking. Each has a stock item for blue
  and one for green, kept in pieces, with a pack of 6 and a carton of 72;
- eight more products and one set of photos without a name, by the two Editors, that look like them;
- an empty warehouse where the first toothbrush's carton arrives, and the buyer's order for that carton;
- prices for the till, with none for one colour, and two quantity steps that end at 30 pieces;
- Ghana and Togo as places to write for, Togo in French, and the Matlao shop starting in Ghana, in English;
- a price list for a second company that sells in the same shop;
- the shop's delivery set-up for Ghana, where it is missing. None is made for Togo.

It ticks no box on a shop's connection and none in PIM Settings: every switch is as it was.
Everything typed below is made up. Refused: a site without `allow_tests`.
"""

import argparse
import io
import sys

import frappe
from prepare import OWNER, PRICES, SHOP, STORE, SUPPLIERS, WAREHOUSES, item, login, logins, make

FAMILY, PLAIN_FAMILY, COLOUR, CATEGORY = "j_toothbrush", "j_tooth_care", "j_colour", "j_tooth_care"
COLOURS = {"blue": (40, 110, 200), "green": (40, 160, 90)}
SHELF = WAREHOUSES[SHOP][0]  # where the till and the shops sell from
MATLAO, ENGLISH, FRENCH, GHANA, TOGO = "medusa_cb", "en-GH", "fr", "ghana", "togo"
SECOND_EDITOR = "editor_two"
# How far each of the five is taken. The first is the toothbrush of the proof.
MODELS = {"Classic": "name", "Compact": "photos", "Travel": "general", "Sensitive": "words", "Whitening": "sent"}
STEPS = ("name", "photos", "general", "words", "sent")
UNITS = {"stock_uom": "Piece", "purchase_uom": "Carton", "uoms": [{"uom": "Pack", "conversion_factor": 6}, {"uom": "Carton", "conversion_factor": 72}]}
PACKS = (("Pack of 6", 6, "Pack"), ("Carton of 72", 72, "Carton"))
PIECE, PACK, CARTON_COST = 6, 33, 216  # with tax at the till; what the supplier asks for a carton
STEPS_OF_PRICE = ((11, 20, 5), (21, 30, 10))  # from, to, percent off: the last step ends at 30 pieces
SECOND_PRICES = "Journeys second seller (incl. VAT)"
# name: who adds it, its kind, how far it is taken. Listed in the order they are made, which is the order
# of the lists from the bottom up.
LOOK_ALIKES = {
    "Journeys toothbrush Kids": ("editor", FAMILY, "name"),
    "Journeys toothbrush Charcoal": ("editor", FAMILY, "photos"),
    "Journeys toothpaste Classic": ("editor", PLAIN_FAMILY, "details"),
    "Journeys electric toothbrush": ("editor", PLAIN_FAMILY, "sent"),
    "Journeys toothbrush Bamboo": (SECOND_EDITOR, FAMILY, "name"),
    "Journeys toothbrush Classic Soft": (SECOND_EDITOR, FAMILY, "photos"),
    "Journeys tooth floss": (SECOND_EDITOR, PLAIN_FAMILY, "words_sent"),
    "Journeys toothbrush holder": (SECOND_EDITOR, PLAIN_FAMILY, "sent"),
}
NO_NAME_PHOTO = "journeys-photos-without-a-name.png"
PHRASES = (
    "soft toothbrush",
    "toothbrush for adults",
    "toothbrush pack of 6",
    "toothbrush carton wholesale",
    "blue toothbrush",
    "green toothbrush",
    "toothbrush medium bristles",
    "family toothbrush pack",
    "toothbrush for sensitive gums",
    "toothbrush price in cedis",
)


class Names:
    """Every name of one set of toothbrushes. With a word after --again, the word is in each of them."""

    def __init__(self, word=""):
        self.word = word.strip()
        self.arrivals = f"Journeys Toothbrush Arrivals{' ' + self.word if self.word else ''} - CB"

    def product(self, model):
        return " ".join(filter(None, ("Journeys toothbrush", model, self.word)))

    def code(self, model, colour):
        return f"J-TB{self.word.upper()}-{model[:3].upper()}-{colour.upper()}"


def as_the(name):
    frappe.set_user(login(name))


def keep():
    frappe.set_user("Administrator")
    frappe.db.commit()
    frappe.local.message_log = []


def said(what, name, made=True):
    print(("made:   " if made else "there:  ") + f"{what} {name}", flush=True)


# What the PIM needs before anybody can add a toothbrush
# ------------------------------------------------------


def words_of_the_pim():
    from cetech_pim.tests import factories as pim

    logins({SECOND_EDITOR: ["PIM Editor"]})
    if not frappe.db.exists("PIM Attribute", COLOUR):
        pim.make_attribute(COLOUR, "Colour", "journeys", "Select")
    for colour in COLOURS:
        if not option(colour):
            pim.make_option(COLOUR, colour, colour.title())
    if not frappe.db.exists("PIM Product Family", FAMILY):
        rows = [{"attribute": "j_material", "required": 1}, {"attribute": COLOUR, "variant_dimension": 1}]
        pim.make_family(FAMILY, "Journeys toothbrush", rows)
    if not frappe.db.exists("PIM Product Family", PLAIN_FAMILY):
        pim.make_family(PLAIN_FAMILY, "Journeys tooth care", [{"attribute": "j_material", "required": 1}])
    if not frappe.db.exists("PIM Category", CATEGORY):
        pim.make_category(CATEGORY, "Journeys tooth care")
    keep()


def option(colour):
    return frappe.db.get_value("PIM Attribute Option", {"attribute": COLOUR, "option_code": colour})


def places_and_the_shop():
    """Ghana and Togo as places a text is written for, Togo in French too, and the Matlao shop's words starting
    in Ghana, in English. A PIM Manager does both. A place or a start that a person has set is left alone."""
    from cetech_pim.tests import factories as pim

    pim.ensure_language(FRENCH, "Français")
    as_the("manager")
    for name, languages in ((GHANA, [ENGLISH]), (TOGO, [ENGLISH, FRENCH])):
        place = frappe.get_doc("PIM Place", name)
        missing = [locale for locale in languages if locale not in [row.locale for row in place.languages]]
        if place.enabled and not missing:
            continue
        place.enabled = 1
        for locale in missing:
            place.append("languages", {"locale": locale})
        place.save()
        said("place switched on", f"{name} ({', '.join(languages)})")
    shop = frappe.get_doc("PIM Sales Surface", MATLAO)
    if not shop.sells_in_country and not shop.shop_language:
        shop.update({"sells_in_country": "Ghana", "shop_language": ENGLISH})
        shop.save()
        said("the words of the shop start in", f"{MATLAO}: Ghana, {ENGLISH}")
    keep()


# Stock items, prices and where the carton arrives
# ------------------------------------------------


def stock_item(code, name, prices, barcodes=True, **more):
    """An ERPNext Item of the shop company, kept in pieces, with a pack of 6 and a carton of 72."""
    if frappe.db.exists("Item", code):
        return
    frappe.set_user("Administrator")
    codes = [{"barcode": f"{code}-P", "uom": "Piece"}, {"barcode": f"{code}-6", "uom": "Pack"}] if barcodes else []
    item(code, SHOP, {}, item_group="Products", barcodes=codes, **{**UNITS, **more})
    frappe.get_doc("Item", code).update({"item_name": name, "description": f"{name}. Made up for the practice system."}).save()
    for unit, price in prices.items():
        make("Item Price", item_code=code, price_list=PRICES, price_list_rate=price, uom=unit)
    keep()
    said("stock item", f"{code} ({', '.join(f'{unit} {price}' for unit, price in prices.items()) or 'no price'})")


def stock_items(names):
    """Two for each toothbrush. The green one of the first has no price: the till cannot sell it, and says so."""
    for model in MODELS:
        for colour in COLOURS:
            unpriced = model == "Classic" and colour == "green"
            prices = {} if unpriced else {"Piece": PIECE, "Pack": PACK}
            stock_item(names.code(model, colour), f"{names.product(model)}, {colour}", prices)


def arrivals(names):
    """A warehouse of the shop company that holds nothing: the first toothbrush's carton arrives here. It is no
    shop's shelf and no till sells from it, so what is counted in it is that carton and nothing else."""
    if frappe.db.exists("Warehouse", names.arrivals):
        return
    parent = frappe.db.get_value("Warehouse", SHELF, "parent_warehouse")
    # The type the suite's buying set-up gives the place where goods wait to be checked: the store app then
    # refuses it as a shop's shelf.
    kind = "Receiving" if frappe.db.exists("Warehouse Type", "Receiving") else None
    make("Warehouse", warehouse_name=names.arrivals.removesuffix(" - CB"), company=SHOP, parent_warehouse=parent, warehouse_type=kind)
    keep()
    said("empty warehouse", names.arrivals)


def carton_on_order(names):
    """The buyer's Purchase Order for one carton of the first toothbrush in blue, to arrive in the empty warehouse.
    It is submitted and nothing has come: the storekeeper's receipt is the walk's own work."""
    code = names.code("Classic", "blue")
    if frappe.db.exists("Purchase Order Item", {"item_code": code, "docstatus": 1}):
        return
    as_the("buyer")
    day = frappe.utils.add_days(frappe.utils.today(), 7)
    order = frappe.get_doc({"doctype": "Purchase Order", "company": SHOP, "supplier": SUPPLIERS[0], "schedule_date": day})
    order.append("items", {"item_code": code, "qty": 1, "rate": CARTON_COST, "warehouse": names.arrivals, "schedule_date": day})
    order.taxes_and_charges = frappe.db.get_value("Purchase Taxes and Charges Template", {"company": SHOP, "is_default": 1})
    order.set_missing_values()
    order.insert()
    order.submit()
    line = order.items[0]
    keep()
    said("Purchase Order", f"{order.name}: {line.qty:g} {line.uom} of {code}, {line.stock_qty:g} pieces, to {names.arrivals}")


def quantity_steps(names):
    """Two steps of price for the first toothbrush in blue, by a sales manager. The last ends at 30 pieces: what 31
    cost, and who may buy them, is the wholesale edge."""
    code = names.code("Classic", "blue")
    for start, end, off in STEPS_OF_PRICE:
        title = f"Journeys toothbrush, {code} from {start} to {end}"
        if frappe.db.exists("Pricing Rule", {"title": title}):
            continue
        as_the("sales")
        rule = {"apply_on": "Item Code", "items": [{"item_code": code}], "selling": 1, "company": SHOP, "currency": "GHS", "min_qty": start, "max_qty": end}
        price = {"price_or_product_discount": "Price", "rate_or_discount": "Discount Percentage", "discount_percentage": off}
        frappe.get_doc({"doctype": "Pricing Rule", "title": title, **rule, **price}).insert()
        keep()
        said("quantity price", f"{title}: {off}% off")


def second_seller(names):
    """What the second company asks for the first toothbrush, on a price list of its own. Nothing reads it until a
    System Manager names it in Who Sells in Each Shop on the shop's connection, which this file never does."""
    if not frappe.db.exists("Price List", SECOND_PRICES):
        make("Price List", price_list_name=SECOND_PRICES, selling=1, enabled=1, currency="GHS")
        said("price list", f"{SECOND_PRICES}, for {OWNER}")
    code = names.code("Classic", "blue")
    for unit, price in {"Piece": PIECE + 0.5, "Pack": PACK + 3}.items():
        if not frappe.db.exists("Item Price", {"item_code": code, "price_list": SECOND_PRICES, "uom": unit}):
            make("Item Price", item_code=code, price_list=SECOND_PRICES, price_list_rate=price, uom=unit)
    keep()


# Products, by the hands they go through
# --------------------------------------


def picture(words, colour=(120, 120, 120)):
    """A drawing that stands for a photo: a brush in its colour and what the photo shows, in words."""
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (640, 480), (244, 241, 234))
    pen = ImageDraw.Draw(image)
    pen.rounded_rectangle((90, 215, 470, 255), radius=18, fill=colour)
    pen.rounded_rectangle((470, 200, 560, 255), radius=10, fill=colour)
    for at in range(476, 556, 10):
        pen.rectangle((at, 150, at + 5, 200), fill=(250, 250, 250), outline=(150, 150, 150))
    pen.text((90, 300), words, fill=(60, 60, 60))
    pen.text((90, 330), "Made up for the practice system.", fill=(120, 120, 120))
    held = io.BytesIO()
    image.save(held, "PNG")
    return held.getvalue()


def photos(name, slots, file_name=None):
    """A check-in with one photo for each slot, as the page Start from photos keeps them. The signed-in person's."""
    from cetech_pim.services import check_in

    taken = check_in.start()["name"]
    for at, slot in enumerate(slots):
        colour = list(COLOURS.values())[at % len(COLOURS)]
        file = {"doctype": "File", "file_name": file_name or f"{frappe.scrub(name)}-{slot}.png", "is_private": 1}
        content = picture(f"{name or 'No name yet'}: {check_in.slot_label(slot)}", colour)
        file = frappe.get_doc({**file, "content": content, "attached_to_doctype": "PIM Check In", "attached_to_name": taken}).insert()
        check_in.add_photo(taken, slot, file.name)
    return taken


def started(name, family, with_photos):
    """A product from its name and its kind, or from photos of its pack and of the goods. Its record's name."""
    from cetech_pim.services import check_in, simple

    if with_photos:
        return check_in.make_product(photos(name, ("pack_front", "pack_back", "item_front", "item_side")), name, family)["name"]
    made = simple.add_product(name, family)
    if not made["name"]:  # look-alikes are what this file is for: the person says that theirs is a different product
        made = simple.add_product(name, family, different=1)
    return made["name"]


def general_details(product, name, codes):
    """Step 2 as an Editor fills it in: category, material, the business that owns the goods, the main text, a
    version for each stock item, the pack and the carton. codes: {colour or "": stock item}. What was refused."""
    from cetech_pim.services import simple

    boxes = {"primary_category": CATEGORY, "no_manufacturer_model": 1, "owning_business": SHOP}
    text = {"short_description": f"{name}: made up for the practice system.", "long_description": "Bristles of nylon.\nA handle that does not slip."}
    simple.save(product, {"product": boxes, "text": text, "details": {"j_material": "Nylon and plastic"}})
    versions = [{"values": {COLOUR: option(colour)} if colour else {}, "erp_item": code, "label": colour.title()} for colour, code in codes.items()]
    failed = simple.add_versions(product, versions, "1 piece")["failed"]
    for label, many, unit in PACKS:
        failed += simple.add_pack(product, label, many, pack_unit=unit)["failed"]
    return failed


def words_for_ghana(product, name):
    """Step 3 for one market: the Matlao shop, Ghana, English, with ten search phrases. A draft."""
    from cetech_pim.services import local_text

    words = {
        "title": f"{name} for the whole family",
        "short_description": "Sold by the piece, by the pack of 6 and by the carton in Ghana.",
        "long_description": "Collect it at the shop in Accra or have it brought to you.\nA carton holds 12 packs.",
        "search_words": "\n".join(PHRASES),
    }
    local_text.save(product, ENGLISH, words, place=GHANA, shop=MATLAO)


def toothbrush(names, model, by="editor"):
    """One of the five, taken as far as MODELS says and no further."""
    from cetech_pim.services import details_done, local_text, simple

    name, far = names.product(model), STEPS.index(MODELS[model])
    if frappe.db.exists("PIM Product Model", {"product_name": name}):
        return said("product", name, made=False)
    as_the(by)
    product = started(name, FAMILY, with_photos=far >= 1)
    problems = []
    if far >= 2:
        problems += general_details(product, name, {colour: names.code(model, colour) for colour in COLOURS})
        details_done.press(product)
    if far >= 3:
        words_for_ghana(product, name)
        local_text.send(product, ENGLISH, place=GHANA, shop=MATLAO)
        as_the("manager")
        local_text.approve(product, ENGLISH, place=GHANA, shop=MATLAO)
        as_the(by)
    if far >= 4:
        simple.set_place(product, MATLAO, 1)
        problems += simple.send_for_check(product)["problems"]
    if problems:
        sys.exit(f"{name} did not get as far as '{MODELS[model]}': {problems}")
    keep()
    said("product", f"{name} ({product}): {MODELS[model]}")


def look_alike(name, by, family, far):
    """One of the eight: a product that could be taken for a toothbrush of the five, by one of two Editors."""
    from cetech_pim.services import details_done, local_text, simple

    if frappe.db.exists("PIM Product Model", {"product_name": name}):
        return said("product", name, made=False)
    as_the(by)
    product = started(name, family, with_photos=far != "name")
    problems = []
    if far in ("details", "words_sent", "sent"):
        code = "J-TC-" + frappe.scrub(name.removeprefix("Journeys ")).upper().replace("_", "-")
        stock_item(code, name, {"Piece": PIECE}, barcodes=False)
        as_the(by)
        problems += general_details(product, name, {"": code})
    if far in ("words_sent", "sent"):
        details_done.press(product)
    if far == "words_sent":  # it waits for a PIM Manager under Words for a place, waiting for you
        words_for_ghana(product, name)
        local_text.send(product, ENGLISH, place=GHANA, shop=MATLAO)
    if far == "sent":
        simple.set_place(product, MATLAO, 1)
        problems += simple.send_for_check(product)["problems"]
    if problems:
        sys.exit(f"{name} did not get as far as '{far}': {problems}")
    keep()
    said("product", f"{name} ({product}), by {by}: {far}")


def photos_without_a_name():
    """Photos the second Editor took and left: they wait under My Work as Photos without a name yet."""
    if frappe.db.exists("File", {"file_name": ("like", f"{NO_NAME_PHOTO.removesuffix('.png')}%")}):
        return
    as_the(SECOND_EDITOR)
    taken = photos("", ("pack_front", "item_front"), NO_NAME_PHOTO)
    keep()
    said("photos without a name", taken)


# Delivery
# --------


def delivery_for_ghana():
    """The shop's delivery set-up for Ghana, checked by a PIM Manager, where an earlier journey left none. None is
    made for Togo: a new product for Togo is what the hold box on the connection, which stays as it is, acts on."""
    from cetech_commerce_bridge import delivery_setup
    from cetech_commerce_bridge.medusa import delivery_choices

    kind = "Bridge Delivery Set-up"
    elsewhere = frappe.get_all(kind, filters={"external_instance": STORE, "country": ("!=", "Ghana")}, pluck="title")
    if elsewhere:
        print(f"NOTE: the shop has a delivery set-up beside Ghana's, which this file did not make: {elsewhere}", flush=True)
    if delivery_setup.counting_setups(STORE):
        return
    if frappe.db.exists(kind, {"external_instance": STORE, "country": "Ghana"}):
        print("NOTE: the delivery set-up for Ghana is there and does not count. A PIM Manager checks it on its page.", flush=True)
        return
    as_the("manager")
    setup = frappe.get_doc({"doctype": kind, "external_instance": STORE, "country": "Ghana"})
    setup.append("choices", {"title": "Brought to your door in Accra", "kind": "Delivery", "promise": "Next working day"})
    setup.insert()
    delivery_choices.read_choices(setup.name)
    setup.reload()
    for row in setup.choices:
        row.promise = row.promise or "As the shop says at the checkout"
    setup.save()
    delivery_setup.confirm(setup.name)
    keep()
    said("delivery set-up", f"{setup.name}, Ghana, checked")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site")
    parser.add_argument("--this-is-a-test-site", action="store_true", required=True)
    parser.add_argument("--again", default="", metavar="WORD", help="a second set of the five toothbrushes, with this word in every name")
    args = parser.parse_args()
    if args.again and not (args.again.isalnum() and len(args.again) <= 6):
        sys.exit("--again takes a short word of letters and figures, such as 2")
    frappe.init(site=args.site)
    frappe.connect()
    if not frappe.conf.allow_tests:
        sys.exit("Refused: this site does not have allow_tests, so it may be somebody's.")
    frappe.set_user("Administrator")
    frappe.flags.mute_emails = True
    names = Names(args.again)
    words_of_the_pim()
    places_and_the_shop()
    stock_items(names)
    arrivals(names)
    for model in MODELS:
        toothbrush(names, model)
    for name, (by, family, far) in LOOK_ALIKES.items():
        look_alike(name, by, family, far)
    photos_without_a_name()
    carton_on_order(names)
    quantity_steps(names)
    second_seller(names)
    delivery_for_ghana()
    frappe.set_user("Administrator")
    frappe.db.commit()
    print("The toothbrush and its look-alikes are there.", flush=True)


if __name__ == "__main__":
    main()
