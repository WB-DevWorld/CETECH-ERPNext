# A test site made ready for staff

Before staff test a site, what is built has to be on there, and nothing on it may reach a real shop, a real customer or real money. Three programs for that. Both run in the application's backend container, from the bench's `sites` folder, as plain Python. Their lists and their output name accounts, shops and logins: private, never in this repository.

**State.** Tried on the practice system with a real WooCommerce on 31 December 2026, with PIM 0.44.0 and store app 0.38.0: refused for a shop not named, applied, a second run with nothing left to change, taken back. `riders.py` was tried there the same day: refused without the mark `cetech_sample_products` in the site's settings, dry run, applied, a second run with nothing left to do, and a courier's Shipment made on the screen afterwards as a storekeeper. Tests of the decisions: `python3 -m unittest discover -s sites/staff_test`. Whether and when they ran on a site stands in the project's private notes. Never on production.

| Step | Command | Go on when |
|---|---|---|
| 1. Read | `../env/bin/python read_state.py <site> > state.txt` | You have read which shop each connection leads to |
| 2. Write the list | By hand, from the state: see the top of `switches.py`. A box whose other half is missing (an account, a key, a shop's plugin) stays out of the list and goes in the report with its reason | |
| 3. Try it | `../env/bin/python switches.py <site> --list on.json --shops <test shop's host>` | It is not REFUSED, and each LEFT OUT line is understood |
| 3a. The riders' board | Only where the list turns the Dispatch Board on: `../env/bin/python riders.py <site> --company "<company>" --street "..." --city "..." --phone "..."`, read it, then again with `--apply` | A second run says "there" for all three. Without a vehicle and a place to fetch parcels the board offers neither a rider nor a courier, and a storekeeper cannot go on after **Send it out** |
| 4. Backup, then apply | the same with `--keep before.json --apply` | A second run of step 3 says 0 would change |
| 5. Look | A product to the shop, an order back, one delivery, each on the screen as the person whose work it is | |
| Way back | `../env/bin/python switches.py <site> --undo before.json --shops ... --apply` | |

**What stops it.** A connection or external instance whose address is not one of the named test shops, mail that can leave, or a payment key that is not a test key: then nothing at all is written. A single line that the apps refuse is left out and named, and the rest goes on.

**What it can't see.** What the test shop itself reaches: its mail, its payment methods, its couriers. That is read at the shop, first.

**The shop itself** is read by `read_shop.php`, from inside the test shop, with WP-CLI: `wp eval-file read_shop.php <live shop's host>`. It says what stops mail, which ways to pay are on and whether a live key is held, whom the shop tells, which settings name the live shop, and what stands there. It changes nothing and prints no key. It ends with 1 when something is WRONG; each LOOK is for a person. Tried on the practice shop only.
