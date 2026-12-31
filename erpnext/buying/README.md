# Buying: what is set up before the first purchase

26 Dec 2026. The owner's description of the business (sections 2 and 3): a customer asks for goods we do not have, or goods run low, and a Material Request says so; the buyer asks suppliers for prices and sends an order, or goes to the market with cash; what arrives is counted and checked before it is sold; and the same goods are bought by the carton and sold by the piece and the pack. ERPNext does all of this once it is set up. An audit of the same day found that nothing set it up and nothing had tried it. `buying_setup.py` sets it up, and five journeys in `../../sites/journeys` walk it on the practice system.

Nothing here has run on staging or on production. Like every script in this folder's neighbours, it runs there only on the owner's word, after a backup.

## What `buying_setup.py` sets

Dry run unless `--apply`. A second run changes nothing. It never renames, moves or removes, and what a person set differently is listed and left. Each step can be run alone with `--only`. The docstring has every option.

| Step | What it sets | Left to a person |
|---|---|---|
| `reorder` | Stock Settings: a Material Request is raised when stock reaches the re-order level. A new ERPNext site has this on already, so the run usually only says so. It also says how many Items carry a re-order level and whether the daily job runs | The email to the stock managers (Stock Settings, "Notify by Email on Creation of Automatic Material Request") |
| `levels` | With `--reorder-levels <list.csv>`: one re-order row per line (`item_code, warehouse, reorder_level, reorder_qty`), request type Purchase. The whole list is refused, with every fault named, when an Item or a warehouse is unknown | Filling in the list. `reorder_levels.sample.csv` shows the shape with made-up codes; a real list stays out of this repository |
| `warehouses` | For each company named: "Goods Received, To Check" (a warehouse of the Warehouse Type **Receiving**) and "Damaged on Arrival" (a rejected warehouse), beside its "Stores". The Warehouse Type "Receiving" is made when the site has none. A "Goods Received, To Check" that was made before without a type gets it; one that carries another type, which a person chose, is listed as differing and left | Moving checked goods to the shelf: a Stock Entry, Material Transfer |
| `market` | The Supplier Group "Market purchases" and the Supplier "Market purchase (cash)", with both ticks that allow a Purchase Invoice without a Purchase Order and without a Purchase Receipt | |
| `units` | Piece, Pack, Carton and Pallet, each a whole-number unit. ERPNext's own units (Nos, Unit, Box and the rest) are not renamed | On each Item: how many pieces are in a pack and a carton, the purchase unit, a price and a barcode for each unit that is sold |
| `check` | The Quality Inspection Template "Goods received check": the right goods, quantity counted, packaging whole, expiry date or batch readable, label matches the order. Each is answered Yes, in capitals or small letters; anything else rejects the goods | |
| `inspect` | Only with `--inspect-item-groups "A,B"`: the Items of these groups that are bought and kept in stock must be inspected before a receipt, with the template above where they have none | Which goods are inspected. Nothing is ticked without the option |

**The shops and the till do not sell from the two new warehouses.** A WooCommerce shop counts only the warehouses chosen on its Store Connection, a Medusa shop only the warehouse its stock location names, and a till sells from the warehouse on its own profile. Goods that wait to be checked are therefore not on offer anywhere, as long as nobody adds "Goods Received, To Check" or "Damaged on Arrival" to a Store Connection, a stock location or a till.

**How a program tells the two from a shelf.** Not by their names, which a site may change: "Damaged on Arrival" is a rejected warehouse (ERPNext's own tick), and "Goods Received, To Check" carries the Warehouse Type "Receiving". ERPNext itself gives that type no rule (the only type it treats differently is "Transit"; any type can be chosen as a filter in some of its stock reports), so the type stops nothing by itself: it is the sign the store app reads to refuse such a warehouse as a shop's shelf. Since store app 0.31.0 it refuses one of the type Receiving when it is newly chosen on a Store Connection, beside a rejected warehouse and one of the type Transit. After 0.34.0 it also leads the storekeeper: the box on a submitted Purchase Receipt and the first page say that the goods wait to be checked, and one press opens the Stock Entry that puts them on the shelf.

**The approval of large purchase orders is not here.** It is step E4 of `../pim/setup_settings.py` (a Purchase Order above GHS 5,000 is submitted only by the approver). The rule that a bill needs an order and a receipt is step E3 of the same script.

## Order on a site

After a backup, from the bench's `sites` folder, as plain Python:

1. `buying_setup.py <site>` (dry run), read it, then `--apply`. `--companies "A,B"` for other companies than CETECH Ghana and Consolidated Businesses.
2. Give the people their roles (the next section).
3. On each Item bought in one unit and sold in another: the table of units, the purchase unit, a price for each unit sold, a barcode for each unit with its unit named on the barcode's row.
4. `buying_setup.py <site> --only levels --reorder-levels <list.csv>`, then `--apply`, once a person has filled in the list. Each Item under its level gets a request the night after.
5. `buying_setup.py <site> --only inspect --inspect-item-groups "A,B"`, then `--apply`, once the owner has said which goods are inspected. Before that, give at least one person who receives goods the role Quality Manager, or their receipts stop.

## Who needs which role

As ERPNext 16 gives its rights, and as the journeys act. Which person gets which role on production is the owner's decision.

| Person | Role | For what |
|---|---|---|
| Shop staff | Stock User | Asking for goods: a Material Request. Sales User alone does not allow one (read in ERPNext's table of rights, not tried) |
| Buyer | Purchase User | Request for Quotation (write, not send), Supplier Quotation, Purchase Order, closing an order |
| Head of buying | Purchase User and Purchase Manager | Sending a Request for Quotation. Whoever holds Purchase Manager can also change Buying Settings, the order-and-receipt rule with them |
| Storekeeper | Stock User and Quality Manager | Purchase Receipt, moving goods to the shelf, returns. Recording an inspection takes Quality Manager |
| Accounts | Accounts User, and Stock Manager for freight and duty | The supplier's bill, the debit note, the Landed Cost Voucher |

## What ERPNext does, and what it refuses

Walked by the journeys on the practice system unless a line says otherwise. Lines 3, 4 and 17 are about ERPNext's own one-step bill. Since 27 December 2026 the store app has a guided way for the market in which the storekeeper counts and the Material Request is met: [Goods bought at the market, step by step](#goods-bought-at-the-market-step-by-step).

1. With the order-and-receipt rule on, an ordinary supplier's bill without a Purchase Order is refused ("Purchase Order Required for item ...").
2. A Purchase Receipt without an order is refused for every supplier, the market supplier too: the supplier's two ticks are read only on a Purchase Invoice.
3. In ERPNext's own way a cash purchase at the market is therefore booked as one Purchase Invoice for "Market purchase (cash)", with Update Stock ticked and paid from the cash account. Twelve pieces at 4.00: twelve more on the shelf, 48.00 less in cash, nothing owed.
4. The screen puts the company's usual purchase tax on a new bill, and also on a new order or receipt that a script made without tax lines on purpose (seen on the screen, 27 December 2026). For a market purchase without a VAT invoice the tax lines must be taken off, or VAT is claimed that nobody charged.
5. The buyer may write a Request for Quotation and may not send it; that takes Purchase Manager. The buyer may not book a bill; that takes Accounts User. The storekeeper may not add freight and duty; that takes Stock Manager.
6. A receipt of an Item that must be inspected is refused until the inspection is submitted ("Quality Inspection is required"). A rejected inspection also stops the receipt (tried once, not in a journey).
7. Goods in "Goods Received, To Check" are not on offer at Medusa, and the till refuses to sell them. After the move to the shelf they are.
8. ERPNext emails the person who made the Material Request when its goods are received. It needs outgoing email; on the practice system the email waits in the queue.
9. The Purchase Order counts damaged pieces as received. The Material Request counts only the good ones, and stays "Partially Received".
10. As ERPNext comes, the bill made from the receipts includes the damaged pieces, and their worth stays in "Stock Received But Not Billed" until they are returned and a debit note is booked. With Buying Settings, "Bill for Rejected Quantity in Purchase Invoice" off, the bill takes only the good pieces (tried once, not in a journey). Which of the two is the owner's decision; it is left as it is.
11. Returning the damaged pieces opens the order again for them. The buyer closes it when no more is expected.
12. Re-order is looked at once a day, with ERPNext's daily jobs, not at the moment of the sale. It raises one submitted Material Request, and what is already asked for or ordered counts as coming, so nothing is asked for twice. The background jobs must be running.
13. An order for an Item with a purchase unit is in that unit by itself: 2 means two cartons, and stock and cost are kept in pieces.
14. At the till a barcode with a unit on its row finds that unit and its price. A unit without a price of its own is sold at the piece price times its pieces (a carton of 72 at 8.00: 576.00), so each unit sold needs its own price. A unit the Item's table does not name is refused. The tile shows the stock unit unless the Item has a Default Sales Unit (read in code).
15. Freight and duty on a Landed Cost Voucher raise what each piece is worth, and with the two switches of ItemProduct Pricing on (PIM D71) the selling price follows: 40.00 a piece gives 62.40; with 100.00 of freight and duty on ten pieces, 78.00. Both switches are off after the journey, as everywhere. The accounts used for freight and duty must be of the type "Expenses Included In Valuation".
16. A piece to replace a broken one cannot be received against the order while the broken one is still counted: the order says "To Bill", all received, and a new receipt from it has no rows. The storekeeper returns the broken piece first; the order then says "To Receive and Bill" and takes the new piece.
17. A cash bill from the market cannot name a Material Request: that box on the bill's row is read-only. So a request whose goods were bought at the market stays "Pending", and ERPNext goes on counting its pieces as asked for, the re-order job and the Bridge's customer requests with it. The buyer stops the Material Request once the goods are in.
18. An order in cartons is received in cartons. A receipt row changed to pieces is refused ("UOM must be equal to 'Carton'"), and so is part of a carton ("Quantity (1.931) cannot be a fraction"). The order counts whole cartons: one of two is 50%. When part of a carton comes broken, the whole carton is received, and the broken pieces are then moved aside in pieces with a Material Transfer. A return of five pieces against the receipt is refused too, so only whole cartons go back on a purchase return. The journey walks the first refusal; the rest was tried once.
19. An Item without a price: the till's screen refuses it ("Price is not set for the item", read in ERPNext's code), and the till's search shows it at 0. ERPNext itself takes a till sale booked at 0.00 without the screen (tried once), so the screen is the only guard.

## Goods bought at the market, step by step

Store app, the version after 0.37.0 (`guided/market.py`, `guided/bills.py`). Walked in a browser on the practice system on 27 December 2026 as buyer, storekeeper and accounts. It needs the supplier that the step `market` makes, and exactly one of that kind.

1. **The buyer** presses **Bought at the market with cash** on the submitted Material Request, or **I bought goods at the market with cash** on Orders and Shops where nobody had asked for the goods, and writes what was paid. It is an ordinary Purchase Order for "Market purchase (cash)", without tax lines.
2. **The storekeeper** counts the goods and makes the Purchase Receipt. The Material Request then says Received, which the one-step bill never brings about (line 17).
3. **Accounts** write the bill from that receipt. It opens as paid from the company's cash account: the account of the Mode of Payment "Cash", else the company's Default Cash Account.

Read back afterwards: the pieces on the shelf, the cash account lower by what was paid, no VAT claimed, nothing asked for or on order any more, nothing owed.

ERPNext takes no more pieces on a row than its Material Request asks for, while "Over Order Allowance" in Buying Settings is 0. A full carton where six pieces were asked for goes on the order as a second row for the rest.

## Tried

Practice system (`sites/journeys`), 26 Dec 2026, ERPNext 16:

- Dry run for two companies, before anything was set: 11 changes would be made, 1 already right, 0 differ. `--apply`, then `--apply` again: 0 changes made, 12 already right, 0 differ. With a list of one re-order level and one item group to inspect: made once, then 0 changes.
- The Warehouse Type, on the same system, where both companies had their warehouses already: dry run of `--only warehouses`: 3 changes would be made (the type, and the type on each company's "Goods Received, To Check"), 2 already right, 0 differ. All steps with `--apply`: 3 changes made, 10 already right, 0 differ; `--apply` again: 0 changes made, 13 already right. With "Transit" put on one of the two by hand: "DIFFERS (has the Warehouse Type Transit, not Receiving; left)", exit 2, and the warehouse kept Transit until a person changed it. For a company without the warehouses, the dry run names the new warehouse with its type; making one with the type was tried and taken back.
- A company the site does not have: "FAILED: no company ... on this site; nothing done", exit 1. The sample list: refused, each made-up code named, exit 1. An unknown item group: exit 1.
- The five journeys (the first also reads the type and the tick of the two warehouses): `goods_are_bought_for_a_request`, `bought_at_the_market_for_cash`, `stock_that_runs_low_asks_for_more`, `a_carton_is_twelve_packs`, `the_price_follows_the_landed_cost` (`../../sites/journeys/README.md`).
- Lines 16 to 19 come from the journeys of what customers ask for: `a_customer_asks_for_goods_we_have_none_of`, `a_customer_asks_for_a_product_new_to_us`, `the_till_sells_it_before_the_web`, and one more line of `a_carton_is_twelve_packs`.

Not tried: staging and production; the screens in a browser; the nightly job by the clock (the journey calls the job itself); the email leaving the queue; a WooCommerce shop.

Tests: `python -m unittest erpnext/buying/test_buying_setup.py`.
