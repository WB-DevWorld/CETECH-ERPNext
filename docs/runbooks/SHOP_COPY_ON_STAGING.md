# Checking a fresh copy of the live shop on staging

The owner asked on 26 December 2026 for a fresh, complete copy of the live WooCommerce shop on staging: the same as the live shop, standing alone, with payments, customer messages and deliveries off, and connected to staging ERPNext only. The team that looks after the shop makes the one copy, beside the staging shop of that day, and switches over once it is checked. **This page is our side: the check.** It takes the owner's request point by point and says for each who checks it, how, and what is right.

**State of this page.** RECOMMENDED, not yet done. The program it uses, [`sites/shop_copy_check`](../../sites/shop_copy_check/README.md), is tried against stand-in shops only.

ERPNext's own steps at the switch (the connection, the owner's new key, the day orders are read from) are in [Walking the WooCommerce shop on staging](WOOCOMMERCE_SHOP_ON_STAGING.md), part "On a fresh copy of the live shop". They follow this check.

## Rules

1. **The live shop is only read, and only as a visitor.** The program asks it eight things, five seconds apart, and nothing more once an answer takes longer than ten seconds. No key of ours ever goes there. When the live shop is slow or its owner says to wait, nothing is asked of it: the checks of part B then wait, the others do not need it.
2. **Results stay private.** Which plugins and versions run on either shop, how the copy differs from the live shop, how many orders and customers it holds: none of it goes into a repository, an issue or a pull request. On GitHub "the numbers match" or "two lines differ, sent privately" is enough. The result of this page goes to the owner in the project, not here.
3. **The copy holds real customers' details.** No screenshot and no copy of its order list or customer list. A result names test orders by their number and says nothing of any other order.
4. **Keys.** The owner makes one key on the copy and types it himself. A key seen on the copy is never used anywhere else, and a key that came with the copy is the live shop's: it is not used, it is removed.
5. **The check changes nothing.** Its one write is the test order of part E, on the copy, after part D is fine.
6. **A NOT RUN is not a pass.** Each one is either run later or named in the report as not checked.

## The owner's points, one by one

"The copy's maker" is the team that makes the copy. "The program" is `check_copy.py`; its checks are named A1 to C8 as it prints them.

### 1. A complete, accurate copy of the live shop

| Asked for | How it is checked | Right when |
|---|---|---|
| The WordPress installation, the theme, every plugin, each in the live shop's version | The copy's maker gives two lists, the live shop's and the copy's, privately. The program keeps the copy's list (`--facts`) and it is held against them. Where the owner makes a Read key on the live shop, `--facts-of` and `--compare` hold the two shops against each other plugin by plugin | The lists agree, or each difference is in the list of what differs on purpose |
| WooCommerce's configuration, custom fields, pages, coupons, delivery areas | The copy's maker counts the rows of every table at the source and on the copy. The program's facts give the rows by kind on the copy | The counts agree, apart from the tables emptied on purpose |
| The product catalogue and its prices | B2 and B3: the number of products and categories a visitor is shown, on both. B4: sixty products taken evenly from the whole list, on both: name, code, kind, prices, number of pictures, categories, choices | The same on both. A product missing on the copy is WRONG. A difference in one or two products is read by a person: the live shop goes on changing after the copy |
| The media | B5: the first picture of twenty products loads from the copy itself. The copy's maker gives the number of files and their size under uploads, at the source and on the copy | Pictures come from the copy. None comes from the live shop |
| Optimisations and tunings | The caches, the picture optimiser and their settings are in the copy with everything else. What is switched off on purpose (a cache's link to the live shop's store, a licence tied to the live address) is in the list of what differs | Each one is either the same or in that list |
| Existing integrations | The copy's maker lists each connection the live shop has, and for each: disconnected on the copy, or pointed at a test account. B1 shows from outside which plugins answer on one shop and not on the other | Every line of B1 is explained by that list |
| The list of what differs on purpose | Written by the copy's maker, added to by each team that puts its own work on the copy afterwards | It exists, and the report to the owner carries it |

### 2. The live shop is not changed

| Asked for | How it is checked | Right when |
|---|---|---|
| Nothing written to the live shop, its data as it was | The copy's maker says how the copy was taken: the files read, the database read without locking it, nothing installed and no setting changed there. From outside we can see only that the live shop still answers and shows the number of products it showed before | The statement is there. The live shop answers as before |
| The copy cannot reach back | A2 and A5: the copy does not say it is the live shop, and none of its pages uses the live shop's address. The copy's maker confirms that the copy has no link to the live shop's cache, picture store, hub or statistics | A2 and A5 fine, and the confirmation |

### 3. Staging stands alone

| Asked for | How it is checked | Right when |
|---|---|---|
| Its own address | A1, A2, C1 | Fine |
| Its own database and login, its own security keys | The copy's maker's word, with how. It cannot be seen from outside | Stated |
| Its own keys | The copy's maker removes every key, application password and signed-in session that came with the copy. The owner then reads the key list at the copy (WooCommerce, Settings, Advanced, REST API): it holds the one key he made | One key, newer than the copy |
| Out of search engines, and closed to strangers and robots | A3, and what stands in front of the copy. Asking search engines to stay away does not stop a robot that does not listen, and a robot that follows every basket link is real work for the server the copy shares. A sign-in or an allow-list in front does stop it | A3 fine, with a sign-in or an allow-list in front |
| Its own integrations | As under point 1: disconnected or on test accounts. A4: its pages report visitors to nobody | A4 fine |

### 4. Payments, customer messages and deliveries are off

| Asked for | How it is checked | Right when |
|---|---|---|
| No real payment | C2: no method that moves money by itself is switched on outside its test mode. C3: no method holds what looks like a live key, switched on or not | Both fine. Pay on delivery alone is the safest set-up for tests |
| No message to a customer | C5 says how many of WooCommerce's e-mails are on, so the block below them is what protects customers. The copy's maker says how mail and text messages are stopped. Proof is in part E | The block's record shows the test order's mail stopped |
| Nothing left over from the live shop goes out | The copy's maker cleared or stopped the jobs that waited when the live shop was read, and a newsletter plugin's waiting sends, before the copy first ran. C1's note says whether timed jobs run now | Stated, with the number of jobs cancelled |
| Nobody else is told | C4: no webhook tells anybody but staging ERPNext | Fine |
| No real delivery | C6 names the delivery choices that are not WooCommerce's own. Their makers confirm that the copy calls no courier and no rider and sends no message | C6 fine, or the makers' confirmation for each choice it names |
| Real customers' open orders are left alone | C7 counts the copied orders that are still open. Nobody completes, refunds, cancels or re-sends one: each would be a message or a booking for a real person | Agreed by every team that works on the copy |

### 5. It loads, and the essentials work

Done by a person who is let in, in a window of a phone's width, **after point 4 is fine**:

1. The front page, a category, the search, a product with one version and a product with choices: each can be read, with its pictures and its price.
2. The basket: put two in, change to one.
3. The checkout as a guest, with a name that says it is a test, an e-mail address ending in `.test`, a phone number that is nobody's. Collection at the shop where it is offered, pay on delivery. The page "Order received" shows a number.
4. The mail block's record shows that order's e-mails, stopped.
5. The shop's admin opens for an administrator: Orders, Products, WooCommerce's status page.

Right when each step can be done and nothing reached a real person. The result names the test order by its number.

### 6. Connected to staging ERPNext, and to no other

| Asked for | How it is checked | Right when |
|---|---|---|
| Only staging ERPNext is told by the shop | C4 with `--erpnext` | Fine |
| ERPNext staging reads this shop and no other | The eight steps of [the staging walk's part for a fresh copy](WOOCOMMERCE_SHOP_ON_STAGING.md): the connection's address is the copy's, the owner's new key, Test the connection, Only Orders Placed From the day of the switch | Each "You should see" there |
| A new order is not taken for an old one | C8 with `--above` and the highest order number ERPNext staging holds for this connection | Fine |
| Nothing reached production | Read on production before the switch and after the checks: no Store Connection for this shop, or every box of it unticked; no store order newer than the switch | Nothing |
| Old orders stay out of ERPNext | Order reading stays off until this page is done. It then starts from the day of the switch, never earlier | Read back on the connection |

### 7. The report to the owner

The staging address. What was copied, with the counts that agree. What was checked and how, with each NOT RUN named. What differs from the live shop on purpose. What needs his attention. And, in plain words, what personal data the copy holds: the number of orders and of customer accounts, with names, addresses, phone numbers and e-mail addresses, and who can reach it.

## Running the program

```bash
# before the owner's key exists, if the copy can be reached: what a visitor can read
python sites/shop_copy_check/check_copy.py --copy https://<the copy> --live https://<the live shop> --no-key

# with the owner's key, typed by him at the prompt
python sites/shop_copy_check/check_copy.py --copy https://<the copy> --live https://<the live shop> \
    --copied-at <when the live shop was read> --erpnext https://<staging ERPNext> --above <highest order number ERPNext holds> \
    --facts <a private folder>
```

What it prints goes to the thread that checks the copy, privately. Run it again after each team has put its own work on the copy: a plugin installed later can switch a payment method or a webhook on again.

## If a check is WRONG

The copy is not switched in, or, if it already is, ERPNext's connection stays as it is: not live, every box unticked. The line goes to the copy's maker in words that name no key and no customer. The check is run again after the repair, whole.
