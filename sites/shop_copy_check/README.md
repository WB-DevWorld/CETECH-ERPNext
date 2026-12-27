# Checking a copy of a live WooCommerce shop from outside

`check_copy.py` reads a fresh copy of a live shop and says, check by check, whether it is safe and whether it holds what the live shop shows. It only asks. Nothing is changed at the copy or at the live shop.

**Why.** Whoever makes a copy of a live shop for testing sets it up to stand alone: no real payment, no message to a customer, nobody told. This is the second pair of eyes, from outside, by somebody else: is it the copy that answers and not the live shop, can it take real money, whom does it tell, does it show the same products at the same prices, and what runs on it.

**It is not proof by itself.** It reads what a visitor and WooCommerce's own API can read. What it cannot see is listed below, and each of those needs the word of whoever made the copy, or a person's look. The page [Checking a fresh copy of the live shop on staging](../../docs/runbooks/SHOP_COPY_ON_STAGING.md) puts both together.

## Run it

```bash
# what a visitor can read: no key is asked for
python sites/shop_copy_check/check_copy.py --copy https://<the copy's address> --live https://<the live shop's address> --no-key

# the whole check, once the owner has made a key ON THE COPY
python sites/shop_copy_check/check_copy.py --copy https://<the copy's address> --live https://<the live shop's address> \
    --copied-at <the moment the live shop was read, like 2026-12-27T15:00:00> \
    --erpnext https://<staging ERPNext's address> --above <the highest order number ERPNext holds for this shop> \
    --facts <a private folder>
```

```bash
# a copy that is closed to visitors: what the browser of a signed-in person called while they walked it
python sites/shop_copy_check/check_copy.py --called <a private folder>/walk.har \
    --copy https://<the copy's address> --live https://<the live shop's address>
```

Where the web server in front of the copy asks everybody for a name and a password, add `--let-in` to either of the first two: the program asks for them without showing them (or reads `COPY_NAME` and `COPY_PASSWORD`) and reads the pages as a person who was let in. It first reads what a stranger gets, without them. They go to the copy's address only, never together with the key, and are written to no file.

It asks for the Consumer key and the Consumer secret without showing them, or reads them from `WOO_KEY` and `WOO_SECRET`. They are never arguments and are written to no file. The key is one **made on the copy**, of an administrator, and **Read** is enough. WooCommerce shows a key's secret only once, when it is made. If the owner kept no copy of the key that ERPNext uses, they make a second one for this check and revoke it afterwards; nobody reads the first one out of ERPNext. Python's own library is all it needs.

It ends with **0** when no check is WRONG, **1** when one is, **2** when it was refused.

## How it treats the two shops

**The live shop** is read as any visitor reads it: its public index and its public list of products. With the usual `--sample` that is five questions, five seconds apart, none asked twice. When one answer takes longer than ten seconds, the live shop is asked nothing more in that run, and the checks that needed it say NOT RUN: a shop that is busy with its customers is not leaned on. `--live-pause`, `--live-slow` and `--sample` change the three numbers. **No key is ever sent to the address given as `--live`.** Leave `--live` out and only the copy is read.

**The copy** is read as a visitor first. The key is sent only when the shop that answers at `--copy` names that address as its own. A copy whose address was not replaced still says it is the live shop, and gets no key. Where the shop's index is closed to visitors, the shop is asked with its key which address it calls its own, and that is the only thing asked with the key until the answer is yes.

## A copy that is closed to visitors

**By the web server, with a name and a password asked of everybody.** Without `--let-in`, A1 says so, A3 says that search engines and strangers are kept out, the pages are NOT RUN, and the key still reads parts B and C where the web server lets keyed questions through. With `--let-in` the program reads the pages, the public product list and the pictures as a person who was let in, and every check runs.

**By the shop itself.** A copy that lets in only people who are signed in, or who know a password, shows this program one page, whatever is asked for: its sign-in page, its password page or its "Coming soon" page. The program asks for a page that cannot exist: an open shop says "not found", a closed one gives its one page. A1 and A3 then say that strangers and search engines are kept out, which is what is wanted, and A4 and A5 say LOOK: the one page that came says nothing about the pages behind it. Where the door also stands in front of the picture files, B5 says LOOK for them. The key still reads everything of parts B and C, and B6 searches the products' own data, from which the pages behind the door are made.

The pages behind are walked by a person who is signed in (point 5 of [the page](../../docs/runbooks/SHOP_COPY_ON_STAGING.md)), and `--called` reads what their browser called on that walk. It takes one or more files:

- **A HAR file.** In the browser's developer tools, open Network and tick "Preserve log" before the walk. After it, export the list as HAR, **sanitised**, which is the browser's usual choice. The other export holds the sign-in cookie, which is as good as a password until the person signs out.
- **A list with one address on a line**, as an assistant that drives the browser can write it from the tab's network requests. Other words on a line are ignored.

With `--called` neither shop is asked anything and no key is asked for. The file holds the addresses whole, with what the pages put into them, so it is kept in the private folder and deleted after the check. The program prints host names and counts and nothing else of it.

## What each line means

| Mark | Meaning |
|---|---|
| `fine` | Read, and as it should be |
| `WRONG` | Read, and not as it should be. The copy is not used until it is put right |
| `LOOK` | Read, and a person decides: the line says what to hold it against |
| `NOT RUN` | Could not be read, with the reason. It is not a pass |

| Check | What is read |
|---|---|
| A1 | The front page answers, and does not send the visitor to another address. Where a name and a password are asked of everybody: a stranger is refused, and with `--let-in` the front page answers |
| A2 | The shop's own index names the copy's address as its own, not the live shop's. Where the index is closed to visitors, the shop says so when asked with its key |
| A3 | Search engines are told to stay away, or cannot get in. Where the copy is open and only asks them to stay away, a note says that a robot which does not listen is kept out by a sign-in or an allow-list alone |
| A4 | The pages read load none of the usual counters and advertisers, which would count a staging visit as a real one. LOOK when only the closed page of a closed shop came |
| A5 | The live shop's address is in none of the pages read: not in a form, a script, a picture or a link. LOOK when only the closed page of a closed shop came |
| B1 | The plugins and parts that answer from outside are the same on both |
| B2, B3 | A visitor is shown the same number of products and of categories on both |
| B4 | Products taken evenly from the whole list are the same on both: name, code, kind, prices, number of pictures, categories, choices |
| B5 | Pictures load from the copy's own files, not from the live shop's. A picture service outside the shop that serves them is named, for a person to say whose account it is |
| B6 | With the key: the live shop's address is nowhere in the data the copy holds of the products compared, or of its own first ones where none were compared. WRONG when a product's page or picture address is the live shop's. LOOK when the address is written in a text or a field: the line names the products and the fields, never what is written |
| C1 | WordPress's two addresses are the copy's own. A note says whether its timed jobs run |
| C2 | No payment method that moves money by itself is switched on outside its test mode. A note says what the checkout offers a visitor with an empty basket: a plugin of the copy can hold a method back that is switched on |
| C3 | No payment method holds what looks like a live key. WRONG when the method is switched on in test mode and the live key is kept beside it, one tick away. LOOK when the method is switched off |
| C4 | No webhook tells anybody but the ERPNext given as `--erpnext` |
| C5 | How many of WooCommerce's e-mails are switched on, and the names of the must-use plugins. Always LOOK: see below |
| C6 | Delivery choices at the checkout that are not WooCommerce's own, for their makers to answer for |
| C7 | How many orders and accounts the copy holds, how many orders were placed since `--copied-at`, and how many orders are still open. Always LOOK: the report to the owner carries it |
| C8 | With `--above`: a new order gets a number above the ones ERPNext already holds. LOOK when the copy holds no order, because its next number can't be read then |
| D1 | With `--called`: how many calls the browser made on the walk, and how many of them to the copy itself |
| D2 | None of them went to the live shop, directly or through a picture service that fetches the live shop's files |
| D3 | None of them went to the usual counters and advertisers. A practice order would be counted there as a real sale |
| D4 | Every other host the pages called, with how often. LOOK: a person says for each whose it is. A payment provider's own script is named as such: loading it moves no money, and C2 says whether the method could charge |

## What it prints, and what it never prints

Counts, product numbers, plugin and theme names with versions, payment method names, webhook topics with the host they tell, and the hosts a walk called. Never a key, never the name and password of `--let-in`, never a setting's value, never a webhook's full address, never a customer's name, address, phone or e-mail, never an order's content.

`--facts` keeps what runs on the copy in `facts_copy.json`: the versions of WordPress, WooCommerce, PHP and the database server, the theme, every plugin with its version, switched on or off, the must-use plugins, and the number of rows by kind. **The folder is refused inside a git repository.** What runs on a shop, and how the copy differs from the live shop, stays private: it is never put into a repository, an issue or a pull request.

To hold the copy against the live shop plugin by plugin, the live shop's owner may make a **Read** key there and type it in themselves:

```bash
python sites/shop_copy_check/check_copy.py --facts-of https://<the live shop's address> --facts <a private folder> --name facts_live.json
python sites/shop_copy_check/check_copy.py --compare <a private folder>/facts_live.json <a private folder>/facts_copy.json
```

`--facts-of` asks a shop three things and nothing else. It is the one use in which a key goes to a live shop, so it is run on the owner's word only.

## What it cannot see

Each of these needs the word of whoever made the copy, with how it was done, or a person's look:

- **Whether mail is stopped.** How mail is stopped below WooCommerce does not show in the API. Proof is one test order with an address ending in `.test` and the record of the mail that was stopped.
- **What waited to be sent or done** when the live shop was read.
- **The shop's own key list.** WooCommerce's API does not list its keys. The owner reads the list in the shop's admin: it holds the key made on the copy and no other.
- **Connections that plugins keep for themselves**, to services outside the shop.
- **The database login, the security keys in the configuration file, and files outside the web folder.**
- **Pages behind a sign-in or behind "Coming soon".** A person who is let in looks at them. `--called` then reads what their browser called, and nothing else of those pages: whether a page looks right is the person's to say.
- **That the live shop was only read.** From outside one sees only that it still answers and shows what it showed.

## How it was tried

- `test_check_copy.py`: thirty-nine tests against two stand-in shops on the same machine. Among them: it only ever asks; the key never reaches the live shop; nothing secret or personal is printed; a copy that still says it is the live shop gets no key; a live key on a payment method, a webhook to a stranger, a counter in the page, a picture served by the live shop and a missing product are each found; a slow live shop is left alone after one question; a usual run asks the live shop five times; a copy closed to visitors is compared through its key, and its closed page is not taken for its pages; a copy whose pages ask for a password and whose index is closed is still read with its key, after it has said that the address is its own, and a shop that says otherwise is asked nothing more; an open shop with a sign-in box on its pages is not taken for a closed one; behind a web server that asks everybody for a name and a password, a stranger's answer is read first and the pages are read with `--let-in`, a wrong password is said and nothing is guessed, and neither is printed; the live shop's address in a product's text is found and what is written there is not printed; a walk's calls to the live shop, to a counter and to other hosts are told apart, nothing of an address but its host is printed, and neither shop is asked meanwhile; the facts folder is refused inside a git repository.
- On the practice shop of [the WooCommerce journeys](../woo_journeys/README.md) (WordPress 7.2, WooCommerce 11.4.1), 26 December 2026, with an administrator's key: every check of part C came, and each number it gave was the number read from the shop directly (webhooks, orders by state, accounts, payment methods, delivery choices).
- The visitor part ran once against a real staging shop and a real live shop the same day: three questions to the live shop. Two faults it showed in the program were repaired (a list that comes whole carries no count; an address in a page's description is not a script).
- `--called` read a real list the same day: every address one view of a real staging shop's front page wanted to call, written by a browser that let through only the calls to that shop itself. It told the shop's own calls, a counter and another host apart.
- The visitor part read a real closed copy the same evening, with five questions: it said what stands in front of it and that search engines are told to stay away, and ran nothing it could not read.
