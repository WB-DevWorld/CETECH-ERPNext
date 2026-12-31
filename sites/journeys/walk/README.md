# Walks: what a member of staff meets, in a real browser

The journeys next door prove that the business comes out right in the books. These walks look at the other half: what a person sees and has to press on the way. Each walk signs in through the ordinary sign-in page with one login of the practice system, presses only what a person can see, finds it by its words, counts the presses and keeps a picture after each one.

Three rules hold for every script here:

1. Controls are found by their words and their kind (button, link, tab, box with a label), as a person or a screen reader finds them. No CSS class, no id, no inside address. The one exception is the step `link`, which is the test of a direct link and is written down as one.
2. Nothing calls the server directly. If a walk cannot reach something through the page, that is its finding.
3. Pictures and records of a walk are private, because they show the practice system's records. They go to the folder in `WALK_OUT`, and the helper refuses a folder inside this repository. Never add a picture of a walk to a commit.

## Run them

You need the practice system of [the journeys](../README.md) running, and Node with Playwright and Chromium.

```bash
export WALK_ADDRESS="$(docker inspect journeys-bench --format '{{.NetworkSettings.Networks.journeys.IPAddress}}')"
export WALK_OUT=<a private folder outside this repository>

node sites/journeys/walk/g_real_navigation.js    # changes no record
node sites/journeys/walk/c_safe_movement.js      # adds one made-up product, see below

# E, A and D press real buttons on made-up toothbrushes, so each needs a set that no walk has used:
docker exec -w /home/frappe/frappe-bench/sites journeys-bench \
  ../env/bin/python -W ignore /suite/sites/journeys/toothbrush.py journeys.localhost --this-is-a-test-site --again 8
WALK_SET=8 node sites/journeys/walk/e_review_and_release.js
WALK_SET=8 node sites/journeys/walk/a_demand.js
WALK_SET=8 node sites/journeys/walk/d_two_shops.js
```

One set serves E, A and D once each: they take different toothbrushes of it. For a second run make the next set. Sets 4 to 7 of the shared practice system were used up on 26 December 2026.

A run prints one line for each thing looked at, `ok` or `FAIL`, with what the page said and the picture that shows it, and ends with 1 when a line is not as it should be. Read the picture before you believe a line: a walk that looks for words can be right for the wrong reason.

| Setting | What it does |
|---|---|
| `WALK_ADDRESS` | Address of the bench container. Needed. |
| `WALK_OUT` | Private folder for pictures and records. Needed, and outside the repository. |
| `WALK_SIZE` | Size of the screen, such as `1280x900` (the default) or `390x844`. Below 600 wide the browser behaves as a phone with touch. |
| `WALK_PICS` | A folder with `a.jpg`, `b.jpg` and `c.jpg` to show for the practice products' pictures, whose addresses are made up. Without it a grey drawing is shown. |
| `WALK_HOST`, `WALK_PASSWORD` | Another site name or password than the practice system's. |
| `WALK_KIND` | For C: the kind of product to choose when a product is added. Without it, the first kind offered. |
| `WALK_READY` | For C: the name of a draft whose general details are complete. See below. |
| `WALK_SHOP` | For C: words of the shop to choose at Step 3. Without it, the first shop offered. For D: the first shop, "Matlao shop" without it. |
| `WALK_SET` | For E, A and D: the number of the toothbrush set (`toothbrush.py --again <n>`). Needed. |
| `WALK_ITEM`, `WALK_STORE` | For A: another stock item to ask for than `J-TB<n>-SEN-BLUE`, and another shop or store than "Stores - CETECH". The item must have no stock, no order and no earlier request, or the walk meets another page than it expects. |
| `WALK_PRODUCT`, `WALK_SHOP_TWO`, `WALK_MARKET_TWO`, `WALK_MARKET_SAME` | For D: another product than "Journeys toothbrush Travel <n>", the second shop ("CETECH web shop"), its market and language ("Togo, French"), and the market for the copy that is sent unchanged ("Ghana, English"). |

## The scripts

| File | What it walks | What it changes |
|---|---|---|
| `staff.js` | The helper: one member of staff in one browser. Sign in, find by words, press, type, choose, the browser's Back, Forward and refresh, a picture and a record after each step. | Nothing by itself |
| `checks.js` | The lines a walk prints, and the words the walks look for: the place as the page says it above the step's title ("Prepare product · Step 2 of 4", and "After the four steps" for Review and publish; "Stage 2 of 5" on a site with the older page), a step's button, the way on, the way back a step, the way back to the queue, Step 3's question "Which shop are you preparing?", and the address of a step (`.../product/<name>/step-3`, `.../review`). Also: the words that would say somebody was told, the page's words from one mark to the next as a screen reader meets them, the state beside a product's name, and a product opened from My Work by typing its name. | Nothing |
| `go.js` | One walk from the command line, step by step. For looking at a page before a script is written for it. | Whatever you press |
| `person.js` | One member of staff who stays signed in and is told one act at a time from another window. It counts every act and writes down how the person could know to make it: the one dark button, a dark button among several, a line of the person's own list, or found alone. For doing the same task on two versions of the apps and comparing them. The mouse is held for a tenth of a second, as a hand does. | Whatever you press |
| `c_safe_movement.js` | The owner's test C, "Safe movement": an Editor adds a product by its name, saves part of Step 1 without finishing it, leaves, finds it again, moves 2 > 3 > 2 > 3 and reads the address each time, answers Step 3's question with one shop, goes back and on again, refreshes, uses the browser's Back and Forward, and looks whether looking alone finished anything. | Adds one product named `QA walk C <month day time>` at every run and leaves it as a draft, with one shop chosen at Step 3 where the page takes the choice. |
| `a_demand.js` | The owner's test A, "Demand", as far as today's pages lead: sales staff write down a customer's request for goods we do not have from their first page, and a second customer's for the same goods; the request's own page, what happens next and who has it; back to the list and to My Work by the pages' own buttons; the buyer's first page, one press to the Material Request, Pass it to buying, the customer's line to the request, the row that opens a new Purchase Order, Back to the Material Request and Return to the list. | Two Customer Requests named `QA walk A <month day time>` and one submitted Material Request with their goods, at every run. No Purchase Order is saved. |
| `d_two_shops.js` | The owner's test D, "Two companies and markets", as far as the practice system has the set-up: Step 3's question, the first shop with 9 and then 10 search phrases, the window that copies words and what it says before words are shared, the second shop of another company in Togo and French with its own words and count, the first shop's words unchanged, Step 4 for each shop, and a word-for-word copy sent for checking. | "Journeys toothbrush Travel <n>" is put on the first shop's list, gets three texts for a shop (titles that begin `QA walk D <n>`), and one of them waits for a PIM Manager. A set serves it once. |
| `e_review_and_release.js` | The owner's test E, "Review and release": an Editor takes a prepared product to Review and publish and sends it for review; a Reviewer finds it and a second product in My Work, passes the first on and sends the second back with a reason; the Editor finds that one under "Sent back to you" with the reason; a Manager approves the first; Review and publish says how far it is at each shop; the Editor reads Approved. After each of the four presses the receipt is read: what happened, who has it next, and never that somebody was told. | "Journeys toothbrush Sensitive <n>" is put on the Matlao shop's list and ends approved; "Journeys toothbrush Whitening <n>" ends sent back with a reason that begins `QA walk E`. A set serves it once. |
| `g_real_navigation.js` | The owner's test G, "Real navigation": from a row of My Work to the step that row names, a row that leads to Review and publish, from filtered results and back to them, to the full form and back, by a direct link with no history to the step in its address and to another step, after the session is gone, as a login that may not see the product, the bell of the person who checks, and at 390 wide. | Nothing |

With `WALK_READY=<name of a draft>` test C also presses the button that finishes the general details twice in a row on that draft, and looks for the receipt ("General details saved. Company SKU assigned."), Step 3 without a press in between, what the page says about the till, the question which shop to prepare, and one visible way back to the general details. That press is real: the draft gets its company SKU and cannot be used for this a second time. Give it a product made for the purpose.

Not walked by C's script: two people at one box, a save the server refuses, and a late answer of the AI after the shop was changed. They need a second browser at the same record, a server that can be made to refuse, and the AI switched on. They were walked by hand on 27 December, below.

## What the runs of 26 December 2026 showed

On the shared practice system, with the PIM's and the store app's final branches of that day, at 1280 by 900 (G also at 390 wide). A line that is not as it should be is a finding about the page. None of these lines was weakened to pass.

| Walk | As they should be | Not | The lines that are not, and what the page showed |
|---|---|---|---|
| C, safe movement | 27 | 0 | Run before this page was written, on the final product page. |
| G, real navigation | 22 | 4 | A login without a PIM role that opens a product's link reads ERPNext's own refusal ("does not have doctype access via role permission for document Page") and is offered only Close. The Reviewer's My Work says three products wait, the bell says "No New Notifications". At 390 wide only the current step shows its name; the others are marks without words. |
| E, review and release | 33 | 2 | Before Pass on for approval the Reviewer reads "It then goes to" followed by the people who check, not the people who approve; after the press the page names the right ones. The Editor of a product sent back reads the reason and who gave it, and under it all four steps: the page does not say which step the reason is about, and whoever sends it back has no way to say. |
| A, demand | 24 | 3 | Saving a request shows sales staff ERPNext's message "Item rates have been updated based on the selected Buying Price List". Pass it to buying is followed by ERPNext's own question "Permanently Submit MAT-MR-...?" with No and Yes. On the request's page reached from the form, the browser's tab still carries the Material Request's title. |
| D, two shops and markets | 15 | 3 | Preparing the second shop for Togo, the delivery part lists the set-up for Ghana and says nothing about Togo, which has none. Back at the first shop, the list "Also prepared for this product" gave the second shop 10 of 10 search phrases when it had 3; Step 3's question, opened afterwards, said 3. A word-for-word copy of one shop's words was sent for checking for a second shop without a word about it: the PIM's advice for shared words (PIM Settings, Advise When Shops Share the Same Words) is not ticked on the practice system. |

Seen on the way and not made a line: the box for the reason of Request changes, and every box of ERPNext's own forms, has a label that is not tied to it. On a product sent back, the dark button is still the next open thing of Step 1, not what the reason asks for. After the buyer passes a Material Request on, "What happened" on the request still ends with the line of the sales person. From Step 4 of one shop to Step 4 of the other takes three presses, through Step 3's question.

Not walked by E's script: correcting what was asked for and sending it again, a reason about one shop's words in one language, a send to the shop that fails (all three walked by hand on 27 December, below), and what the shop shows after the store app's round. Not walked by A: a product that is new to us (walked by hand on 27 December, below), a reorder signal beside the two requests, the Purchase Order saved, the goods coming in, the note under the bell that the request's page promises, and telling the customer. Not walked by D: a second seller on the same shop, a place left empty, a delivery wish of the product's own, and a picture done again for one shop.

### The same scripts on 27 December 2026

On the code of pull requests PIM 155 and store app 186 (and the one after it), sets 13 to 15, at 1280 by 900. Once more on the pair released from them, **PIM 0.43.0 with store app 0.37.0**, sets 19 to 21: the same, 135 of 135.

| Walk | As they should be | What the runs of the day found, and what became of it |
|---|---|---|
| C, safe movement | 27 of 27 | Nothing. Two lines looked for words the page no longer uses. |
| G, real navigation | 26 of 26 | Nothing. |
| E, review and release | 37 of 37 | "More than one step, or I am not sure" stood there already chosen when a Reviewer sent a product back, so the Editor was left with four steps to guess from. The Reviewer answers now, and the Editor lands on that step, where the page no longer says "You are looking back". Repaired in PIM 155. |
| A, demand | 27 of 27 | The menu called the store app's first page My Work, the page and its buttons Orders and Shops. The browser's tab kept the name of the form that was left. Both repaired in the store app, in the pull request after 186. |
| D, two shops and markets | 18 of 18 | The list beside the first shop still gave the second shop 10 of 10 search phrases after seven were taken away: first seen on 26 December, repaired in PIM 155. |

**In the evening once more, on the code of pull requests PIM 158 and store app 202**, which stand in no released version, sets 24 and 25: C 27, A 27, D 18, E 37 and G 29 of 29, 138 of 138. G has three new lines: "See all 12" under a group of My Work opens every one of its products, and a product opened there leads back to that list by its name. E's first run on that code failed from its fourth line on, and rightly: what waits for a check stands with the longest wait first now, so the two products sent a moment ago stood behind twelve older ones. The script presses "See all" where a name is not among the first rows, as a Reviewer does.

**On the pair released before it**, PIM 0.42.1 with store app 0.36.1 as tagged, sets 16 to 18: 127 of 135. No line that was not as it should be stopped anybody or touched money, stock or an order, and each is repaired in PIM 155 or the store app's pull requests 186 and 187:

| Walk | As they should be | Not, on that pair |
|---|---|---|
| A, demand | 26 of 27 | The browser's tab keeps the name of the form that was left |
| C, safe movement | 27 of 27 | |
| D, two shops and markets | 17 of 18 | The list beside the first shop gives the second shop 10 search phrases where 3 are left |
| E, review and release | 34 of 37 | Three lines of one thing: a Reviewer may send a product back without saying which step it is about, and the Editor then chooses from four |
| G, real navigation | 23 of 26 | Whoever opens a page of the PIM they may not use reads ERPNext's own refusal and gets no way on; on a phone four of the five steps show a mark without a name |

What no line of these scripts shows, because a script finds a button wherever it stands: on a long step of that pair the dark button could stand below the edge of the screen. PIM 155 names it at the foot of the screen, and that is why the newer pair took its place for the launch.

A script that looks for old words fails for the wrong reason, and once it did, every line after it failed too. Read the first failing line and its picture first.

## Tests B and F

Neither has a script yet. Both were walked by hand on the practice system on 26 December 2026, in the evening, with the store app of pull request 163, pressing only what a person sees, each press made in a browser the way [`go.js`](go.js) makes one, with a picture after it. The practice system's storekeeper holds Stock User and Quality Manager; staging's test storekeeper holds Stock User alone.

**B, receiving, as the storekeeper.** First page: Goods to receive, a row for the carton of the Classic in blue. The row opens a new Purchase Receipt whose box says "1 Carton with 72 Piece in each make 72 Piece in stock". **Save the count**, then **Put the goods into stock**, which asks "Put the goods into stock? After this, Purchase Receipt ... cannot be changed, only cancelled." Then "Receiving is finished ... Somebody with the PIM Editor role prepares the product next" and **Return to Orders and Shops**, where the row is gone. The 72 pieces stood in the checking area, which this line first called the shelf: see 27 December below. Not walked: a count that differs from the order.

**F, fulfilment of an order that is delivered, as the storekeeper and then accounts.** First page: Orders to pack, "Order 1: pack it". The Sales Order shows the five steps and **Make its Delivery Note**. **Here the walk stopped the first time:** ERPNext refused, because a Stock User may not read the customer's Address ([what that is and the script for it](../../../erpnext/staff/README.md#stock-staff-and-an-address-read_addressespy)). With reading an address given to the stock roles, the same press opened a new Delivery Note with **Save the draft Delivery Note**; the first page then listed "Order 1: send it out"; **Send it out** asked in plain words and ended at "Nothing more needs doing". Accounts: Payments to book, "Order 1: check and book the payment", **Book the payment**, the same plain question, all five steps done. Seen on the way: the card of an order that left said "Delivered" where "Sent out" is what is known, and the line "Last:" still named the sending after the payment was booked. Both are repaired in store app pull request 170. Not repaired: once the draft is made, the row of steps still marks Packed as where you are, not Sent out; a login that holds Accounts User and Stock Manager meets the orders to pack before the payments to book.

**F, an order the customer collects, as the storekeeper alone**, later the same evening, with the store app of pull request 170. The owner was asked who may say that an order is ready, and answered that any of them may: whoever sells the order and whoever packs it. First page: Orders to pack, the order's row, which opens its Sales Order. There **Ready to Collect** is the dark button beside "Make its Delivery Note", and asks before it does anything. After Yes the card says "Waiting to be collected", the dark button is **Make its Delivery Note**, a light **Not Ready After All** stands beside it, and "Last:" names who marked it ready and when. **Not Ready After All** took it back to "Get it ready to collect"; pressed ready again; **Make its Delivery Note**, **Save the draft Delivery Note**, then **Hand it over**, which asks "Hand it over? After this, Delivery Note ... cannot be changed, only cancelled." The card then says **Handed over**, and names the payment: "No draft Payment Entry was made for its payment: the Sales Order's comments say why." The storekeeper was never shown the store order, its customer's details or its payment. The journey `an_order_the_customer_collects` now makes the same press and takes it back as the storekeeper, with a real Medusa.

**The same Sales Order for a login that may not read the customer's address**, with the site's rule taken away for one look and given back: no "Make its Delivery Note", the words "Someone with the Sales User role makes and submits the Delivery Note. ERPNext does not let your login read this customer's address, and it refuses a Delivery Note without that. A System Manager can let your role read addresses.", **Not Ready After All** as a light button, and the last step "Waiting: for someone who may read the customer's address". So the refusal the first walk of F met is no longer behind a button of ours. ERPNext's own Create menu on the form still offers a Delivery Note to that login and still refuses.

### What was added on 27 December 2026

Walked by hand on the practice system with the store app's repairs of that night, each as the person whose work it is, on the pages and ERPNext's own forms. "Real staff's roles" means a login with Stock User, Stock Manager and Purchase Manager, because that is how staff are set up; nobody on the sites holds Stock User alone.

**B, from the supplier's order to a pack sold, before anything is prepared for the shops.** The storekeeper: Goods to receive, 1 Carton of the Classic in blue; **Save the count**; **Put the goods into stock**: 72 pieces, in "Goods Received, To Check". **Here the walk stopped the first time:** the box said "Receiving is finished", nothing named the move to the shelf, and the till had nothing to sell. With the repair the box says **Next: check the goods, then put them on the shelf**; **Put them on the shelf** opens a filled Stock Entry; **Save what you checked**; **Put them on the shelf**; then "Receiving is finished. The goods stand in Stores - CB now. The till can sell them from now on", with who prepares the product for the shops next. One dark button at every step. The cashier then scanned the pack's own barcode. **The second fault, a money fault:** the till found the pack at 33.00 and put one piece at 6.00 in the cart. With the repair: 1 Pack, 33.00, and 66 pieces left on the shelf. Shown apart: with five pieces left the till refuses the pack and says to sell the single pieces; an empty shelf ("... is not available under warehouse Stores - CB"); goods without a price ("Price is not set for the item."), which the end of receiving also says in words. **A till check that fails** stands on the product's page as well, after the general details: as an editor, **Can the till sell it?** says "Not yet" for each colour, "No stock at a till of Consolidated Businesses. Whoever receives the goods books them in, in ERPNext", with **Look again**, while the dark button goes on to Step 3: the till's answer holds nobody up.

**F, 30 and 31 pieces**, last bulk step 21 to 30. At the till 30 cost 324.00 and 31 cost 372.00, because ERPNext gives the full price back above a rule that ends at 30. After **Let this price go on above 30** on the Pricing Rule, 31 cost 334.80 at the till. At a real Medusa a guest pays 324.00 and 334.80, and is told that wholesale begins at 31. A business customer who is signed in pays 324.00 and 297.60: those trade prices were typed into Medusa's admin by hand, because Medusa does not yet let the store app write them. The journey `thirty_and_thirty_one_pieces` does the same.

**F, the last piece at the till and online**, as cashier, sales staff and storekeeper. Once the till's sale is sent, Medusa offers the piece to nobody else (journey `the_last_piece`). Where the web customer paid first and the till sold the piece anyway, the order's page now says first that the goods are not on the shelf, what a supplier still brings and which store has some; it said "Submitting it holds the goods for this customer".

**F, a payment told many times.** The same message, sent again and again by hand, and the reading of the store beside it: one order, one draft Sales Order, one draft payment, booked once by accounts.

**F, Mobile Money that a person confirms, and one that a person refuses**, as sales staff: Orders that wait for their money on the first page, the order's page says where the payment is confirmed or refused, and offers nothing that would only be refused. Confirmed at the shop, the order goes on. Refused, it is cancelled and no longer says that it waits.

**F, a courier delivery that fails**, with real staff's roles: the Shipment from its draft to **Say it is with the courier**, **The delivery failed**, then **Send it again** with the same Shipment and **The customer has the goods**. A second one that failed was booked back with ERPNext's return, and the order led to a new Delivery Note.

**F, a refund.** An order refunded in part at the shop, as sales staff: **The payment is right** with what was checked, and the order went on. A return at the till is made in the journey `a_day_at_the_till`, and on the screen further down.

**A, customers ask for a product that is new to us**, with the PIM and the store app of the same night (D81 point 17 there, rule 13 of the store app's `customer_requests.py`), as sales staff, Editor, buyer and storekeeper. Sales write down three requests in different words. The Editor finds each on My Work under "Customers asked for these: add the product", in the customers' words and without a name, adds one product from there and points the two others at products the PIM has. The product opens at Step 2. Its owner and its stock item given, the request takes the Item by itself. The third product has versions, so sales choose the colour on the request. All six pieces stand on one draft Material Request. The buyer passes it on, the storekeeper puts the goods into stock, the requests say Arrived, and the Editor's product opens at Step 1 with "Take its photos now". Bought by an administrator, not on the screen: the Purchase Order between the two. **What the walk found, all repaired:** Step 2 asked for the category and the material before the stock item that buying waited for; saving that stock item ran ahead to Step 3; the look-up of a product the PIM has stood below the form that makes a new one; once the goods were here, the page still sent the Editor back to Step 2; and the receipt named only one of two products still to be prepared.

**The same as one person who both sells and adds products**, with a mistake on the way: the request's page leads to **Add this product**; the wrong product is pointed at; on the request **It is another product** puts it back; the right one is pointed at; **Go on with it** puts its Item on the request at once and it stands on a draft Material Request. ERPNext's line "Item rates have been updated based on the selected Buying Price List", which walk A had met on 26 December, no longer shows to whoever writes a request down.

**A, a delivery that is short and partly damaged**, as storekeeper and buyer, with the store app of pull request 181. Ten ordered, some of them for a customer's request; the first delivery was two short with one broken piece in it, and one more was found broken in the check. **Here the walk stopped the first time:** ERPNext counts a piece that was turned down as delivered, so the receipt said "Receiving is finished", nobody had the broken piece, and the request said that nothing was on order. With the repair the buyer has a group **Goods that came damaged or wrong**; the receipt leads to ERPNext's own return in three presses (**Send them back to the supplier**, **Save the return**, **The goods went back**); the Purchase Order expects as many again, the replacement is received like any delivery, and the customer's request ends at Arrived. The receipt, the move to the shelf and the request name what is still to come.

**C, the parts that need a second browser**, as two PIM Editors on one product, with the PIM of its pull request 151 (D81 point 19). Two people in one box: the second one is told whose words stand there and chooses. The line taken away while somebody typed: **the first time the words were lost without a question** when the person left the page, and nothing offered to try again. Now the page says **Not saved yet**, every way out asks, and the words save by themselves when the line is back. An AI answer that came after the person had moved to another market pulled the page back to the first one; it now waits in its own market and the page stays. The AI's answer was stood in for: no key was used.

**E, sent back, changed after approval, and a shop that did not take it**, as Editor, Reviewer and PIM Manager, with a real Medusa (D81 point 18; the store app's pull request 182). Words sent back name the box they are about, and the page opens there. A product customers see already asks what is to change before it opens a new version. With the line to the shop cut and mended again: the manager's My Work names the product and the shop and says why in words, one press sends it again, and one product stands at the shop afterwards. Before the repair the page told a PIM Manager that "a PIM Manager puts it right".

**F, a customer brings goods back at the till**, as a cashier, with the store app of pull request 184. Recent Orders, the sale, **Return**, "What does the customer bring back?", **Next: give back ...**, **The money is given back: finish the return**. Money, tax, stock and the sum of the shift were read back after each:

| What came back | Before the repair | Now |
|---|---|---|
| One broken bulb of three, paid in cash | The till's keys make no negative number, so only all three could come back; a broken one could go only on the shelf | 25.00 out of the drawer, one piece in the warehouse for damaged goods |
| The other two of the same sale | The same | 50.00 out of the drawer, two pieces on the shelf |
| One of two, paid by Mobile Money, then the second | The first on Mobile Money, the second on the till's cash | Both on Mobile Money |
| One line, then the other, of a sale of a closed shift paid 20.00 in cash and 17.00 by Mobile Money | Not in the list; once found, nothing given back either way | 12.00 in cash; then 8.00 in cash and 17.00 by Mobile Money |

Also: more typed than was sold, every count at 0, Edit Cart and back, **Stop: nothing is brought back** and a new sale after it. While the page was being built, one handler of ours on a form event made ERPNext start the sale at the till of the site's default company, with that company's prices and tax: read the company of a sale back too, not only its total.

**A, a reorder beside two customers who want the same goods**, as sales staff and buyer, with the store app of pull request 186. ERPNext's reorder stood at one carton of 72 pieces; two customers then asked for 40 and for 41. The first request joins the reorder, the second asks for the 9 pieces the carton does not hold, and nothing is bought twice. **Here the walk stopped the first time:** the row and the form told the buyer 41, what the customer wants, beside a Material Request for 9. The buyer now reads how many to buy, and a request that the reorder covers follows that reorder. **A day that passed:** five of the nine came and the day went by (set back by a script, the one thing not done on a screen). The buyer's first page has **Goods that are late**; one press opens the Purchase Order; **Write the supplier's new day** puts the day on ERPNext's own Required By; the request names the new day; and the four that are still to come stay with the buyer. They had not come when this was written.

**D, a second company that sells the same product**, as PIM Manager and Editor, with the PIM of pull request 155. **Add a company that sells this** under the codes: the company and what it sells, every version ticked. Each company has its own code for each version; the stock item stays one for both. Before the repair the button stood beside each single version and was pressed once for each. **A delivery wish of the product's own** ("Pick-up only" at one shop), as PIM Manager, from the delivery part of Step 3 and back to it. The second shop's own words, language and count are what the script `d_two_shops.js` walks.

**G, from everywhere**, as Editor, Reviewer, sales staff, a login without any role of the PIM, and a login whose role was taken away while it worked, with the PIM of pull request 155 (D81 points 20 and 21). Whoever may not open a page reads whose page it is and gets one button to a page of their own; before, the screen was empty behind ERPNext's own refusal. The role taken away: the press says that the login may not do this any more, that nothing was changed, and the words stay on the screen. The bell stops counting a question that a colleague has answered. On a phone one press shows every step by its name.

**A press that is held as a hand holds it.** Playwright's own click presses and lets go at once, and every walk before this one did that. With the mouse held for a tenth of a second, two faults showed that no script had met: the first press on **Save** after typing in a box did nothing on every form of ERPNext (Frappe draws the button anew in between), and an answer of the server that came while the mouse was down took the pressed button of our own pages away. Both are repaired in the PIM (0.42.1, and pull request 155). `person.js` holds the mouse.

**F, goods with a serial number or a batch at the till**, as a cashier, with the store app of pull request 189. A drill with a serial number and a cream with two batches, sold and brought back, with stock, numbers and batches read back each time. Before the repair a till role without rights of its own to two of ERPNext's records could not sell them at all: "Not permitted" at the scan, a refusal at Complete Order with the customer standing there. A number that is in the cart already, was sold before or stands in another warehouse is said at the scan.

**Suppliers' prices**, as buyer and head of buying, with the store app of pull request 190. From the Material Request: whom to ask, who sends it, one answer written down after another, the prices side by side, **Order from ...** for the goods that supplier has. Two things ended the walk the first time: ERPNext refuses to send a Request for Quotation while it cannot send e-mail, and it orders a line that has no price at 0.00.

**The market and the suppliers' bills**, as buyer, storekeeper and accounts, with the store app of pull request 191. Bought with cash, counted, booked, paid: stock, cash account, the Material Request and what is owed read back. Then an ordinary supplier's bill, its payment, a carton that went back after the bill was paid (the supplier owes the money, and it comes back), and goods that went back before it was paid (the bill is lower by them). ERPNext's form put VAT on the cash purchase although nobody had charged any, and its debit note did not name the rows of the bill. How it works: [erpnext/buying](../../../erpnext/buying/README.md#goods-bought-at-the-market-step-by-step).

**Goods with a serial number, a batch or an expiry date, from the delivery to the customer and back**, as storekeeper and buyer, with the store app of pull request 192. ERPNext refused such a delivery at the last press and nothing said where to write the numbers. Now the Purchase Receipt asks for them; then the check, the shelf, the damaged pieces back to the supplier (all of them, and one of two), a shop's order out and one piece back from the customer, with stock and numbers read back each time. One fault showed only on the last round, on a phone, because that round began at the Purchase Order as a person does: opened after another form, the receipt's button did nothing. The rounds before had opened the receipt by its address. **Begin a walk where the person begins.**

**Goods that stand free in another store**, as sales staff, storekeeper and buyer, with the store app of pull request 193. A customer asks at one shop for what another has: one press has the goods brought, the storekeeper finds the move on the first page, takes the goods, books the move, and the request says that the customer can be told. Walked with one other store, with two to choose from, with a move given up (**They cannot be brought: buy them instead**), with seven of eleven drills by their serial numbers, and on a phone, with stock and ERPNext's Material Request read back. Four things were changed because of it: whoever only waited for a buyer had the quicker way as a light button under a sentence about buying; straight after "they cannot be brought" the page offered the same again as the first thing to do; the form for a new request called goods "Free to sell" that nobody had checked yet; and the box on the move named a second customer who waits for the same goods from a supplier.

**Goods a customer brought back, and the money that went back**, as storekeeper, accounts and sales staff, with the store app of pull request 194 and a part refund made at a real Medusa. The return was booked rightly, and then the storekeeper's list asked to pack the same goods again: ERPNext takes a return off what was delivered. Such an order now waits for sales staff to say whether it is sent again. **After whatever undoes something, look at the next person's list again.**

**The customer's invoice of a shop's order**, as accounts, sales staff and storekeeper, with the store app's pull request 197. A web order had been packed, sent and paid, and nothing asked for its invoice, so the sale and its VAT were in no report. Walked: the invoice with the payment taken off it; money at the door, written down when it comes; a payment that was refused because the invoice came first; goods back with their credit note; money back while the customer keeps the goods, of exactly the amount, and the same goods coming back a week later. Each time what is still open on invoice, credit note and Sales Order was read back. ERPNext counts every product on a credit note as brought back and refused the later one, so money without goods stands on a row without a product.

**Two people with the same list open.** On that walk the second person's page was a few minutes old. It still showed the credit note for 15.00 that accounts had booked, and the press opened a credit note for the whole invoice of 75.00. Now the second press opens what the first person began, or says that it is done and reads the page again. Tried with two browsers for invoices; the same rule was then put behind bills, payments, receipts, orders, moves and Delivery Notes and is held by tests there. **Leave one browser open while the other works.**

**When a customer comes back about an order**, as sales staff, storekeeper, accounts and a support login (Sales User with Maintenance User), the last one on a phone, with the store app's pull request 198 and real cancellations and refunds at Medusa. Walked:

- a torn glove brought back, the same again sent, both invoices booked;
- an order stopped while the customer was on the phone, and carried on when they wanted it after all;
- a packed parcel stopped before it left: ERPNext itself refused to send it. Then the order was cancelled at Medusa, its Sales Order cancelled in one press, the parcel put back on the shelf, the payment and the money that went back booked and set against each other. Read back: nothing is open on either;
- goods back for their money, and money back for goods the customer keeps;
- two warranty claims from the order to their end and back; a complaint.

What was changed because of it and is worth knowing for the next page: **every dark button was dead on one of the two places it stands.** The order's own page and the line over ERPNext's forms show the same buttons, and all walks before had pressed them on the forms; on the order's page three of them did nothing and left the page dead. **Ask what the person knows already**: with the goods back in stock and "wants the money back" written on the order, the page asked whether to send the goods again. **A window lost the first letters**: Frappe writes the boxes of a window afresh a tenth of a second after one was left, where the window uses `depends_on`, and a person who types on at once loses what was typed in that time. **A shop's cancellation has three ends**, the Sales Order, the parcel and the money, and only the first had anybody's name on it. **Do the steps in the other order too**: with the refund made before the invoice and not after it, nobody was asked for the credit note, and the invoice stood too high.

**A refund in two parts before the parcel left, and a link that is not for you**, as sales staff, storekeeper and accounts, with the store app's pull request 199: 5.00 and then 3.00 of 125.00 given back at Medusa. The page told staff to change the Sales Order beside a button that made its Delivery Note; it now asks whether the customer still gets all the goods. The storekeeper opened the address of the order's page that a colleague had passed on and met Frappe's own box, whose closing led away from the page. **Do the steps in the other order too, and open a colleague's address with the next person's login.**

**A busy day**, with 5,000 finished orders, 1,000 customers' requests and 100,000 updates of stock put on the practice system and taken away again (store app pull requests 201 and 202, PIM 158). The pages were slow, and worse, they were wrong: a list that reads the newest or oldest five hundred records and then chooses the ones that wait loses the one that waited longest. More than ten lists of the two apps did that. Then the numbers beside the headings were pressed: "Sent back to you 12" and "Customers' invoices 109" showed the first rows and led to none of the others. Every list opens in full now, and the way back from a form names it. "Is it in the shop?" for twenty products took 39 seconds and takes 1.2; the first page took 4 to 6 seconds and takes 1 to 2. **Fill the practice system before you believe a list, and press what stands under a number.**

**With our own rider, from the shelf to the cash box**, as storekeeper, as rider on a phone without a login, and as accounts, with the store app's pull request 200. The Dispatch Board had been built and tested and was off everywhere; nobody had looked at it on a screen. It asked customers who had paid at the shop for the whole price again, a rider could not say that nobody was there, and ERPNext refused every cash payment a rider wrote down, because its tests had pressed as Administrator what a person without a login presses. Rewritten, then walked:

- two orders on one run, the link on the phone: one delivered with a wrong code, too little cash and then the right code and cash; one not delivered, with why;
- that one sent again, and written down by the shop for a rider who rang;
- an order paid at Medusa: "Paid already. Collect nothing"; given up at the door, then with a courier from the order's own page;
- a run taken back, a link stopped, an order the customer had fetched already, and that undone;
- the cash counted wrong, which books nothing and names the order, and counted right: Payment Entry, Journal Entry and Sales Order read back.

What to take from it: **test a page without a login as somebody without a login.** And a run that was taken back still held its orders on their own pages: **Discard** on a draft cancels the record and leaves its lines marked as a draft's in Frappe 16. A buyer's Material Request vanished from the list the same way. The store app now cancels the lines too.

Not walked: any of this on staging, any of it by real staff without help, a picture that the AI refines a second time (no key), and a trade price that the store app itself sent to Medusa.

## The same tasks counted on two versions

The owner's brief asks for "before and after using the same task, role and viewport". Counted on 27 December 2026 with `person.js` on the practice system, at 1366 by 900. Before: PIM 0.38.0 with store app 0.32.0, the pair the owner had walked on staging. After: PIM 0.42.1 with store app 0.36.1, and the pull requests PIM 155 and store app 186.

| Task, and who | Before | After |
|---|---|---|
| Storekeeper: a carton of 72 pieces from the first page to the shelf | 17 presses, 12 pages, one step back, the shelf's warehouse typed by heart, one refusal. 6 presses had to be found. The first page said nothing of the delivery. | 8 presses, 5 pages, nothing typed. None had to be found. |
| Sales staff: a customer's request written down | 5 presses, of which one Save was lost and one refused for a missing shop; 5 boxes, 3 pages | 2 presses, 4 boxes, the shop filled in |
| Buyer: from the first page to the order placed | 13 presses, 6 pages, 2 boxes. 3 had to be found. The first Save was lost. | 8 presses, 3 pages, 2 boxes. None had to be found. |
| Storekeeper: a paid order out of the door | 10 presses, 9 pages, one step back, the order's number to be known. 5 had to be found. | 5 presses, 3 pages. None had to be found. |
| Editor: category, material, two colours with their stock items, general details finished | 14 presses. None was named by the dark button; two dark buttons stood on the screen at once and neither was the thing to do. 11 had to be found. | 13 presses for the same part. 10 are the one dark button, the others answer the question in front of the person. With the checked text of the pack, which is new, 17. |
| Cashier: one of three pieces brought back | Not possible | Possible |
| Manager: a product a shop did not take | The page led nowhere | The reason, and one press |

How to read it: opening a menu counts as a press. The person who counted knows ERPNext and the apps, so somebody new would need more on both sides, and more so on the older one. "Had to be found" is what the program could tell: neither the dark button nor a line of the person's own list. How long somebody looks before pressing cannot be counted by a program; that needs real staff, and their trial without help has not been run.

## One walk by hand

```bash
node sites/journeys/walk/go.js editor 1280x900 first-look \
  "press:button:Add a product" "look:what-is-offered" back "words:40"
```

The first three words are the login (the part before the @), the size of the screen and a name for the pictures. Each further word is one step; `go.js` lists them at its top. `press:button:=Close` presses the button whose words are exactly "Close"; without the `=` the first control that contains the words is pressed, which may be another one.

## What the walks taught about writing them

- A press is counted only when a person would make it. Typing and choosing are counted apart, and so are the browser's own Back, Forward and refresh.
- ERPNext's own forms do not tie a label to its box. The helper then takes the first box after the words, and that it has to is worth a line in the findings: a screen reader meets a box without a name.
- Some boxes answer only to keys pressed one by one, so the helper types as a person does.
- After a press, wait for words, not for time. Where a walk does wait for time, it says why beside the line.
- Hold the mouse. `click()` presses and lets go at once; a person takes about a tenth of a second, and a page that draws itself anew in that time loses the press.
- Count the same task on the older version too. Faults one has got used to on the new version stand out beside the old one.
- Make a walk's records with `frappe.get_doc`. Importing one of ERPNext's own `test_*` modules, for a helper such as `make_stock_entry`, runs its whole test set-up on the site: sixteen test companies with their accounts, 99 boxes on ERPNext's forms and another time zone, from which every later record carried a time in the future.
- A walk that makes a record names it so that anybody can tell it is not real, and says so in the table above.
- Look at the page by hand with `go.js` before writing a line about it, and read the picture of a line that fails before calling it a finding. Three lines of 26 December were wrong before the page was: the search of My Work was held to hide the groups below it, which stay; the form of a Material Request for two customers has "Return to" the list where the form for one has "Return to the request"; and a row of "Goods to order for customers" opens a new Purchase Order, not the Material Request.
- A press that hands work to somebody else cannot be pressed twice. A walk with such presses takes a set of records of its own and says in the table that a set serves it once.
- A product's page scrolls inside its own box, so a picture of "the whole page" shows only the window. What was read for a line is in the line's "seen", taken from the page's words.
