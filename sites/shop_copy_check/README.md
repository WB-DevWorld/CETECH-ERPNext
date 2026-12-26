# Checking a copy of a live WooCommerce shop from outside

`check_copy.py` reads a fresh copy of a live shop and says, check by check, whether it is safe and whether it holds what the live shop shows. It only asks. Nothing is changed at the copy or at the live shop.

**Why.** A copy of a live shop holds everything the live shop holds: real customers and their orders, the payment plugins' live keys, webhooks, e-mails that wait to be sent. Whoever makes the copy switches these off before it first runs. This is the second pair of eyes, from outside, by somebody else: is it the copy that answers and not the live shop, can it take real money, whom does it tell, does it show the same products at the same prices, and what runs on it.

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

It asks for the Consumer key and the Consumer secret without showing them, or reads them from `WOO_KEY` and `WOO_SECRET`. They are never arguments and are written to no file. The key is one **made on the copy**, of an administrator. Python's own library is all it needs.

It ends with **0** when no check is WRONG, **1** when one is, **2** when it was refused.

## How it treats the two shops

**The live shop** is read as any visitor reads it: its public index and its public list of products. With the usual `--sample` that is eight questions, five seconds apart, none asked twice. When one answer takes longer than ten seconds, the live shop is asked nothing more in that run, and the checks that needed it say NOT RUN: a shop that is busy with its customers is not leaned on. `--live-pause`, `--live-slow` and `--sample` change the three numbers. **No key is ever sent to the address given as `--live`.** Leave `--live` out and only the copy is read.

**The copy** is read as a visitor first. The key is sent only when the shop that answers at `--copy` names that address as its own. A copy whose address was not replaced still says it is the live shop, and gets no key.

## What each line means

| Mark | Meaning |
|---|---|
| `fine` | Read, and as it should be |
| `WRONG` | Read, and not as it should be. The copy is not used until it is put right |
| `LOOK` | Read, and a person decides: the line says what to hold it against |
| `NOT RUN` | Could not be read, with the reason. It is not a pass |

| Check | What is read |
|---|---|
| A1 | The front page answers, and does not send the visitor to another address |
| A2 | The shop's own index names the copy's address as its own, not the live shop's |
| A3 | Search engines are told to stay away, or cannot get in. Where the copy is open and only asks them to stay away, a note says that a robot which does not listen is kept out by a sign-in or an allow-list alone |
| A4 | The pages read load none of the usual counters and advertisers, which would count a staging visit as a real one |
| A5 | The live shop's address is in none of the pages read: not in a form, a script, a picture or a link |
| B1 | The plugins and parts that answer from outside are the same on both |
| B2, B3 | A visitor is shown the same number of products and of categories on both |
| B4 | Products taken evenly from the whole list are the same on both: name, code, kind, prices, number of pictures, categories, choices |
| B5 | Pictures load from the copy itself, not from the live shop |
| C1 | WordPress's two addresses are the copy's own. A note says whether its timed jobs run |
| C2 | No payment method that moves money by itself is switched on outside its test mode |
| C3 | No payment method holds what looks like a live key, switched on or not |
| C4 | No webhook tells anybody but the ERPNext given as `--erpnext` |
| C5 | How many of WooCommerce's e-mails are switched on, and the must-use plugins. Always LOOK: see below |
| C6 | Delivery choices at the checkout that are not WooCommerce's own, for their makers to answer for |
| C7 | How many orders and accounts of real people the copy holds, how many orders were placed since `--copied-at`, and how many copied orders are still open. Always LOOK: it is what the report tells the owner |
| C8 | With `--above`: a new order gets a number above the ones ERPNext already holds |

## What it prints, and what it never prints

Counts, product numbers, plugin and theme names with versions, payment method names, webhook topics with the host they tell. Never a key, never a setting's value, never a webhook's full address, never a customer's name, address, phone or e-mail, never an order's content.

`--facts` keeps what runs on the copy in `facts_copy.json`: the versions of WordPress, WooCommerce, PHP and the database server, the theme, every plugin with its version, switched on or off, the must-use plugins, and the number of rows by kind. **The folder is refused inside a git repository.** What runs on a shop, and how the copy differs from the live shop, stays private: it is never put into a repository, an issue or a pull request.

To hold the copy against the live shop plugin by plugin, the live shop's owner may make a **Read** key there and type it himself:

```bash
python sites/shop_copy_check/check_copy.py --facts-of https://<the live shop's address> --facts <a private folder> --name facts_live.json
python sites/shop_copy_check/check_copy.py --compare <a private folder>/facts_live.json <a private folder>/facts_copy.json
```

`--facts-of` asks a shop three things and nothing else. It is the one use in which a key goes to a live shop, so it is run on the owner's word only.

## What it cannot see

Each of these needs the word of whoever made the copy, with how it was done, or a person's look:

- **Whether mail is stopped.** A block below WooCommerce (at the server, or a must-use plugin) does not show in the API. Proof is one test order with an address ending in `.test` and the block's own record of the mail it stopped.
- **The waiting queue.** Jobs that waited at the live shop when it was read, and a newsletter plugin's waiting sends.
- **Keys that came with the copy.** WooCommerce's API does not list its own keys. Every key older than the copy is the live shop's and should be gone, as should application passwords and signed-in sessions.
- **Connections that plugins keep for themselves**: statistics, backups, a hub that manages the site, a newsletter service, a product feed, pings to search engines, a cache or picture store.
- **The database login, the security keys in the configuration file, and files outside the web folder.**
- **Pages behind a sign-in or behind "Coming soon".** A person who is let in looks at them.
- **That the live shop was only read.** From outside one sees only that it still answers and shows what it showed.

## How it was tried

- `test_check_copy.py`: twenty-four tests against two stand-in shops on the same machine. Among them: it only ever asks; the key never reaches the live shop; nothing secret or personal is printed; a copy that still says it is the live shop gets no key; a live key on a payment method, a webhook to a stranger, a counter in the page, a picture served by the live shop and a missing product are each found; a slow live shop is left alone after one question; a usual run asks the live shop eight times; a copy closed to visitors is compared through its key; the facts folder is refused inside a git repository.
- Not yet run against a real WooCommerce. What the API gives was read in WooCommerce's own code (the status, payment methods and settings controllers).
