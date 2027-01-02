# Staff: the first page after signing in

26 Dec 2026. The owner asked that each member of staff be led to their own work without knowing where things are. For the people of the PIM that begins at My Work. This folder is about everybody else: the buyer, the head of buying, the storekeeper, accounts, sales and the cashier, and what ERPNext shows them when they have typed their name and password.

Nothing here has run on staging or on production. It runs there only on the owner's word, after a backup.

## What was seen

On the practice system ([sites/journeys](../../sites/journeys/README.md)), each of the six logins signing in through a browser by typing, 1280 wide. ERPNext 16 with Frappe 16.60, the PIM and the store app.

| Who (roles on the practice system) | Lands on | What that page offers | Where their work is, and how far |
|---|---|---|---|
| Buyer (Purchase User) | The Desktop | Two app tiles: "ERPNext" and one whose title is cut to "CETECH Co..." | Orders and Shops, behind the cut tile: "Nothing is waiting for you" and two tiles for what customers asked for. One press |
| Head of buying (Purchase User, Purchase Manager) | The Desktop | The same two tiles | The same |
| Storekeeper (Stock User, Quality Manager) | The Desktop | The same two tiles | The same. A carton on a submitted Purchase Order waited to be received; neither page mentioned it |
| Accounts (Accounts User, Stock Manager) | The Desktop | The same two tiles | Orders and Shops, which lets this login in through Stock Manager only: it is not open to Accounts User |
| Sales (Sales User and Manager, Accounts User, Stock User and Manager) | The Desktop | The same two tiles | Orders and Shops, with a real list: payments to check, orders to look at. One press |
| Cashier (a till role of the practice system) | The Desktop | One tile, "ERPNext" | The till. The tile leads to ERPNext's "Home", which offers a new Sales Invoice, Customer and Item, and no till |

For all six, the tile "ERPNext" leads to a page called Home under the menu Setup: shortcuts and counters, not a list of work. For accounts and for sales, the two logins that hold Accounts User, it opens with an error over it ("Insufficient Permission for Accounting Dimension").

So nobody is told at sign-in what waits for them, and the one page that does tell some of them is a press away behind a title nobody can read.

## Why: the rule ERPNext follows

Read in Frappe 16.60 (`frappe/auth.py`, `frappe/website/utils.py`, the sign-in page's script). After a sign-in with name and password, a person who works at the desk is sent to the first of these that says something:

1. the address named in the sign-in link;
2. what an app says at that moment for this one person. The PIM does: a login whose Default App is the PIM goes to My Work;
3. the person's own Default Workspace (User form);
4. the Home Page of a role the person holds (Role form);
5. Portal Settings' Default Portal Home, which another app may have set for the whole site (Helpdesk does);
6. an app's hook for the site's home page, then Website Settings' Home Page;
7. the Desktop.

A desk user's Default App is not looked at by this kind of sign-in. A new site sets none of 3 to 6, so everybody but the PIM's own people lands on 7. Where Helpdesk is installed and has set 5, they land on its ticket page instead (read in the code; the PIM's notes record it as seen on production in November).

## What `first_pages.py` sets

Point 4, and nothing else: the Home Page `/desk/store-home` (Orders and Shops) on Sales User, Sales Manager, Purchase User, Purchase Manager, Stock User and Stock Manager, the roles of ERPNext that the page is open to, and the Home Page `/desk/point-of-sale` (the till) on CETECH POS Cashier, where the site has that role (see The cashier, below). Dry run unless `--apply`. A second run changes nothing. It makes no record and removes none.

From the store app's release after 0.32.0 the page is also open to Accounts User and Accounts Manager, and shows them the payments to book, but only where a shop's connection has **Make Payment Entries** ticked. Without that tick the page tells an accounts login that it may not open the store app. So the script sets the two accounts roles only on a site whose page is open to them and where such a tick exists. Anywhere else it lists them and leaves them, and says which of the two is missing. An accounts login on such a site still has no first page of its own: that is a decision about the tick, which is the owner's, not about this script.

| Option | What it does |
|---|---|
| `--also "Role=/desk/page,Role=/desk/page"` | More roles, or another page for one of the defaults. A till role under another name than the default: that role and `/desk/point-of-sale` |
| `--only "Role A,Role B"` | These roles only |
| `--replace` | A Home Page that a person set differently is replaced. Without it, such a role is listed and left |
| `--take-back` | The way back: empties the Home Page of each role where it is the page this script sets |

A role is listed and left when the site has no such role or page, when the role is switched off, when a person gave it another Home Page, when the page is not open to the role (its holders would land on a page that refuses them: Accounts User and Accounts Manager up to store app 0.32.0), and when the page has nothing for the role on this site (the two accounts roles where no shop's connection has Make Payment Entries ticked).

After the roles, the run counts where the people of the site would land: how many on each page, how many are sent by the PIM or by their own Default Workspace, and which sets of roles still lead to the Desktop. It names no one, with one exception: a person whose roles lead to two different pages is listed by login, with the page they would meet as the site reads their roles today and the role that leads there. ERPNext takes the first of a person's roles that has a Home Page, in the order the database returns the roles: nobody chose that order and it may change. Give such a person a Default Workspace or one of the roles only.

People who are signed in are not moved. The page is where they arrive the next time they sign in. Whoever would rather start elsewhere chooses a Default Workspace on their own User form, which comes first.

## The cashier

ERPNext's till page is open to Sales User, Sales Manager, Accounts User and Accounts Manager. A cashier who holds Sales User and nothing more would be sent to Orders and Shops by the defaults, not to the till. To be sent to the till, cashiers need a role of their own, which the till page is open to (Role Permission for Page and Report).

The CETECH sites have that role: **CETECH POS Cashier** (the store app's `tills.py` names it, and the launch work read on 26 Dec 2026 that staging and production both have it, with no Home Page, and that it may open the till's page). So it is a default of the script: Home Page `/desk/point-of-sale`. It is set only where the site has the role and the till's page is open to it. A site without the role is told so in one plain line, which is not counted as a difference. The script makes no role and gives nobody one.

**Read the dry run for the people who hold the cashier's role and are not cashiers.** On staging seven logins hold it, and some of them are managers with nearly every role. Such a person holds roles that lead to the till and to Orders and Shops; the dry run lists each by login and says which page they would meet as the site reads their roles today. If a manager would land at the till, give that person a Default Workspace of their own (User form), which comes before any role, or take the cashier's role from them. A cashier who holds only the cashier's role lands at the till.

A site whose till role has another name: `--also "<that role>=/desk/point-of-sale"`. The practice system is such a site (its role is Journeys Cashier).

## Order on a site

After a backup, from the bench's `sites` folder, as plain Python:

1. `first_pages.py <site>` (dry run). Read the count of people: is anybody listed with two pages, and who still lands on the Desktop?
2. `first_pages.py <site> --apply`.
3. Sign in as one person of each role in a private window and see the page.
4. The way back, at any time: `first_pages.py <site> --take-back --apply`.

## Stock staff and an address: `read_addresses.py`

Found by walking an order as the storekeeper on the practice system (26 Dec 2026, in the evening). Orders and Shops listed "Order 1: pack it", the Sales Order offered **Make its Delivery Note**, and the press ended in ERPNext's "Not permitted: ... does not have access to this document: Address". The storekeeper could pack the goods and not book them out.

Why, read in ERPNext 16.60 and Frappe 16.60: ERPNext lets Stock User and Stock Manager make and submit a Delivery Note and a Purchase Receipt. Making either, and every later save of it, fills in the customer's or the supplier's address (`erpnext/accounts/party.py`), and that asks whether the person may read the Address. Frappe lets Sales User, Purchase User, Maintenance User, Accounts User and System Manager read an Address, and anybody the Address they made themselves. So a person who holds a stock role and none of those can make a Delivery Note only for a customer without an address, and receive goods only from a supplier without one. A shop's order always carries the customer's address.

What the script sets: for Stock User and Stock Manager, one rule on Address that gives **reading and nothing else**. `--also "Delivery User,Delivery Manager"` adds roles (those two may make Delivery Notes in ERPNext and meet the same refusal), `--only` narrows, `--take-back` removes the rule from each role where it gives reading only. A role that reads an Address already is right as it is.

**Export, and the first version of this script.** Frappe ticks Export on every new rule by itself, in the Role Permission Manager too, and Export lets its holder download the whole list as a file. The first version of this script (on `main` from 20:39 to its correction on 26 Dec 2026, up to commit 32252a1) made the rule as Frappe does and left Export ticked, though this page said "reading and nothing else"; its `--take-back` then refused to remove its own rule. It was found the same evening by reading the rule back box by box on the practice system, which nobody had done before the first version was merged. The script now unticks what Frappe ticks by itself on the rule it makes. On a site where the first version was applied, the dry run names each such rule ("its rule also gives export, which Frappe ticked by itself"), and `--apply` unticks it. **After every `--apply`, read the two rules back** in Role Permission Manager (Address, level 0): Read ticked, nothing else. The run then counts, without a login, the people at the desk who hold a role that makes a Delivery Note or a Purchase Receipt: how many could read an address before, and how many can after.

**This is the owner's decision for each site, not a default of an update.** The owner decided on 26 Dec 2026: yes, reading only, on staging now and on production with its update. An address is personal data of a customer. With the rule a storekeeper can open any address of the site, as sales staff can today; they cannot change, make, delete or export one by it. Without the rule, sales staff make every Delivery Note, or each storekeeper is given the Sales User role, which gives far more. To know before applying: the first rule a site makes for a kind of record copies ERPNext's own rules for it into the site's own, and the site's own count from then on (how the Role Permission Manager works); the run says when that is the case.

How far it is proven: 25 unit tests of the decisions (`python -m unittest erpnext/staff/test_read_addresses.py`). On the practice system, with the first version: the dry run named both roles and "7 people, 6 could read an address, 1 refused"; `--apply` made two changes; a second dry run found nothing to change; a role everybody holds was refused. After it the same storekeeper, through the buttons a person sees, made the Delivery Note of order 1, saved it and sent it out, and accounts booked its payment. With the corrected version, each run followed by reading the two rules back from the database: the dry run named Export on both rules; `--apply` left Read alone ticked; a second dry run found nothing; `--take-back --apply` removed both rules; `--apply` on the site without them made two rules with Read alone. With Read alone the storekeeper's login still gets a Delivery Note filled in from the order, and may not export addresses. Not run on production; on staging by the launch thread, whose result is in its own report. The practice system holds the rule since that trial, and `sites/journeys/prepare.py` applies it when one is built anew, since the owner's yes.

## Who works here and what each login may do: `staff_audit.py`

A list to read, and nothing else: employees by company, department and status with the boxes that are empty; desk logins with the employee behind them, their roles and Role Profiles; User Permissions; what each login really made in the last 120 days; and the site's own permission rules, one line for each kind of record. It is the first step of the owner's request of 28 Dec 2026 to give staff ready-made Role Profiles.

It cannot change anything: the database session is read only from its first question, and MariaDB refuses a write (tried on a practice site). It leaves out pay, bank accounts, birthdays, telephone numbers and addresses.

**Its output names people and is private.** It goes into the project files, never into a repository, an issue, a pull request or a log.

```
../env/bin/python /path/to/staff_audit.py <site> --part people
../env/bin/python /path/to/staff_audit.py <site> --part rules
```

## Ready-made Role Profiles and who holds them: `role_profiles.py`, `staff_access.py`

The owner's model of 28 Dec 2026: **employee, companies, one or more Role Profiles, and what follows from them.** Nobody picks roles for one person any more. **Not run on staging or production; which profile goes to whom is the owner's decision, person by person.**

`role_profiles.py` holds the library (21 profiles) and the list of things that two people should do (13 clashes, for example: change suppliers and pay them). Dry run, `--apply`, `--matrix FILE` (what each profile may do with each kind of record, by the rules of that very site), `--conflicts`. `staff_access.py` takes a list of login, profiles and companies, says for each person which roles they would lose and gain, keeps how everybody stood, applies all or nothing, and puts it back with `--undo`.

What was found on a practice site (Frappe 16.60.2, ERPNext and Frappe HR 16.60.0, 28 Dec 2026), and why the scripts are as they are:

1. **Several Role Profiles on one login work**: the login has the roles of all of them. The old single box is only kept for the list.
2. **The first profile takes away every role given by hand.** Whoever has 60 roles and is given "Buyer" is left with one. So the dry run names the roles lost.
3. **Taking the last profile away takes no role away.** To end somebody's access, switch the login off.
4. **ERPNext's own role Employee does not survive a login with profiles** unless a profile holds it. Hence "Employee Self-Service" for everybody with an employee record.
5. **A profile does not limit a company.** A User Permission on Company does: lists, single documents, new documents and the books' reports of the other company were refused or empty for a login with one company, in every profile tried. Customers, suppliers and items are seen by all. An item may name its owner (**Owning business**), and until 2 Jan 2027 that field hid the item from a login kept to another company, although that company sells it too: the till showed the goods and refused them at the press. `receipts/receipt_templates.py --apply` puts the field right; run it before the first login is kept to a company (`staff_access.py` refuses a list with such a limit until then). In the PIM a product with an owner is still shown only to logins that cover that company.
6. **The role Employee without a User Permission for the person's own record reads every colleague of the company, pay box included.** ERPNext sets that limit only where Create User Permission is ticked on the employee.
7. That same limit stops HR from working: they see only themselves. HR gets the company and not the limit.
8. **An employee set to Left has their login switched off by ERPNext**, by itself. Roles and records stay.
9. A leave approver approves without seeing the colleague's employee record, and by default **may approve their own leave** (HR Settings, Prevent Self Leave Approval and Prevent Self Expense Approval are off).
10. **ERPNext lets a buyer approve their own Purchase Order**, and an HR officer change their own employee record. No Role Profile can stop either: the first needs an approval step (Workflow), the second a rule of its own.
11. A change to a profile saves everybody who holds it in the background: without a running worker the profile stays locked.
12. Frappe keeps every change of roles, profiles and User Permissions in its Permission Log.
13. **A branch is kept by a User Permission on its Warehouse** (tried 30 Dec 2026): a storekeeper saw only that warehouse's stock and could not open or make another branch's Stock Entry, though its line still stood in the list. **Leave Apply Strict User Permissions off**: with it on the storekeeper could not receive goods into their own branch either.
14. A User Permission on a Department also shows every employee whose department is empty. Fill the departments first.
15. **On a site with permission rules of its own a profile can be empty.** Once a site has one rule of its own for a kind of record, ERPNext's standard rules for it count no more. Where the site's rules name only a role of its own, a standard role gives nothing, and whoever is given a profile made of standard roles cannot do their job (met on a trial site, 31 Dec 2026). So before anybody gets a profile: `role_profiles.py <site> --gaps FILE`, a table (it reads only) with a line for each record and role: what ERPNext's standard gives, what this site gives, what is missing, and which profiles need it. A person reads it, because a right may have been taken away on purpose; only then are the missing rows added, with `missing_rules.py`.

## Adding the rules that a site leaves out: `missing_rules.py`

For finding 15. It gives a standard role the rule that ERPNext delivers, without Export and Import, where the site's own rules do not name that role at all; what a person narrowed is listed and left. The dry run says for each rule how many logins hold the role today and how many of them could not do this before, because a rule reaches every holder at once. The way back is a file.

- `--part bills`: only what whoever books suppliers' bills needs (Accounts User, Accounts Manager).
- `--part profiles`: every role of the library, before the first person is given a profile. A rule that would let somebody who holds the role today change, book or delete more than before is listed and waits: `--agreed "Record:Role"` names the ones a person wants.

Tried on a practice site whose own rules left the accounts roles out: a login with only Accounts User was refused, then booked and cancelled a bill, and was refused again after `--undo`. Undo the last run first; the other order is refused.

## Two things that no Role Profile can stop: `safeguards.py`

Findings 6, 7 and 9 above stay open whatever profile a person holds. This script closes them with settings of ERPNext's own, each part by itself, with a file that is the way back. No update applies it: each part on each site needs the owner's yes.

- `leave`: HR Settings, nobody approves their own leave or expenses. Give everybody at the top another approver first.
- `pay`: the boxes about pay and the bank on the employee's record belong to HR Manager alone, and HR User loses the records of the module Payroll.

The third, a buyer who approves their own order (finding 10), has its answer already: step E4 of `../pim/setup_settings.py`, an approval rule above an amount that the owner decided. The store app's pages follow it.

Tried on the practice site (30 Dec 2026), the same steps with and without the part `pay`. Without it an HR officer opened a colleague's pay and bank account, read pay in a list, and changed a colleague's pay and their own; a login with the role Employee and no limit of its own read a colleague's pay. With it the boxes were not even sent to either, the officer's change of pay was dropped while the rest of the same save was kept, the Salary Register was refused, and leave, attendance and employee records still worked; an HR Manager still read and changed pay. With `leave`, approving one's own leave was refused. `--undo` read back exactly as before.

What stays open: an HR Manager can change their own pay, and a head of buying can approve an order they wrote. ERPNext has no setting for either. Frappe keeps who changed what on the record, so a second person can look.

## How far this is proven

- The decisions: 40 unit tests (`python -m unittest erpnext/staff/test_first_pages.py`), five of them for the two accounts roles and seven for the cashier's role and for a person whose roles lead to two pages.
- On the practice system, with a role and a login made for the trial and removed after it: before, the login landed on the Desktop; after `--apply` it landed on the page named; a second run changed nothing; a page not open to the role was refused; `--take-back --apply` emptied it and the login landed on the Desktop again.
- `/desk/store-home`, loaded as a whole page by a person the page is open to, draws Orders and Shops.
- On the practice system with the store app that has the guided pages (26 Dec 2026, later the same day), the real roles: the dry run named all eight, `--apply` made eight changes, a second dry run found nothing to change, and the buyer, the head of buying, the storekeeper, sales and accounts, typing name and password, each landed on Orders and Shops with their work on it. The cashier still landed on the Desktop, a PIM Editor on My Work. `--take-back --apply` emptied the eight and the buyer and accounts landed on the Desktop again. It was then applied once more and left so.
- The cashier, on the practice system (26 Dec 2026, in the evening), whose till role is named Journeys Cashier: `--only "Journeys Cashier" --also "Journeys Cashier=/desk/point-of-sale" --apply` made one change, and the cashier, typing name and password at the ordinary sign-in page, landed at the till with the shop's till open, where the same login had landed on the Desktop before. The dry run with the defaults said of CETECH POS Cashier that the site has no such role, and ended with 0. The till showed a red line of ERPNext's own while it opened ("Account for Change Amount: Cash - CETECH did not match any results"): the practice till's set-up, not looked into here.
- **Not done:** the default role itself, CETECH POS Cashier, was tried in the unit tests only, because the practice system does not have a role of that name. A person who holds the cashier's role beside a manager's was tried in the unit tests only: nobody on the practice system holds two roles with different pages. A site where the two accounts roles are left (no shop with Make Payment Entries ticked) was tried in the unit tests only. Nothing was tried on staging. A sign-in with AccessLobby was not tried.

## What is not the suite's to mend

For the store app (`cetech_commerce_bridge`), each seen on the practice system unless it says read:

1. **A sign-in with AccessLobby ends on the Desktop** whatever a role or the PIM says: `signin/pages.py` sends the person to the address in the link or to `/desk`. Read in the code, not tried. Until it asks ERPNext for the person's first page, this script helps only those who type a password.
2. **Orders and Shops was not open to Accounts User or Accounts Manager**, though checking payments is on it. The store app's release after 0.32.0 opens it to them where a shop's connection has Make Payment Entries ticked, with the payments to book on it (seen on the practice system). On a site without that tick an accounts login is still told that it may not open the store app.
3. **The tile's title is cut** on the Desktop: "CETECH Commerce Bridge" shows as "CETECH Co...". Staff know the page as Orders and Shops.
4. **The page said "Nothing is waiting for you" to the buyer and the storekeeper** while one submitted Purchase Order waited to be received and one Material Request waited to be ordered. With the store app's release after 0.32.0 the buyer's first page lists the customers' requests that wait for buying and the storekeeper's the orders to pack, each one press from its task (seen on the practice system). Still open: that Purchase Order and that Material Request are on nobody's first page, because no customer's request stands behind them. Goods bought for the shelf, or asked for by a re-order level, are still found only in ERPNext's own lists (Purchase Order, To Receive and Bill; Material Request, Pending).

For ERPNext itself: its Home page opens with a permission error about Accounting Dimension for the two practice logins that hold Accounts User. Not looked into further.
