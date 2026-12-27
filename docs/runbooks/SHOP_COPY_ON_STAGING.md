# Checking a fresh copy of the live shop on staging

The owner asked on 26 December 2026 for a fresh, complete copy of the live WooCommerce shop on staging: the same as the live shop, standing alone, with payments, customer messages and deliveries off, and connected to staging ERPNext only. The team that looks after the shop makes the one copy and switches over once it is checked. **This page is our side: the check.** It takes the owner's request point by point and says for each who checks it, how, and what is right.

**State of this page.** RECOMMENDED, not yet done. The program it uses, [`sites/shop_copy_check`](../../sites/shop_copy_check/README.md), is tried against stand-in shops, a practice shop with a real WooCommerce, and once as a visitor against real shops. It has not yet read a copy.

**The order of the work.** The copy has no address of its own before it is switched in, so nothing of this page can be run earlier. The copy's maker checks it and switches it in. Each team that puts its own work on the copy does so and says when it is ready. Then this page begins: the owner's key, the program, the walk. The copy is closed to visitors. How a copy is closed is not written here; [the program's page](../../sites/shop_copy_check/README.md#a-copy-that-is-closed-to-visitors) says what it does in each case. The walk of point 5 is done by a person who was let in, and the program reads what their browser called (part D).

**What is not on this page.** Where a shop runs, how it is reached, its backups, its plugins and what another team told us are not written on GitHub. Such details, the hours agreed with the other teams and every result of this check are in the project's private notes. Whoever runs a check is given what it needs with the instruction.

ERPNext's own steps at the switch (the connection, the owner's new key, the day orders are read from) are in [Walking the WooCommerce shop on staging](WOOCOMMERCE_SHOP_ON_STAGING.md), part "On a fresh copy of the live shop". They follow this check.

## Rules

1. **The live shop is only read, and only as a visitor.** The program asks it five things, five seconds apart, and nothing more once an answer takes longer than ten seconds. No key goes there. When the live shop is slow or its owner says to wait, nothing is asked of it: the checks of part B then wait, the others do not need it.
2. **Results stay private.** What runs on either shop, how the copy differs from the live shop and every number this check reads go to the owner in the project. On GitHub "the numbers match" or "two lines differ, sent privately" is enough.
3. **No screenshot and no copy of the copy's order list or customer list.** A result names test orders by their number and says nothing of any other order.
4. **Only keys made on the copy.** The owner makes them and is the only one who types them: one for ERPNext and, where no copy of its secret was kept, one for this check with permission Read, which the owner revokes when the check is done. They are used for the copy and nowhere else, and no other key is used for anything.
5. **The check changes nothing.** Its one write is the test order of point 5, on the copy, after point 4 is fine.
6. **A NOT RUN is not a pass.** Each one is either run later or named in the report as not checked.

## The owner's points, one by one

"The copy's maker" is the team that makes the copy. "The program" is `check_copy.py`; its checks are named A1 to D4 as it prints them.

### 1. A complete, accurate copy of the live shop

| Asked for | How it is checked | Right when |
|---|---|---|
| The WordPress installation, the theme, every plugin, each in the live shop's version | The copy's maker gives two lists, the live shop's and the copy's, privately. The program keeps the copy's list (`--facts`) and it is held against them. Where the owner makes a Read key on the live shop, `--facts-of` and `--compare` hold the two shops against each other | The lists agree, or each difference is in the list of what differs on purpose |
| WooCommerce's configuration, custom fields, pages, coupons, delivery areas | The copy's maker counts the rows of every table at the source and on the copy. The program's facts give the rows by kind on the copy | The counts agree, apart from what was emptied on purpose |
| The product catalogue and its prices | B2 and B3: the number of products and categories a visitor is shown, on both. B4: thirty products taken evenly from the whole list, on both: name, code, kind, prices, number of pictures, categories, choices | The same on both. A product missing on the copy is WRONG. A difference in one or two products is read by a person: the live shop goes on changing after the copy |
| The media | B5: the first picture of twenty products loads from the copy itself. The copy's maker gives the number of files and their size, at the source and on the copy | Pictures come from the copy |
| Optimisations and tunings | They are in the copy with everything else. What is switched off on purpose is in the list of what differs | Each one is either the same or in that list |
| Existing integrations | The copy's maker lists each connection the live shop has, and for each: disconnected on the copy, or pointed at a test account. B1 shows from outside what answers on one shop and not on the other | Every line of B1 is explained by that list |
| The list of what differs on purpose | Written by the copy's maker, added to by each team that puts its own work on the copy afterwards | It exists, and the report to the owner carries it |

### 2. The live shop is not changed

| Asked for | How it is checked | Right when |
|---|---|---|
| Nothing written to the live shop, its data as it was | The copy's maker says how the copy was taken, and that nothing was installed or changed at the live shop for it. From outside we can see only that the live shop still answers and shows the number of products it showed before | The statement is there. The live shop answers as before |
| The copy does not lean on the live shop | A2 and A5: the copy does not say it is the live shop, and none of its pages uses the live shop's address. On a copy closed to visitors A5 reads only the closed page, and two checks answer instead. B6: the live shop's address is nowhere in the data the copy holds of its products, from which its pages are made. D2: on the walk of point 5 the browser called the live shop not once. The copy's maker confirms that no connection of the copy leads to the live shop or to an account the live shop uses | A2 fine, A5 or B6 and D2 fine, and the confirmation |

### 3. Staging stands alone

| Asked for | How it is checked | Right when |
|---|---|---|
| Its own address | A1, A2, C1 | Fine |
| Its own database and login, its own security keys | The copy's maker's word, with how. It cannot be seen from outside | Stated |
| Its own key | The owner reads the key list at the copy: it holds the keys made there by the owner and no other | After the check one key is left, made on the copy |
| Out of search engines, and closed to strangers and robots | A3, and a sign-in or an allow-list in front of the copy | A3 fine, with a sign-in or an allow-list in front |
| Its own integrations | As under point 1: disconnected or on test accounts. A4: its pages report visitors to nobody. On a copy closed to visitors A4 reads only the closed page, and D3 and D4 answer instead, from the walk of point 5 | A4 or D3 fine, and each host of D4 explained |

### 4. Payments, customer messages and deliveries are off

| Asked for | How it is checked | Right when |
|---|---|---|
| No real payment | C2 and C3 | Both fine. Pay on delivery alone is the simplest set-up for tests |
| No message to a customer | C5 says how many of WooCommerce's e-mails are on. The copy's maker says how mail and text messages are stopped. Proof is in point 5 | The record of stopped mail shows the test order's mail |
| Nothing left over goes out | The copy's maker says what waited and was cleared or stopped before the copy first ran. C1's note says whether timed jobs run now | Stated, with the number |
| Nobody else is told | C4 | Fine |
| No real delivery | C6 names the delivery choices that are not WooCommerce's own. Their makers confirm that the copy calls no courier and no rider and sends no message | C6 fine, or the makers' confirmation for each choice it names |
| Only test orders are worked on | C7 counts. Nobody completes, refunds, cancels or re-sends an order that is not a test order of this check or of a walk | Agreed by every team that works on the copy |

### 5. It loads, and the essentials work

Done by a person who is let in, in a window of a phone's width, **after point 4 is fine**:

1. The front page, a category, the search, a product with one version and a product with choices: each can be read, with its pictures and its price.
2. The basket: put two in, change to one.
3. The checkout as a guest, with a name that says it is a test, an e-mail address ending in `.test`, a phone number that is nobody's. Collection at the shop where it is offered, pay on delivery. The page "Order received" shows a number.
4. The record of stopped mail shows that order's e-mails.
5. The shop's admin opens for an administrator: Orders, Products, WooCommerce's status page.

Where the copy is closed to visitors, the browser keeps the list of what it called during steps 1 to 3, and the program reads it with `--called` ([how the list is made](../../sites/shop_copy_check/README.md#a-copy-that-is-closed-to-visitors)). The list stays in the private folder and is deleted after the check. The person signs out when the walk is over.

Right when each step can be done, nothing reached a real person, D2 and D3 are fine and each host of D4 is explained. The result names the test order by its number.

### 6. Connected to staging ERPNext, and to no other

| Asked for | How it is checked | Right when |
|---|---|---|
| Only staging ERPNext is told by the shop | C4 with `--erpnext` | Fine |
| ERPNext staging reads this shop and no other | The eight steps of [the staging walk's part for a fresh copy](WOOCOMMERCE_SHOP_ON_STAGING.md) | Each "You should see" there |
| A new order is not taken for an old one | C8 with `--above` and the highest order number ERPNext staging holds for this connection. Where the copy holds no order, a person reads the number of the first new order before ERPNext reads any | Fine, or that number is higher |
| Nothing reached production | Read on production before the switch and after the checks: no Store Connection for this shop, or every box of it unticked; no store order newer than the switch | Nothing |
| Order reading starts with the switch | Order reading stays off until this page is done. It then starts from the day of the switch, never earlier | Read back on the connection |

### 7. The report to the owner

The staging address. What was copied, with the counts that agree. What was checked and how, with each NOT RUN named. What differs from the live shop on purpose. What needs attention. And, in plain words, what the copy holds and who can reach it.

## Running the program

```bash
# what a visitor can read. On a closed copy this shows that a stranger gets the closed page and nothing else
python sites/shop_copy_check/check_copy.py --copy https://<the copy> --live https://<the live shop> --no-key

# where the web server asks everybody for a name and a password: add --let-in to this one and to the next.
# The program asks for them at a prompt and reads the pages as a person who was let in
python sites/shop_copy_check/check_copy.py --copy https://<the copy> --live https://<the live shop> --no-key --let-in

# with the owner's key, typed by the owner at the prompt
python sites/shop_copy_check/check_copy.py --copy https://<the copy> --live https://<the live shop> \
    --copied-at <when the live shop was read> --erpnext https://<staging ERPNext> --above <highest order number ERPNext holds> \
    --facts <a private folder>

# after the walk of point 5 on a closed copy: what the signed-in browser called. Neither shop is asked anything
python sites/shop_copy_check/check_copy.py --called <a private folder>/walk.har --copy https://<the copy> --live https://<the live shop>
```

What it prints goes to the thread that checks the copy, privately. Run it again after each team has put its own work on the copy: what is installed later can change what the first run found fine.

## If a check is WRONG

The copy is not switched in, or, if it already is, ERPNext's connection stays as it is: not live, every box unticked. The line goes to the copy's maker privately. The check is run again after the repair, whole.
