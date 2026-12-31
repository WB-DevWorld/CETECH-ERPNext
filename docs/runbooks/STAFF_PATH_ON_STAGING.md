# The staff path on staging: what to record, and how to walk it

The owner walked staging and did not accept what staff meet there: they hunt for buttons, work out which section comes next, and guess how to get back. In his brief of 26 December 2026 he made guided progression a requirement of the launch and set its proof: one made-up toothbrush, walked by staff roles from the ordinary sign-in, through seven tests he lettered A to G. This page is for whoever does that on **staging** and can read only the public repositories.

**State of this page.** RECOMMENDED. Whether and when it was done is kept in the project's private notes, not on this page. The records it asks for exist on the practice system under made-up names ([the toothbrush of the staff path](../../sites/journeys/README.md#the-toothbrush-of-the-staff-path-records-not-a-journey)), and the baseline script was run there. The four steps and their names are the owner's. Where a screen says something else, write down what it says: that is a finding, not a fault of yours.

**Never on production.** Test records only, each with "Path test" in its name. No real customer, no real money, no real message to anybody.

**What stays private.** The site's address, host names, logins, pictures of screens, prices and counts go into the project's private files. Not into this repository, an issue, a pull request or a commit message.

The question every part of the walk answers is the owner's: can a first-time member of staff start from their normal sign-in, do the job correctly, recover from a mistake or an interruption, and pass the work to the next person without someone telling them where to click?

## 1. The baseline: before the deploy, and again after it

The owner's list is: the time, app versions, commits or tags, the image digest, the effective switches, the roles, the workers and the loaded browser assets. Record all eight before anything is changed and again after the deploy, and compare. A release note can describe something that staging does not have or has switched off; only the site says what it runs.

`sites/checks/read_baseline.py` prints most of it, one fact a line, and only reads. Copy it into the backend container of the application as `sites/upgrade_site.sh` does with its checks, run it from the bench's `sites` folder, and keep the two files privately:

```bash
../env/bin/python /tmp/read_baseline.py <site> > before.txt      # then the deploy and its migrate
../env/bin/python /tmp/read_baseline.py <site> > after.txt
diff before.txt after.txt
```

| What | On screen | By command | Compare with |
|---|---|---|---|
| **Time** | The clock, with its time zone | First lines of `read_baseline.py`; `date -u` | |
| **App versions** | The menu under your name, **About**: every app and its version. In the browser's console: `frappe.boot.versions` | Lines `app:` of `read_baseline.py`; `bench --site <site> list-apps` | `apps` in [the manifest that was deployed](../../release/manifests/candidate.json) |
| **Commits or tags** | | The suite image copies the apps in without their history, so the site cannot name a commit: the lines `app:` say so. The tags are in the manifest, and the image carries them as labels: `docker image inspect --format '{{json .Config.Labels}}' <image>` shows `cetech.pim.version` and `cetech.bridge.version` | The tag of each app, the head of each `main`, and the open pull requests of the three repositories: what is merged and not yet in the image is not on staging |
| **Image digest** | Dokploy, each service's Environment: the suite image is named there by its digest | `docker ps --format '{{.Names}}  {{.Image}}  {{.Status}}'` for every container of the project; `docker image inspect --format '{{json .RepoDigests}}' <image>` | `image` in the manifest. The application, both workers and the scheduler must all run the same one |
| **Effective switches** | PIM Settings, PIM AI Settings, the pricing settings, and in the store app each store connection with the lines in its tables, its alerts, dispatch, picture store and sign-in settings. [The reference](../reference/SWITCHES.md) lists every box and what it starts at | Lines `switch:` of `read_baseline.py`: every tick box as 0 or 1, and nothing else of those records | The reference, and what the tests below need. A box that the walk needs ticked is ticked by the person who may, as a step of the walk, and written down |
| **Roles** | For each login you will use: its User form, Roles. For a page: Role Permission for Page and Report | Lines `role:` and `people:` of `read_baseline.py`: how many people hold each role, each role's Home Page, how many have a Default Workspace or a Default App. No person is named | The roles the walk needs, section 2. [Where each role lands after signing in](../../erpnext/staff/README.md) |
| **Workers** | System Health Report: the workers, the queues, the timed jobs. Scheduled Job Log for the last runs | Lines `workers:` of `read_baseline.py`; `bench doctor`; `bench --site <site> show-pending-jobs` | At least one worker answers for each of the queues short, default and long, and the timed jobs run. Without them nothing leaves the send list and no order is read by itself |
| **Loaded browser assets** | In a private window, signed in as staff, the browser's developer tools. Network, filtered by `/assets/cetech`: the files the two apps put on every page. Console: `window._version_number`, `frappe.boot.metadata_version`, `frappe.boot.page_info["pim-home"].modified` and the same for `"store-home"`, and what this browser kept: `Object.keys(localStorage).filter(k => k.startsWith("_page:"))` | Lines `browser:` of `read_baseline.py` give the same three values as the server holds them | Each other, before and after. See below |

**What a browser does with My Work and with Orders and Shops.** Neither page's script is a file the browser loads. The server sends the whole script once, and the browser keeps it under the page's name. A browser that has opened the page before does not ask again, and signing out and in does not change that (seen on the practice system on 26 December 2026: second visit, no request, the kept copy ran). It throws its copies away when one of three values changed: the build number, which only a new base image changes (`image/Dockerfile` does not build the screen files again); the number that a migrate or a cleared cache changes; or the date of the page. It also does so after two days without opening the desk, and on a reload within five seconds of the last one. These rules are read in Frappe 16.60's code and were not each tried. So:

- After a deploy **with** its migrate, every browser asks again at its next full page load. A tab that was left open keeps the old page until somebody reloads it; the migrate sends such tabs a notice to refresh, which arrives where the site's live line does.
- After a deploy **without** a migrate, or a change of the page's files alone, a browser that was there before keeps the old page. If staging shows an older page than the release says, compare the three values first.
- To see what a new member of staff sees, use a private window. To see what yesterday's staff see, use a browser that was signed in yesterday.

**What the comparison should say afterwards.** The versions and the digest are the manifest's, on every container. The switches are as before, except those the release meant to change. The workers answer. The number that a migrate changes has changed. Then name the cause of each thing that was wrong before, because they are mended in different places:

| Seen | It is |
|---|---|
| The site runs an older version than the manifest, or two containers run different images | Deployment drift |
| The version is right and the page is the old one in a browser that was there before, and the new one in a private window | The browser's kept copy |
| The feature is there and its box is unticked | Configuration: the owner's switch |
| The page says the person may not, or a list is empty for one role and full for another | Permission |
| A step ends at a record of another app with no way on or back | Missing integration |
| All of it is there, and the person still cannot tell what to do next | The design of the page |

## 2. Before the walk: the records, made apart from it

The owner's words: fixtures are set up and the resulting records inspected separately, and no staff step of the walk is completed by a pasted address, a write to the database, an Administrator's shortcut or a direct call. An Administrator's session proves nothing about staff. So make these first, each by a login that may, and do not count their presses:

| Record | For |
|---|---|
| A kind of product with a colour choice of two colours, and a category for it | Every test |
| **Path test toothbrush Classic**, with nothing but its name and its kind. A stock item for each colour, kept in pieces, with a pack of 6 and a carton of 72, a barcode for the piece and for the pack | A, B, C, G |
| The same toothbrush four more times under other names, each stopped later: photos only, general details done, the words for Ghana in English done, sent for checking | C, D, E, G |
| Eight more products and drafts that look like it, by two different Editors, some sent for checking | So that the first row of a list is never the right one by luck |
| An empty warehouse of the shop's business for goods that arrive, and a submitted Purchase Order for one carton into it | A, B |
| A till of the shop's business that sells from its shelf, a price for the piece and the pack, and one colour left without a price | B |
| Two quantity steps for one colour, the last one from 21 to 30 pieces | F |
| A second business with its own price list for the same toothbrush | D |
| Ghana with English and Togo with French as places to write for; a delivery set-up for Ghana, checked, and none for Togo | D, E |
| A login for each role as the site really names them: warehouse receiver, PIM Editor (two), Reviewer, Manager, cashier, sales, buyer, head of buying, accounts, and whoever hands goods over | Every test |

[The practice system's table](../../sites/journeys/README.md#the-toothbrush-of-the-staff-path-records-not-a-journey) has each of these with exact values. Its script refuses any site that is not a test site, so on staging they are made by hand.

### The test records, by the name to give each

`sites/journeys/toothbrush.py` makes the records of the table above on the practice system. It cannot run on staging and must not be changed so that it can: it stops at a site that does not have `allow_tests` ("this site … may be somebody's"), and it takes its logins, its shop, its supplier and its warehouses from the practice system's own set-up, which staging does not have. So on staging each record is made by hand, through the pages a person sees, by the test login whose work it is.

**Every one is a test record and says so.** Its name begins with **Path test**, so that a list, a search and a later clean-up find it and nobody takes it for real goods, a real supplier or a real customer. Staging only. **Never on production**: no test product, supplier, customer, order, stock or payment is made there, by anybody, for any reason.

| Test record, with the name to give it | Who makes it | Where, by visible controls | Look at it afterwards, apart from the walk |
|---|---|---|---|
| **Path test toothbrush Classic**, a product with two colour versions | A PIM Editor's test login. If the site has no kind of product with a colour choice of two colours, a PIM Manager's test login makes that first (the PIM's menu: the kinds of product, Specifications, Choices for a Specification, Categories) | My Work, **Add a product**, **Only its name**, the name, the kind, **Save and continue**. Stop there. The two colours are chosen in the walk itself, at Step 2 | The product stands in the Editor's unfinished work with nothing done but its name. No company SKU yet |
| Stock items **PATH-TEST-TB-BLUE** and **PATH-TEST-TB-GREEN**, named "Path test toothbrush Classic, blue" and "…, green" | The login that may add stock items on the site | ERPNext's Item form: kept in pieces, with the units Pack (6 pieces) and Carton (72 pieces), bought by the carton, a barcode for the piece and one for the pack. No opening stock | Each item has no stock anywhere. The till's search finds the piece and the pack by their barcodes |
| **Path test supplier** | The login that may add suppliers | ERPNext's Supplier form. A name and the supplier group, nothing else: no real address, phone number or bank details | It appears in a Purchase Order's supplier box for the buyer's test login |
| **Path test customer** | The sales test login | ERPNext's Customer form, or the customer a request makes when sales take one down. A made-up name, and a phone number and e-mail that belong to nobody: no message may reach a real person | It appears where sales choose a customer |
| Warehouse **Path test arrivals**, of the shop's business | The login that may add warehouses | ERPNext's Warehouse form: empty, for goods that arrive. The shop's shelf holds none of the toothbrush either | Empty before the walk; after test B, 72 pieces came in and were moved on |
| **Path test order**: one order at the staging shop for the toothbrush, by the test customer | The shop team's test customer at the staging shop, or the cashier's test login at the till | The staging shop's own checkout, paid with the payment provider's practice card or practice number, never real money. At the till: a sale of one pack. Not a store order typed in, put in by a call, or made as Administrator | The order stands on Orders and Shops for the person whose turn it is, once, with the test customer's name |
| A customer's request, a Purchase Order and its receipt for the toothbrush | Nobody beforehand | These are the walk's own work (tests A and B): sales take the request down, the buyer orders one carton from **Path test supplier** into **Path test arrivals**, the storekeeper receives it | Each exists once after the walk |
| A selling price for the piece and the pack of the blue toothbrush on the shop's price list, none for the green one; two quantity steps for the blue one, the last from 21 to 30 pieces | The test login that may set selling prices | The page or form the site's prices are set on. Made-up prices | The till shows the blue one's prices and says the green one has none |

The four look-alike toothbrushes and the eight further products of the table above are named the same way (**Path test toothbrush Compact**, **Travel**, **Sensitive**, **Whitening**, and so on), each stopped where its row says, by walking that far as an Editor.

**How far this is proven.** NOT TRIED on staging: nobody who wrote this page can reach it. The names of the controls are those of the practice system on 26 December 2026; where staging's page says something else, write down what it says. If a record cannot be made through a page by a test login that should be able to, that is a finding of the walk. Do not make it another way and go on.

**Afterwards.** The test records stay on staging under their names. A second walk makes its own with a number at the end (**Path test toothbrush Classic 2**), since general details are finished once and a carton is received once.

### The first page each test login meets after signing in

Step 1 of every walk is the ordinary sign-in. On 26 December 2026 the launch thread saw at staging that the test logins holding only Stock User, Purchase User, Sales User or Accounts User do not land at their work: they land in the help desk, because another app has set the first page for the whole site and none of those roles has a page of its own. ERPNext asks a role before it asks the site ([the rule, and the script](../../erpnext/staff/README.md)). `erpnext/staff/first_pages.py` gives each of those roles **Orders and Shops** (`/desk/store-home`) as its Home Page. It writes that one field of the roles it names and nothing else, and it has a way back.

**When.** After the pair of apps that has the guided pages is deployed and migrated on staging (the PIM, and the store app's release after 0.32.0), and after the baseline of section 1 was taken a second time. Before that pair, Orders and Shops tells a buyer and a storekeeper that nothing waits for them and is closed to accounts, so sending them there helps nobody. Staging first. On production only on the owner's word, after a backup, once staging was looked at.

**The commands**, on the server that runs the application, from a checkout of this repository at the suite version that was deployed. The script reads a helper from the folder `companies` beside its own, so both files go in, in the same two folders:

```bash
B=<backend container>; SITE=<site>
docker exec $B mkdir -p /tmp/suite/staff /tmp/suite/companies
docker cp erpnext/staff/first_pages.py $B:/tmp/suite/staff/first_pages.py
docker cp erpnext/companies/business_companies.py $B:/tmp/suite/companies/business_companies.py
RUN="cd /home/frappe/frappe-bench/sites && ../env/bin/python /tmp/suite/staff/first_pages.py $SITE"

docker exec $B bash -c "$RUN"                       # 1. dry run: reads only. Keep what it prints, privately
docker exec $B bash -c "cd /home/frappe/frappe-bench && bench --site $SITE backup"    # 2. a backup
docker exec $B bash -c "$RUN --apply"               # 3. sets the Home Page of the roles the dry run named
docker exec $B bash -c "$RUN"                       # 4. once more: nothing is left to change

docker exec $B bash -c "$RUN --take-back --apply"   # the way back, at any time: empties what step 3 set
docker exec -u root $B rm -rf /tmp/suite            # when done
```

**Read the dry run before step 3.** It names each role and what would happen to it, then counts where the people of the site would land. It ends with 0 when all is plain, with 2 when something is listed for a person to settle, and with 1 when it refused or failed and wrote nothing.

- Sales User, Sales Manager, Purchase User, Purchase Manager, Stock User and Stock Manager: "Home Page /desk/store-home: would be made". A role is listed and left when a person gave it another Home Page (use `--replace` only if that page was a mistake), or when the site has no such page: then the store app is not installed or not migrated, and the deploy is not finished.
- Accounts User and Accounts Manager are set only where the page is open to them (the store app's release after 0.32.0) **and** a shop's connection has **Make Payment Entries** ticked. Otherwise the run lists them, says which of the two is missing, and leaves them: an accounts login sent to a page that tells it "Your login may not open the store app" would be worse off. That tick is the owner's decision, not this script's. Until it is ticked, an accounts login keeps landing where it does now, and the walk writes that down as open.
- **CETECH POS Cashier**, the role of till staff, gets the till itself: "Home Page /desk/point-of-sale: would be made". It is set only where the site has the role and the till's page is open to it. Nothing has to be typed for it; `--only "CETECH POS Cashier"` does this role alone.
- A person whose roles lead to two different pages is listed by login, with the page that person would meet as the site reads their roles today and the role that leads there. That part of the output is private. **On staging this is where to look first:** seven logins hold the cashier's role and some of them are not cashiers, so a manager who also holds it may be told "they meet /desk/point-of-sale". ERPNext takes the first of a person's roles that has a Home Page, in the order the database returns them; nobody chose that order. Before step 3, give each such person a Default Workspace of their own (User form: it comes before any role), or one of the roles only, and run the dry run again until nobody is listed who should not be. On production two logins hold the role, both cashiers (read by the launch thread on 26 December 2026): read the dry run there all the same.
- The PIM's people are not touched: a login whose Default App is the PIM goes to My Work before any role is asked.
- A sign-in with AccessLobby is not reached by this: the store app sends such a person to the Desktop whatever a role says. Check with a sign-in by name and password, and write down apart what a sign-in with AccessLobby does.

**How to check, with each test login.** In a private window, at the site's ordinary sign-in page, type the name and password of the test login that holds only that role. People who were signed in already are not moved: sign out first.

| Test login that holds only | The first page should be | And on it |
|---|---|---|
| Stock User | Orders and Shops | What waits for a storekeeper: goods to receive and orders to get ready, each a row that opens that task with one press. With nothing waiting it says so in words |
| Purchase User | Orders and Shops | What waits for a buyer: customers' requests to order for |
| Sales User | Orders and Shops | Requests and orders of the shops that wait for sales |
| Accounts User | Orders and Shops with the payments to book, **only** where the dry run said the role would be set. Otherwise the page it landed on before | Write down which of the two it was |
| CETECH POS Cashier | The till (Point Of Sale), with the till of that cashier's shop | Where the cashier has no open shift, ERPNext asks to open one first: that is the till's own first step. A login that also holds another role with a page was listed by the dry run: write down which page it met |
| A PIM Editor, Reviewer or Manager | My Work, as before | Nothing changed for them |

One row that is not as the table says is a finding: write down the role, the page the login landed on and what that page said, and take the change back with `--take-back --apply` if staff would be worse off than before. After the way back, sign in once more as one of the logins and see the page it had before.

**How far this is proven.** The decisions have 40 unit tests beside the script. The cashier's role was tried on the practice system under that system's own name for it (Journeys Cashier, with `--also`): the cashier, typing name and password, landed at the till. The role CETECH POS Cashier itself, and a person who holds it beside a manager's roles, were tried in the unit tests only. On the practice system (26 December 2026, the store app with the guided pages, a shop there with Make Payment Entries ticked), copied in exactly as above: the dry run named all eight roles, `--apply` made eight changes, a second dry run found nothing left to change, and the logins of the buyer, the head of buying, the storekeeper, sales and accounts, each typing name and password at the sign-in page, landed on Orders and Shops with their work on it. The cashier still landed on the Desktop and a PIM Editor on My Work. `--take-back --apply` emptied the eight and the buyer and accounts landed on the Desktop again. A site where accounts are left (no tick) was tried in the unit tests only. NOT RUN on staging or on production. A sign-in with AccessLobby was not tried.

### A storekeeper who makes the Delivery Note: reading an address

Found on the practice system on 26 December 2026: a login that holds Stock User and no selling, buying or accounts role is refused by ERPNext when it makes a Delivery Note for a customer who has an address ("Not permitted ... Address"), and so at **Make its Delivery Note** on an order's Sales Order. The staging test login for the storekeeper holds Stock User alone, so test F stops there for it. [`erpnext/staff/read_addresses.py`](../../erpnext/staff/README.md#stock-staff-and-an-address-read_addressespy) gives Stock User and Stock Manager a rule that reads an Address and nothing else.

**The dry run may be run at any time: it reads only.** It says which roles would get the rule and how many people at the desk are refused today. **`--apply` is the owner's decision** (an address is a customer's personal data). On 26 December 2026 the owner said yes, reading only: on staging now, on production as a step of its update. Run it after a backup, with the defaults only.

```bash
B=<backend container>; SITE=<site>
docker exec $B mkdir -p /tmp/suite/staff /tmp/suite/companies
docker cp erpnext/staff/read_addresses.py $B:/tmp/suite/staff/read_addresses.py
docker cp erpnext/companies/business_companies.py $B:/tmp/suite/companies/business_companies.py
RUN="cd /home/frappe/frappe-bench/sites && ../env/bin/python /tmp/suite/staff/read_addresses.py $SITE"

docker exec $B bash -c "$RUN"                       # 1. dry run: reads only
docker exec $B bash -c "$RUN --apply"               # 2. after a backup. The owner's yes of 26 Dec 2026 covers staging, and production with its update
docker exec $B bash -c "$RUN"                       # 3. once more: nothing is left to change
# 4. read the rule back: Role Permission Manager, Address, level 0, Stock User and Stock Manager: Read ticked and nothing else

docker exec $B bash -c "$RUN --take-back --apply"   # the way back: removes the rule where it gives reading only
docker exec -u root $B rm -rf /tmp/suite            # when done
```

**If the first version of the script was applied on the site** (26 December 2026, before its correction): the two roles hold Read and Export on Address, because Frappe ticks Export on a new rule by itself and the first version left it. Copy the script from `main` again and run the same three lines: the dry run names Export on each rule, `--apply` unticks it, and the second dry run finds nothing. Then read the rules back as in line 4.

**How to check.** As the test login that holds only Stock User: Orders and Shops, an order under Orders to pack, **Make its Delivery Note**. Before the rule: ERPNext's refusal, which names the Address. After it: a new Delivery Note with **Save the draft Delivery Note**, then **Send it out**, which asks "Send it out? After this, Delivery Note ... cannot be changed, only cancelled." and ends at "Nothing more needs doing". Write down which of the two the login met.

### The tills: change from the right cash

Needed before the early sale at the till (test B) is read in the books. [`erpnext/companies/till_change.py`](../../erpnext/companies/README.md) fills the empty **Account for Change Amount** of each till in use, and counts the till sales whose change was booked to another company's cash. It changes no sale.

```bash
B=<backend container>; SITE=<site>
docker exec $B mkdir -p /tmp/suite/companies
docker cp erpnext/companies/till_change.py $B:/tmp/suite/companies/till_change.py
RUN="cd /home/frappe/frappe-bench/sites && ../env/bin/python /tmp/suite/companies/till_change.py $SITE"

docker exec $B bash -c "$RUN"            # 1. dry run: reads only. How many tills, how many sales
docker exec $B bash -c "$RUN --apply"    # 2. after a backup: fills the empty field of each till
docker exec $B bash -c "$RUN"            # 3. once more: nothing is left to fill
docker exec -u root $B rm -rf /tmp/suite # when done
```

`--sales` names the sales for accounts: private, never in a repository. **The dry run may be run on production at any time; `--apply` there is the owner's decision.** The way back is to empty the field on the POS Profile again.

**A pack scanned at the till.** With a store app of 0.34.0 or older ERPNext's screen sells one piece at the price of one piece when a pack's barcode is scanned. To see whether that has happened, count the Items with a barcode whose unit is not the Item's stock unit (Item Barcode, UOM), and whether the till has sold any of them. Nothing has to be changed on the site.

**Goods brought back at the till.** With a store app older than the one that has "What does the customer bring back?" the second return of a Mobile Money sale goes out of the till's cash, and a sale paid two ways gives nothing back: until then a manager makes returns at the desk. With it, as a cashier with the real till role: sell 3 pieces by Mobile Money, open **Recent Orders**, the sale, **Return**, bring back 1, and then 1 more. Both have to stand on Mobile Money, and the next new sale has to carry the till's own company and its prices with the tax inside. If **Recent Orders** is refused, or the sale does not open, read which rights the till role has on Sales Invoice.

## 3. The first walk: the hand-off from Step 2 into Step 3, and back

The owner asked for this first. Give the person the goal and nothing else. At 1280 wide, then again on a phone.

| # | Goal | It passes when |
|---|---|---|
| 1 | Sign in as a PIM Editor at the site's ordinary sign-in page, by typing | The first page is the Editor's own work, with no app to choose and no menu to search |
| 2 | Find the Classic toothbrush that has only its name, and open it | One selection in the list opens that product. The screen says which product, for which business, where it stands and what remains |
| 3 | Check its photos and papers, as far as the page asks | The next action is one button, named for what it does |
| 4 | Finish the general details: both colours, the pack and the carton, the business | One deliberate press. The next view, with no further press, is **Step 3 of 4 · Prepare a shop and market**. A short receipt reads "General details saved. Company SKU assigned." The colour without a price says: "The till needs a selling price. Accounts can add it. You can keep preparing the online listing." The main task asks which shop to prepare |
| 5 | Look at the general details again | One visible action, **Back to general details**, shows them as they were left. Nothing is submitted, no code is made again |
| 6 | Go on to the shop and market again | The same shop, market and draft as before |
| 7 | Leave for the list | **Return to My Work** is another action than Back. The list has the search, the page and the place it had |
| 8 | Refresh the browser on Step 3. Press the browser's Back and Forward. Sign out and in again | The same product, step, shop and market each time. Nothing was sent, approved or made twice |
| 9 | Press the action of 4 twice quickly on the next toothbrush | One company SKU for each colour, one receipt |

## 4. Tests A to G, in short

Each is the owner's test, shortened. The roles change as the work moves: a warehouse receiver and a PIM Editor first, then separate sessions for the Reviewer, the Manager, the cashier, sales, buying, accounts and whoever hands goods over.

| Test | The goals to give | Evidence that it passed |
|---|---|---|
| **A · New and existing demand** | Two customers ask for the toothbrush, and its stock runs under its re-order level. Then the carton comes late, in part, or damaged. **And for goods we never sold** (from the PIM release that has its decision D81 point 17, with the store app that goes with it): two customers ask for a bamboo tongue scraper in the same words, and one in other words | The same shortage is bought once. The new demand hangs on one product, not two. Goods we already stock skip the product's set-up. The scraper's words stand on the PIM Editor's My Work once for the two and once for the third, the Editor adds one product and points the third request at it, all three requests take its stock item by themselves, and it opens at Step 1 once the goods are here. What is still owed, and by whom, is right |
| **B · Receipt and early sale** | Receive the one good carton of 12 packs of 6 into the empty warehouse, check the goods and put them on the shelf. Sell one pack by its own barcode at the till before any words or pictures for the web are done | 72 pieces came in and 66 remain; the sale holds 1 Pack at the pack's price, not one piece. Shown apart: a toothbrush without a price, one without stock, and a till check that failed |
| **C · Safe movement** | Save part of the evidence, leave, come back. Go from Step 2 to 3, to 2, to 3. Refresh. Submit twice. Two people change one field. A save is refused. An AI answer arrives after the market was changed | The same product, company SKU, receipt and market draft throughout. Nobody's work is overwritten or lost |
| **D · Two companies and markets** | Add the second business as a seller in the same shop. Copy the words for Ghana in English to Togo in French, with no location. Try 9 search phrases, then 10. Give the product its own delivery wish. Have one picture made again. Leave Togo without a delivery set-up | Each business has its own codes, prices, stock, language and rights. The page says truly whether the missing set-up holds the listing, with the switch as it really is |
| **E · Review and release** | The Reviewer sends one French description back with an exact reason. The Editor opens it from the list, corrects it and sends it again. Another person approves. A listing whose approval is out of date. A send that fails, tried again for that shop alone. A change after publishing | The Editor lands on that field with the reason in view. Ghana in English is untouched. Nobody approves their own work. Nothing is sent twice |
| **F · Buying and fulfilment** | With the last quantity step at 21 to 30: buy 30 and 31 as a guest and as a trade buyer. The till and the web take the last piece at once. The same payment message twice. Mobile Money refused, then confirmed. One order collected. One delivery that fails, then succeeds. One return or refund | The prices and the place where wholesale begins are right for each buyer. One order, one payment, no piece sold twice. The books add up |
| **G · Real navigation** | Start from My Work, from a filtered list, from a notice under the bell and from a direct link. Browser Back and Forward, signing in again, another role, a phone's keyboard, a page the person may not open, and the way back from the full form | Every main action is visible and says truly what it does. Nothing is changed by somebody who may not. Nobody loses their place |

**The owner's rules for moving about**, which every test must meet. From the list, one selection opens the task that was named. After a successful step by the same role, no further press is needed to reach the next task that can be done. From a later step, one visible Back action returns to the step before. Choices, approvals and safety confirmations that the work requires are counted apart. A detour through a dashboard, a stop without a reason, two forward actions that compete, or a lost product, shop or market fails the walk: it is corrected and walked again.

Direct links are tested apart from the walk, as the owner asks: a link is typed for G only.

### The orders of a WooCommerce shop

For a site whose store app has [Bridge 207](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/207), which is newer than 0.37.3. Every line was walked on the practice shop ([`sites/woo_journeys`](../../sites/woo_journeys/README.md)); on staging none has been. The orders are test orders on the staging shop, named as such; nothing here is done at a shop that sells.

Before the walk, `bench migrate`, and on the shop's Store Connection two boxes a System Manager fills in: **Item Codes Are This Shop's Product Numbers, up to**, and **Estimated Cost: Selling Price Divided By** with the number the owner decided. That number stays out of every repository.

Each goal is given to the person named, who begins on their own first page.

| Make this first | Who, and the goal | Evidence that it passed |
|---|---|---|
| A paid order of a product that is switched off in ERPNext, one of a product that ERPNext does not have, and one whose shop number and code lead to two products | A manager: get each order started | The order's page names the product and what is wrong. **Switch it on in ERPNext**, **Add it to ERPNext** and **It is ...** each end with the draft Sales Order. A second order of the last product needs nobody |
| The same as sales staff, without the rights | Sales staff: say who can go on | They read who decides, and no press ends in a refusal |
| A paid order for goods that stand on the shelf but not in the books | The storekeeper: send it out | **They are there: count them** books ERPNext's own Stock Reconciliation once, with the cost as an estimate where one was offered, and leads on to the Delivery Note |
| A paid order for goods that stand nowhere | The storekeeper, then a buyer, then the storekeeper: get it to the customer | **They are not there: ask for them** makes one Material Request that names the order. The order says how far its goods are at every step, and the receipt leads back to it. The goods are bought once |
| A paid order for more than the store has, of which another store of the company has all, and one of which it has a part | The storekeeper: get it to the customer | **Have them brought from ...** comes first and asks for no purchase of those pieces. What is missing after that is asked for on the same card. Both stores' stock is right afterwards |
| A paid order of two products, of which one is there and one is there in part ([Bridge 215](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/215)) | The storekeeper: the customer wants what is there now | **Send what is there** opens one Delivery Note with exactly that, and the draft names what follows. After it left, the order stays on the list for the rest, and the Sales Order counts only what went |
| A paid order whose goods are in the books of another of the companies, which is set up to trade with the shop's company (`erpnext/companies/README.md`) ([Bridge 216](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/216)) | Whoever buys, then accounts, then the storekeeper: get it to the customer | The page names the company that has them and says not to count them. **Have them passed on from ...** makes one Purchase Order and that company's Sales Order. Accounts find the rest under **Goods that pass between our companies**. Afterwards the pieces left one company's stock once and came into the other's once, at the price between the companies, and the order can be packed |
| A paid order with a fee that a plugin of the shop added, before **Account for Other Charges** is filled in ([Bridge 216](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/216)) | A manager: get it started | The page names the empty box and opens it in one press. Filled in, the order's page says so, and the draft Sales Order carries the fee under its own name and has the shop's total |
| Three paid orders for one product, of which the store has enough for the first and the second together, or for the third alone | The storekeeper: pack what can be packed | The two older ones say that they can be packed. The third says that other orders come first, names them, and **Ask for more** asks for exactly what it lacks. Packed all the same, it takes its pieces, and an older one that no longer gets enough reads the same |
| Cancel one of these orders at the shop while its goods are on their way | The storekeeper and the buyer: look at the first page | Both read that nobody waits for these goods any more, and neither is told to bring or buy them. The move or the request ends in one press |
| A paid order for a parcel on the bus, with the name of the station in the customer's note ([Bridge 217](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/217)) | The storekeeper: send it, and say to whom the driver's number goes | The row of the list names the delivery. The line over the Sales Order, the Delivery Note and the Shipment gives the place, the phone number and the customer's words, also after the goods left. Nobody opens the shop to find them |
| An order that somebody set to Completed at the shop before ERPNext read it ([Bridge 217](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/217)) | The storekeeper: is it still to be packed? | The card asks whether the goods left already. Where they did, its Delivery Note is made and nothing is packed a second time |
| Two orders of one customer in the same street, the second one for somebody else with another phone number ([Bridge 218](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/218)) | The storekeeper: whose parcel is this, and whom does the driver phone? | Each order has its own address with its own name and number. The line over the forms says "for" and the name when the parcel is not for the buyer, and whose number it is when the receiver gave none |
| The paper for such a parcel, once the print design "Parcel paper" is on the site (`erpnext/receipts/README.md`; [Bridge 218](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/218)) | The storekeeper: print what goes on the parcel | **Print the paper for the parcel** on the Delivery Note opens it in one press. It names the receiver, not whoever paid, and carries no prices |
| An order from another country | The storekeeper: pack it | The country is named on the list, on the order's page and over the forms, and the printed address has the country and the phone (run `erpnext/companies/addresses_abroad.py` first) |
| An order paid by Mobile Money that nobody has confirmed | A manager: start it | The page says that it waits for its money and opens the order in the shop. Nothing can be packed before. Confirmed there, it has one draft Sales Order and, once that is submitted, one draft payment |
| An order of which a part was refunded at the shop and taken off its Sales Order before the payment was booked | Accounts: book the money | **Fit the payment to the Sales Order**, then **Write down the money that went back**. What came in, what went back and what is still owed add up |
| Three paid orders, one after the other: one with two phone numbers in one box, one with a mistyped email address, and an ordinary one ([Bridge 220](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/220)) | A manager: get each order started | All three have a draft Sales Order. The first has both numbers on the customer's Contact, each to press on a phone. The second says how the address was typed, so that somebody asks the customer |
| A paid order of three pieces with a coupon that does not divide by three, such as 10.00 for all of them ([Bridge 220](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/220)) | A manager: get it started | The draft Sales Order has the shop's total to the last pesewa, and nobody is asked to look at it. The difference stands as a line of its own on the company's Round Off account |
| A paid order that the shop later calls Failed | Sales staff and the storekeeper: is it sent? | It has left the packing list, and its page asks a person to check the payment first |

## 5. What to write down

For every goal, at both widths, with the same task and role before and after the deploy:

| Write down | How |
|---|---|
| The role, the width of the screen, the versions from the baseline | Never the person's name |
| Presses to reach the next task | Count those that only move about. Count choices, approvals and safety confirmations apart |
| Anything typed a second time | Each field |
| Wrong turns | Where the person went, and what on the screen sent them there |
| Time to find the next action | In seconds, from the moment the screen was ready |
| Searches in a menu in the middle of a task, and stops with no way on | Each one. The owner's target for both is none |
| Anything the person had to be told | The exact words. One sentence of help means that screen has not passed |
| What the screen said after a success, after a failure and after a refresh | Word for word |
| What was kept | Read the record afterwards in another session: is it as the person left it, once and not twice? |
| Pictures of the screens | Private, with no customer or staff data in view |

The owner's targets: no search in a menu in the middle of a task, no stop without a reason, no effect repeated by accident, no lost work. The result goes into [the launch readiness](../status/LAUNCH_READINESS.md) without figures or names: which test, which role, which versions, passed or not, and what is left.

## 6. The unaided staff trial

**NOT RUN.** It stays so until a real member of staff has done it. A walk by a script, or by the people who built the pages, shows that the pages behave as tested. It does not show that staff accept them. The owner's words, in full:

> **Run a separate unaided staff trial when staff are available.** Give goals without instructions. For a new arrival, say “This carton just arrived. Get it ready to sell at the till and prepare the Ghana listing.” For an interruption, say “Continue yesterday’s French listing for Togo.” Give a reviewer a correction to request and ask a different staff member to resume the returned work. At a handoff, ask the person to identify the current scope, next action and expected consequence before clicking. Observe hesitation and wrong turns without coaching. If they cannot tell or need directions, revise that screen and repeat the task. Keep an unrun human trial pending. Scripted browser success demonstrates tested behaviour. Only an actual unaided staff run demonstrates staff acceptance.

When it has been run, write here the date, the roles that took part (no names), which goals were met without help, and which screens were changed and tried again.
