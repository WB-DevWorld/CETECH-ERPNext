# The staff path on staging: what to record, and how to walk it

The owner walked staging and did not accept what staff meet there: they hunt for buttons, work out which section comes next, and guess how to get back. In his brief of 26 December 2026 he made guided progression a requirement of the launch and set its proof: one made-up toothbrush, walked by staff roles from the ordinary sign-in, through seven tests he lettered A to G. This page is for whoever does that on **staging** and can read only the public repositories.

**State of this page.** RECOMMENDED. Nothing on it has been walked on staging. The records it asks for exist on the practice system under made-up names ([the toothbrush of the staff path](../../sites/journeys/README.md#the-toothbrush-of-the-staff-path-records-not-a-journey)), and the baseline script was run there. The four steps and their names are the owner's. Where a screen says something else, write down what it says: that is a finding, not a fault of yours.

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
| **A · New and existing demand** | Two customers ask for the toothbrush, and its stock runs under its re-order level. Then the carton comes late, in part, or damaged | The same shortage is bought once. The new demand hangs on one product, not two. Goods we already stock skip the product's set-up. What is still owed, and by whom, is right |
| **B · Receipt and early sale** | Receive the one good carton of 12 packs of 6 into the empty warehouse. Sell one pack at the till before any words or pictures for the web are done | 72 pieces came in and 66 remain. Shown apart: a toothbrush without a price, one without stock, and a till check that failed |
| **C · Safe movement** | Save part of the evidence, leave, come back. Go from Step 2 to 3, to 2, to 3. Refresh. Submit twice. Two people change one field. A save is refused. An AI answer arrives after the market was changed | The same product, company SKU, receipt and market draft throughout. Nobody's work is overwritten or lost |
| **D · Two companies and markets** | Add the second business as a seller in the same shop. Copy the words for Ghana in English to Togo in French, with no location. Try 9 search phrases, then 10. Give the product its own delivery wish. Have one picture made again. Leave Togo without a delivery set-up | Each business has its own codes, prices, stock, language and rights. The page says truly whether the missing set-up holds the listing, with the switch as it really is |
| **E · Review and release** | The Reviewer sends one French description back with an exact reason. The Editor opens it from the list, corrects it and sends it again. Another person approves. A listing whose approval is out of date. A send that fails, tried again for that shop alone. A change after publishing | The Editor lands on that field with the reason in view. Ghana in English is untouched. Nobody approves their own work. Nothing is sent twice |
| **F · Buying and fulfilment** | With the last quantity step at 21 to 30: buy 30 and 31 as a guest and as a trade buyer. The till and the web take the last piece at once. The same payment message twice. Mobile Money refused, then confirmed. One order collected. One delivery that fails, then succeeds. One return or refund | The prices and the place where wholesale begins are right for each buyer. One order, one payment, no piece sold twice. The books add up |
| **G · Real navigation** | Start from My Work, from a filtered list, from a notice under the bell and from a direct link. Browser Back and Forward, signing in again, another role, a phone's keyboard, a page the person may not open, and the way back from the full form | Every main action is visible and says truly what it does. Nothing is changed by somebody who may not. Nobody loses their place |

**The owner's rules for moving about**, which every test must meet. From the list, one selection opens the task that was named. After a successful step by the same role, no further press is needed to reach the next task that can be done. From a later step, one visible Back action returns to the step before. Choices, approvals and safety confirmations that the work requires are counted apart. A detour through a dashboard, a stop without a reason, two forward actions that compete, or a lost product, shop or market fails the walk: it is corrected and walked again.

Direct links are tested apart from the walk, as the owner asks: a link is typed for G only.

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
