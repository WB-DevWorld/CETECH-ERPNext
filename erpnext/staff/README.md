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

Point 4, and nothing else: the Home Page `/desk/store-home` (Orders and Shops) on Sales User, Sales Manager, Purchase User, Purchase Manager, Stock User and Stock Manager, the roles of ERPNext that the page is open to. Dry run unless `--apply`. A second run changes nothing. It makes no record and removes none.

| Option | What it does |
|---|---|
| `--also "Role=/desk/page,Role=/desk/page"` | More roles, or another page for one of the six. For the cashier: a till role of the site's own and `/desk/point-of-sale` |
| `--only "Role A,Role B"` | These roles only |
| `--replace` | A Home Page that a person set differently is replaced. Without it, such a role is listed and left |
| `--take-back` | The way back: empties the Home Page of each role where it is the page this script sets |

A role is listed and left when the site has no such role or page, when the role is switched off, when a person gave it another Home Page, and when the page is not open to the role: its holders would land on a page that refuses them. That is why Accounts User is not among the six.

After the roles, the run counts where the people of the site would land: how many on each page, how many are sent by the PIM or by their own Default Workspace, and which sets of roles still lead to the Desktop. It names no one, with one exception: a person whose roles lead to two different pages is listed by login, because which of the two ERPNext takes is not settled. Give such a person a Default Workspace or one of the roles only.

People who are signed in are not moved. The page is where they arrive the next time they sign in. Whoever would rather start elsewhere chooses a Default Workspace on their own User form, which comes first.

## The cashier

ERPNext's till page is open to Sales User, Sales Manager, Accounts User and Accounts Manager. A cashier who holds Sales User and nothing more would be sent to Orders and Shops by the six defaults, not to the till. To send cashiers to the till they need a role of their own that only they hold, which the till page is open to (Role Permission for Page and Report), and `--also "<that role>=/desk/point-of-sale"`. Whether there is such a role on production is the owner's decision; this script makes none.

## Order on a site

After a backup, from the bench's `sites` folder, as plain Python:

1. `first_pages.py <site>` (dry run). Read the count of people: is anybody listed with two pages, and who still lands on the Desktop?
2. `first_pages.py <site> --apply`.
3. Sign in as one person of each role in a private window and see the page.
4. The way back, at any time: `first_pages.py <site> --take-back --apply`.

## How far this is proven

- The decisions: 29 unit tests (`python -m unittest erpnext/staff/test_first_pages.py`).
- On the practice system, with a role and a login made for the trial and removed after it: before, the login landed on the Desktop; after `--apply` it landed on the page named; a second run changed nothing; a page not open to the role was refused; `--take-back --apply` emptied it and the login landed on the Desktop again.
- `/desk/store-home`, loaded as a whole page by a person the page is open to, draws Orders and Shops.
- **Not done:** the six real roles were not changed on the practice system, which other people were using. For them only the dry run was read there. Nothing was tried on staging. A sign-in with AccessLobby was not tried.

## What is not the suite's to mend

For the store app (`cetech_commerce_bridge`), each seen on the practice system unless it says read:

1. **A sign-in with AccessLobby ends on the Desktop** whatever a role or the PIM says: `signin/pages.py` sends the person to the address in the link or to `/desk`. Read in the code, not tried. Until it asks ERPNext for the person's first page, this script helps only those who type a password.
2. **Orders and Shops is not open to Accounts User or Accounts Manager**, though checking payments is on it.
3. **The tile's title is cut** on the Desktop: "CETECH Commerce Bridge" shows as "CETECH Co...". Staff know the page as Orders and Shops.
4. **The page says "Nothing is waiting for you" to the buyer and the storekeeper** while one submitted Purchase Order waited to be received and one Material Request waited to be ordered. Their lists are ERPNext's own (Purchase Order, To Receive and Bill; Material Request, Pending), and nothing leads there.

For ERPNext itself: its Home page opens with a permission error about Accounting Dimension for the two practice logins that hold Accounts User. Not looked into further.
