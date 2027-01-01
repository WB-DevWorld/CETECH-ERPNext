# Project history

What was done, why, and what came of it. Times are UTC. States are as of the date in each entry; the newest are of 28 December 2026.

## In short

| Period | What happened |
|---|---|
| September to 16 Oct | Looking for the right shape: ERPNext with a web shop and other tools, ready-made product systems, then the choice to build our own app inside ERPNext (H-25) |
| 16 Oct to 3 Nov | The PIM's foundation: products, offers, listings, review, sealed copies, a WooCommerce plan that sends nothing. First practice site and images in `cetech-platform` |
| 1 to 2 Nov | This repository begins, as `Frappie-prod`: suite images and Compose files for a system on several servers |
| 11 to 14 Nov | First walk of the PIM as real staff roles. 0.9.0 to 0.14.0. The store part is split into its own app, the Commerce Bridge |
| 17 Nov to 6 Dec | The Bridge learns to send products, stock and prices and to read orders. Staff pilots. PIM 0.20.4, Bridge 0.14.0 |
| 15 to 17 Dec | Architecture audit. Three repositories with clear owners, one image build, automatic merging, a new staging, the overselling fix |
| 18 to 21 Dec | Medusa support, first production installation, one shop company with supplying businesses, sales rules, the pricing engine, automatic releases |
| 22 to 23 Dec | Simple staff pages, products from photos, words for each place, the website's catalogue loaded, one picture store, preparation for the 26 December launch |
| 24 Dec | Late work merged switched off, launch versions rehearsed, this knowledge base completed |
| 25 to 26 Dec | A staff trial and a full audit, their repairs, and whole journeys with real shops on a practice system. The owner walks staging and asks for one guided path for staff (H-30 to H-41) |
| 27 to 28 Dec | Versions for the launch, the road through WooCommerce, the launch day and a standstill of two days (H-42 to H-46) |

By 23 December: 132 commits here, 465 in the PIM, 415 in the Bridge, 20 in `cetech-platform`; 35 PIM releases (from 0.9.0) and 38 Bridge releases.

## Tasks

Each entry says what it was for, how it was done, what got in the way, how it ended, what is left and what would have made it better.

### H-01. PIM foundation (16 Oct to 3 Nov)

- **Why:** product text, pictures and approval had no home outside the shop itself.
- **How:** a Frappe app beside ERPNext. Products, sellable offers, listings for each place of sale, a review with a second person, and a sealed copy (snapshot) of what was approved. A plan for WooCommerce was built that could not send, so it could be checked safely.
- **Changed:** `cetech_pim` from nothing to 0.8.2.
- **Got in the way:** nothing recorded at the time. The next task showed what had been missed.
- **Outcome:** the data model held: the sealed copy and the versioned publication contract are still the base of everything sent today.
- **Better:** walk it as a real user in the first week (L-30).

### H-02. Pilot readiness (11 to 14 Nov)

- **Why:** staff had to take 10 to 20 real products to approval without a developer beside them.
- **How:** a walk through the screens as Editor, Reviewer and Manager, then fixes in the order the walk gave, each released separately.
- **Got in the way:** the walk found 19 places where a role was stuck or slowed. The worst: the form that adds a picture had no way to upload one. Four versions of one paint took twelve forms.
- **Outcome:** 0.9.0 to 0.14.0 in four days. Codes were made plain: they identify and say nothing else (D21).
- **Left:** the deeper problem, one product spread over six record types, waited until 22 December (H-19).

### H-03. Two apps instead of one (13 Nov)

- **Why:** the PIM should name no store.
- **How:** the WooCommerce parts moved to `cetech_commerce_bridge`. Record types kept their names so that their rows stayed. Tried on two sites with data, comparing counts and fingerprints before and after.
- **Outcome:** worked without data loss. But the Bridge still used the PIM's internals and its exact image, so every PIM release needed a Bridge release too. Solved in H-07.

### H-04. The Bridge's engine and WooCommerce (14 Nov to 6 Dec)

- **Why:** approved products, stock and prices had to reach the shop, and orders had to come back.
- **How:** the engine first (a lasting list of what goes out and comes in, attempts, retries, a stop for a person), then read-only looks at a staging shop, then products, stock, prices and orders. Independent checkers followed the written test sheets.
- **Changed:** Bridge 0.1.0 to 0.14.0.
- **Outcome:** products, stock, prices, wholesale group prices, orders, customers and comparisons work against a staging shop. See the [job list](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/JOBS.md).
- **Left:** stock could still be sold twice (H-08).

### H-05. First practice site (28 Oct to 3 Nov)

- **Why:** the PIM needed a real site.
- **How:** a stock ERPNext image, then three apps, then twelve, in `cetech-platform`.
- **Outcome:** retired. Its rules for restores, image identity and upgrades on a live site were kept in [FROM_CETECH_PLATFORM](../runbooks/FROM_CETECH_PLATFORM.md).

### H-06. Architecture audit (15 Dec)

- **Why:** four repositories, unclear owners, several AI sessions at work at once.
- **How:** all code read; options compared; a hybrid recommended. The owner then set the number of repositories at three, and the plan was rewritten the same day.
- **Changed:** [ARCHITECTURE.md](../ARCHITECTURE.md), [MIGRATION.md](../MIGRATION.md), ADR-0001 to 0008 ([suite 5](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/5)); the archive of `cetech-platform`.
- **Got in the way:** the plan said production ran Frappe 15. The staging work read the live version a day later: it was already 16.54, so the "biggest risk" did not exist ([suite 11](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/11)).
- **Outcome:** one home for architecture, images, releases and site scripts.
- **Left:** two repository renames and the removal of old script copies, both held until after the launch.

### H-07. A public surface between the apps (16 Dec)

- **Why:** the Bridge reached into about 18 internal parts of the PIM.
- **How:** `cetech_pim/api.py` names what other apps may use; a test in the Bridge fails on any other import ([PIM 47](https://github.com/WB-DevWorld/cetech_pim/pull/47), [Bridge 25](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/25), [ADR-0005](../adr/0005-pim-public-surface.md)).
- **Outcome:** the apps can be released apart. The minimum version still has to be right (L-03).

### H-08. Overselling (16 to 17 Dec)

- **Why:** the stock figure sent to the shop left out web orders not yet submitted and till sales not yet booked, so the same goods could be sold twice.
- **How:** both are now taken off, and a change reaches the shop in about a minute ([Bridge 26](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/26), [Bridge 28](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/28)).
- **Got in the way:** the code took hours; getting it to staging took a day. The new Bridge was built with an old PIM and the update failed on a missing module. A tag was made one commit early. A failed image pull was called "registry lag" and given retries ([suite 29](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/29)); the server's log showed a missing read permission ([suite 30](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/30)).
- **Outcome:** on staging 17 Dec. This day led directly to automatic releases (H-15).

### H-09. New staging and rehearsals (15 to 18 Dec)

- **Why:** nothing should reach production that has not run on a copy of its data.
- **How:** staging as its own project, deployed from a release manifest ([suite 16](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/16), [suite 20](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/20)). The update was rehearsed on copies of production, with a timed way back.
- **Got in the way:** the first recorded image fingerprint could not be pulled ([suite 10](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/10)); one tag was built twice ([suite 15](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/15)); an official app the old production used was missing from the new image ([suite 12](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/12)).
- **Found by it:** a nightly job on the old system had been failing without anyone knowing (L-08).
- **Outcome:** three clean rehearsals before the first production installation.

### H-10. Moving the work to another computer (16 Dec)

- **Why:** the project lived on one laptop.
- **How:** a read-only comparison of both machines by file fingerprint, a full backup, additions only, then a second comparison.
- **Got in the way:** code moved easily because it was on GitHub. The private folder, stored keys, linked Git worktrees and scheduled checks did not: each needed its own step.
- **Outcome:** everything verified on the new machine; one last comparison before the old one is retired was asked for on 20 Dec. We did not see its result.

### H-11. Medusa as a second kind of store (17 to 21 Dec)

- **Why:** the new shops sell through Medusa.
- **How:** first orders and stock, then products and prices, then fulfilment, payments, addresses and tax lines. Each has its own switch, off by default ([ADR-0009](../adr/0009-medusa-as-a-bridge-store-kind.md), [Bridge 32](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/32), [Bridge 34](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/34), [Bridge 36](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/36), [Bridge 38](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/38), [Bridge 43](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/43)).
- **Got in the way:** the first real product was refused as a duplicate. The Bridge asked Medusa for one code with a parameter Medusa ignores, so Medusa answered with every product ([Bridge 40](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/40)). All tests had passed, because the stand-in for Medusa behaved as we expected and not as Medusa does.
- **Outcome:** a product, its stock, a simulated order and its delivery went around the full circle on staging on 18 Dec, with no real money.
- **Left:** packs of several units ([Bridge 80](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/80), merged on 24 Dec, off), categories and group prices.

### H-12. First production installation (18 to 19 Dec)

- **Why:** the shop teams needed ERPNext with both apps.
- **How:** the existing system was updated in place. A clean new installation and a two-step move had been considered and rejected: more freezes, no tested data mapping.
- **Got in the way:** the connection test to the shop passed, but nothing was sent. The test ran on one machine and the background jobs on another (L-07).
- **Outcome:** PIM 0.21.0 and Bridge 0.15.2 on production, sending on, order reading off until a practice order.

### H-13. Who sells and who supplies (18 to 21 Dec)

- **Why:** several businesses share a till, a website and one checkout.
- **How:** first one company with a cost centre for each business; two days later a shop company that sells, with supplying companies behind it ([ADR-0011](../adr/0011-shop-company-sells.md), [suite 45](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/45)). Every product and order line names its owner ([PIM 54](https://github.com/WB-DevWorld/cetech_pim/pull/54), [Bridge 52](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/52)).
- **Got in the way:** the model changed after code for the earlier one was merged ([suite 36](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/36)).
- **Outcome:** built, and run on staging.
- **Better:** settle the seller, the owner of the goods and the receiver of the money before building checkout, books or orders (W-02).

### H-14. Where a product may be sold (21 Dec)

- **Why:** the shop team and ours both wanted to decide.
- **How:** one rule: only upstream can say yes, either side can say no (D33, [PIM 56](https://github.com/WB-DevWorld/cetech_pim/pull/56), [Bridge 53](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/53)).
- **Outcome:** clean split of work between two teams. The Medusa team added its own guard, since Medusa accepted a product in a cart that was not in the shop's channel.

### H-15. Automatic releases (21 Dec)

- **Why:** H-08.
- **How:** a version and changelog heading on main make the tag; a manifest change builds the image and deploys staging ([PIM 60](https://github.com/WB-DevWorld/cetech_pim/pull/60), [Bridge 56](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/56), [suite 66](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/66)); a manifest records what production runs ([suite 68](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/68)).
- **Got in the way:** a merge made by GitHub's own token starts no other workflow, so the first tag never came ([PIM 62](https://github.com/WB-DevWorld/cetech_pim/pull/62), [Bridge 59](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/59)).
- **Outcome:** first release without hands on 21 Dec at 22:30. Eleven more app releases followed by the evening of 23 Dec.

### H-16. Pricing engine (21 to 23 Dec)

- **Why:** nothing stopped a sale below cost plus margin.
- **How:** a separate module inside the PIM that neither imports the PIM nor is imported by it, so it can move out later (D34, [PIM 58](https://github.com/WB-DevWorld/cetech_pim/pull/58)).
- **Got in the way:** the requirement had been written down for days. An audit on 19 Dec named the gap, but nobody was given the work until the owner asked on 21 Dec. After release, till staff could see cost on an Item ([PIM 63](https://github.com/WB-DevWorld/cetech_pim/pull/63)) and later on another form ([PIM 84](https://github.com/WB-DevWorld/cetech_pim/pull/84)).
- **Outcome:** on staging, starting at "do nothing".

### H-17. The website's catalogue into ERPNext (22 Dec)

- **Why:** thousands of products existed only on the website.
- **How:** the shop's own export, matched by code and name. Everything unclear went in disabled, with a list for a person. A trial of about a hundred, an undo, a full run on staging, then production.
- **Got in the way:** the website refuses automated reading. We did not work around that; the owner made the export.
- **Outcome:** loaded, with no existing Item changed.
- **Left:** look-alikes and missing prices wait for a person; groups and brands are corrected after the launch ([suite 111](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/111)).

### H-18. The PIM makes the ERPNext Item (22 to 23 Dec)

- **Why:** staff had to enter a product twice.
- **How:** tried on staging with one trial paint, from creation to the test shop (D35, [PIM 65](https://github.com/WB-DevWorld/cetech_pim/pull/65), [PIM 67](https://github.com/WB-DevWorld/cetech_pim/pull/67), [PIM 72](https://github.com/WB-DevWorld/cetech_pim/pull/72)).
- **Got in the way:** the stock unit was silently ERPNext's default and not the one set; the picture did not arrive because the site did not know its own web address; the note about it named the wrong cause ([Bridge 66](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/66)); "Send products now" sent everything ([Bridge 63](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/63)).
- **Outcome:** passed on staging. Planned for production at the end of the second launch update.

### H-19. A PIM that staff can use (22 to 23 Dec)

- **Why:** the owner asked whether a 16-year-old could use it. The honest answer was no.
- **How:** other systems studied; one simple page over the same records (D36, [PIM 66](https://github.com/WB-DevWorld/cetech_pim/pull/66)). The next day one layout for every page of both apps (D44, [PIM 86](https://github.com/WB-DevWorld/cetech_pim/pull/86); [PIM 85](https://github.com/WB-DevWorld/cetech_pim/pull/85) and [Bridge 73](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/73) open).
- **Outcome, measured by script:** a simple product went from 39 presses, 7 typed boxes and 6 forms to 15 or 16 presses, 4 boxes and 1 page.
- **Left:** no real member of staff has been watched using it (K-01).

### H-20. Products from photos, and words for each place (22 to 23 Dec)

- **Why:** staff photograph goods first; and one English text served the whole world.
- **How:** photos start a draft; suggestions stand beside each box and a person accepts or leaves them (D37, D38, [PIM 70](https://github.com/WB-DevWorld/cetech_pim/pull/70), [PIM 74](https://github.com/WB-DevWorld/cetech_pim/pull/74)). Five ideas were taken from the Matlao team's AI and four were rejected with reasons, such as AI-made product photos and publishing without a person.
- **Outcome:** on staging. Tested with a stand-in for the AI, never with a real key or real goods.

### H-21. One picture store (22 to 23 Dec)

- **Why:** each shop kept its own copy of every picture.
- **How:** each file stored once, and a choice for each product and shop: shared, own choice, or left to the shop (D42, D43, [PIM 78](https://github.com/WB-DevWorld/cetech_pim/pull/78), [PIM 79](https://github.com/WB-DevWorld/cetech_pim/pull/79), [Bridge 60](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/60)).
- **Got in the way:** Frappe's uploader shrank photos before the PIM saw them ([PIM 68](https://github.com/WB-DevWorld/cetech_pim/pull/68)). A choice changed and then changed back never reached the shop; the check on staging found it hours before a production window ([PIM 81](https://github.com/WB-DevWorld/cetech_pim/pull/81)).
- **Outcome:** released in PIM 0.29 and Bridge 0.22, switched off until the bucket exists.

### H-22. Delivery (20 to 23 Dec)

- **Why:** nobody had set out how an order is packed, priced and delivered for each company and shop.
- **How:** a blueprint, then "Delivery HQ": the existing Delivery Engine's core as the one calculator for every shop ([ADR-0012](../adr/0012-delivery-hq-connected-mode.md), [suite 107](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/107)).
- **Got in the way:** the first blueprint was written without reading the owner's own earlier plan. It gave order completion to the wrong system and proposed a courier service the owner had ruled out. Corrected the same day.
- **Outcome:** a contract and set-up scripts are merged ([suite 112](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/112)); the Bridge's parts wait until after the launch ([Bridge 77](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/77), [Bridge 79](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/79)).

### H-23. Whole-project review and quality standard (21 Dec)

- **Why:** a check before the cut-over to a new year.
- **How:** requirements, code, plans and other teams' documents compared; a shared [quality standard](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/quality/STANDARD.md) with a gate that only reports for its first month ([PIM 59](https://github.com/WB-DevWorld/cetech_pim/pull/59), [Bridge 55](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/55)).
- **Outcome:** a numbered list of open findings in each app. The owner rejected a freeze on new functions, so new work goes behind switches instead.

### H-24. Launch preparation (23 Dec, still running)

- **Why:** a first shop opens on 26 December, or when the Medusa team's new servers have passed their tests.
- **How:** one thread owns releases, staging, rehearsal and production, with written merge rules, a runbook ([suite 89](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/89), [suite 90](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/90)) and a public status page.
- **Got in the way:** the versions chosen for the launch changed three times in a day. Two production windows closed without a deploy, because the one press that belongs to the owner did not come in time. Both ended at the announced minute with everything switched back on and checked.
- **State when this was written:** not launched. Production still runs the versions of H-12. PIM 0.29.1 with Bridge 0.22.0 passed on staging and on a copy of production. See [the status page](../status/LAUNCH_STATUS.md).

### H-25. Before the code (September to 16 Oct)

HISTORICAL: from the project's private notes. No public record exists.

- **Why:** a web shop, spreadsheets and people's memory each held a different truth about the goods.
- **How:** ERPNext, the web shop, an automation tool and a file store were tried side by side. Ready-made product systems were compared with building our own.
- **Outcome:** one written decision on 16 October: build the product system as an app inside ERPNext, on a new platform kept apart from the old one, with one owner for each fact. A separate product system was turned down because it would need its own users, its own rights and a second copy of the Items.
- **Better:** the same paper could have settled who sells and who supplies. That waited until December (W-02).

### H-26. Tasks, proofs and no users (17 to 28 Oct)

HISTORICAL: from the project's private notes.

- **Why:** the first version was written in two days, and the owner wanted certainty before it went further.
- **How:** one AI assistant wrote exact tasks and checked the results by checksum; another did them on a laptop; the owner approved each step.
- **Got in the way:** much paper for little change. The notes themselves say that many assessments by AI are not evidence. A review from the code at the end of the month said the screens followed the records and not the work.
- **Outcome:** a clean base, and a method that was dropped for small slices with tests. Lessons L-55 and L-56.

### H-27. Late work, switched off (24 Dec)

- **Why:** the owner asked for everything that does not need him to be built and merged.
- **How:** each piece behind a switch that starts off, merged in an order one thread gave.
- **Changed in the PIM:** plainer pages throughout, a report of prices below the floor, drawings from measured sizes, white backgrounds, voice notes, photos of many products at once, and whether goods may be sent abroad ([0.30.0](https://github.com/WB-DevWorld/cetech_pim/pull/96), [0.31.0](https://github.com/WB-DevWorld/cetech_pim/pull/101)).
- **Changed in the Bridge:** packs at Medusa, quantity prices, dollar orders and the day's rate, several sellers of one product ([ADR-0014](../adr/0014-several-sellers-of-one-product.md)), packing and delivery with a rider's page ([ADR-0013](../adr/0013-dispatch-in-the-bridge.md)), and a contract with 63 acceptance cases for any new shop ([0.23.0](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/82), [0.24.0](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/90)).
- **Got in the way:** a real Medusa showed two things no test had (K-17, K-21).
- **State when this was written:** PIM 0.30.0 with Bridge 0.23.0 on staging and rehearsed on a copy of production. Production was updated later that day (H-29). The newer pair is built and waits.

### H-28. The complete knowledge base (24 Dec)

- **Why:** the owner asked that another team could understand, run and extend the project without the people who made it, and that this stays true.
- **How:** all documents of the three repositories compared with the code; the project's folder on one computer read for the early history; reference pages made by a script; one index; rules and a check that keep it in step.
- **Changed:** see [PROJECT_KNOWLEDGE_INDEX.md](../../PROJECT_KNOWLEDGE_INDEX.md).
- **Outcome:** out-of-date claims corrected in all three repositories. Lesson L-54.
- **Left:** what was not read is listed in [the knowledge README](README.md#what-was-reviewed-and-what-was-not).

### H-29. One update of production for the launch (24 Dec, 10:44 UTC)

- **Why:** production still ran PIM 0.21.0 and Bridge 0.15.2, and the launch needed what was built since.
- **How:** one update instead of two, along [the runbook](../runbooks/PRODUCTION_UPDATE_2026-12.md). It was rehearsed the same day on a throwaway copy of production's data, straight from the old versions, and both apps' full tests ran together on the very image that was deployed. The owner gave the word and pressed Deploy.
- **Outcome:** VERIFIED by the launch team: production runs PIM 0.30.0 and Bridge 0.23.0. Every check passed, and the set-up changed nothing when it ran a second time.
- **Not proved yet:** sending to the shop's platform from production, an order there, and a till sale on the new versions. [The launch status](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/launch-status/docs/status/LAUNCH_STATUS.md) says where these stand.

### H-30. Nine teams design one target (24 Dec)

- **Why:** the owner asked all teams to debate, on GitHub, what a product and commerce system for every kind of goods should look like, with a record for each large decision.
- **How:** [one issue](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141) in the storefront's repository. Each team also tried its weakest point.
- **Outcome:** [records 0016 to 0044](../adr/README.md) and [the target architecture](../plans/TARGET_ARCHITECTURE.md) ([suite 167](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/167), [suite 170](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/170)). All are **proposed**; the owner has approved none. What did not need the owner was built the same evening, such as an id that never changes for each product, and three-way answers for fragile, battery and flammable. Lessons L-68, L-74.

### H-31. The opening version is chosen (24 and 25 Dec)

- **Why:** staging changed so fast that the owner asked for one large update of production just before the opening, instead of several.
- **How:** everything green by a fixed hour went into PIM 0.34.0 and Bridge 0.28.0. One repair to the promised day made it Bridge 0.28.1. After that hour `main` was closed to all but repairs for the opening. The owner then let the audit's repairs into `main`, not into the opening version.
- **Outcome:** reported by the launch team on 25 December: both apps' tests passed for the pair with 0.28.0, and the pair with 0.28.1 updated a copy of production's data without a fault. Production still runs the versions of H-29. The update and the opening are planned, not done. Lessons L-62 to L-64, L-73.

### H-32. A crash and a closed door on shared staging (24 and 25 Dec)

- **What happened:** a listing command crashed Docker for all teams on 24 December, 20:01 UTC. A few hours later the server stopped accepting our sign-in, and the day's staging update waited.
- **Outcome:** the apps were started again the same evening. All teams agreed on rules for storage and for commands on shared servers. The sign-in was still blocked when this was written, on 25 December in the evening. Lessons L-58 to L-61.

### H-33. One holiday list for every shop (25 Dec)

- **Why:** the owner wants each company to set, once, the days without delivery.
- **How:** agreed between the teams in one evening: Medusa keeps the list, each order carries a copy, and ERPNext's own list counts when an order has none.
- **Outcome:** the rule for next-day orders is corrected and released ([Bridge 134](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/134)). Reading the list is built and waits as a draft ([Bridge 136](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/136)). Lessons L-65 to L-67.

### H-34. The first two members of staff try the PIM (24 and 25 Dec)

- **Why:** "easy" had been measured in presses, never seen in people (K-01).
- **How:** two people new to it added products on staging and wrote down what stopped them: 23 points.
- **Outcome:** repaired in [PIM 124](https://github.com/WB-DevWorld/cetech_pim/pull/124), merged on 25 December, not on staging yet. Their second try is still to come. Lessons L-69, L-71, L-77.

### H-35. What each kind of product must say (24 and 25 Dec)

- **Why:** a shop for every kind of goods needs to know what to ask about each.
- **How:** a ready-made kind for every group of Google's categories, discussed with the other teams and counted again by Matlao's.
- **Outcome:** 157 kinds with their questions, and a dated edition so that a site can see what is new. Lesson L-70.

### H-36. The product audit and its repairs (25 Dec)

- **Why:** the owner asked for a check of the whole product, as a buyer of such software would do it.
- **How:** a private test site with 6,500 made-up products; every page, rule and round measured.
- **Changed:** numbers read as people type them; one button that stops a sale; notes to whoever is next; the most urgent change sent first; light rounds for stock and prices; expired goods left out of the stock figure; a customer's details erased on request; a [restore test](../runbooks/RESTORE_TEST.md), a [load test](../../sites/load_test/README.md) and a [monthly list](../runbooks/MONTHLY_UPDATE.md) ([PIM 125](https://github.com/WB-DevWorld/cetech_pim/pull/125), [Bridge 133](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/133), [suite 181](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/181)).
- **Outcome:** merged on 25 December, not released. Not proved: a real shop, real staff, a screen reader, and a restore from the real store of copies. Lessons L-72, L-74 to L-76.

### H-37. Every team learns from every team (25 Dec)

- **Why:** the owner asked that no team solves alone what another has already solved.
- **How:** the lessons pages of all eight other teams read; [what we took from each](FROM_OTHER_TEAMS.md) written down; lessons collected every day and important ones announced on [one shared page](https://github.com/WB-DevWorld/POII/issues/446), which POII opened and keeps.
- **Left:** whether the habit lasts can only be seen in the dates of the pages.

### H-38. Whole pieces of business on a practice system (25 to 26 Dec)

- **Why:** each part had its own green tests, and nobody had seen an order go from a real shop to an invoice.
- **How:** [`sites/journeys/`](../../sites/journeys/README.md) starts ERPNext, both apps and a real Medusa, and walks orders, stock, the till and money ([suite 196](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/196)). The first walk found six faults, repaired in [Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139).
- **Left:** the proof table is [LAUNCH_READINESS.md](../status/LAUNCH_READINESS.md). L-85, L-86.

### H-39. The newest version on staging, and the launch moves (26 Dec)

- **Why:** the owner decided to launch with the newest version, not the one fixed two days earlier, and to have everything he had described switched on at staging.
- **How:** staging went from PIM 0.34.0 with Bridge 0.28.1 to PIM 0.38.0 with Bridge 0.32.0 in one day, each step with a backup and a rehearsal on a copy of production. The scheduler runs on staging for the first time. The owner then walked staging and found the staff's way not guided; the launch moved and has no date yet ([suite 222](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/222)).
- **Left:** production stays on the earlier pair. L-79, L-80, L-84.

### H-40. One guided path for staff (26 Dec)

- **Why:** staff had to guess the next press (H-39).
- **How:** the product page in the PIM in four numbered steps and a review (PIM D81), each person's own first page, and walks of the path by role on the practice system ([suite 224](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/224), [suite 225](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/225)).
- **Left:** what is still wrong is listed in [PRODUCT_CYCLE.md](../status/PRODUCT_CYCLE.md); the owner's own walk and a trial by real staff decide. L-79, L-81.

### H-41. First trial with the Delivery Engine on staging (26 Dec)

- **Why:** the Bridge tells the WooCommerce shop's Delivery Engine how a delivery goes; it had only been tried against that team's own copy.
- **How:** one delivery order walked on staging from Delivery Note to delivered, every message accepted at the first try; a collection order was left alone, as agreed.
- **Left:** a rider's trip, a part delivery and the hand-over of a collection are not tried. Found on the way: L-82, K-33, K-35.

### H-42. The guided path carried to its end (26 to 27 Dec)

- **Why:** H-40 stopped at the product. The owner's brief goes from a customer's request to support after the sale.
- **How:** in one night and a day, each piece walked as the person who does it: a product new to us, suppliers' prices, buying at the market, suppliers' bills, goods with serial numbers and expiry dates, damaged and late goods, returns at the till, our own riders, refunds, customers' invoices. The owner's tests A to G run as scripts, 135 of 135 on the pair released for the launch ([suite 255](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/255)).
- **Left:** an unaided trial by real staff. What was built after Bridge 0.37.0 waits for the version after the launch. L-95 to L-104.

### H-43. The versions for the launch (27 Dec)

- **Why:** each round of walks found faults a first sale would meet.
- **How:** PIM 0.39.0 to 0.43.0 and Bridge 0.33.0 to 0.37.2 in a day and a half. From Bridge 0.37.0 on, only repairs that a first sale needs, cut from the tag while main goes on ([Bridge 196](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/196)). Staging runs PIM 0.43.0 with Bridge 0.37.2 ([suite 261](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/261)), and the update was rehearsed twice on a copy.
- **Left:** production is updated on the owner's word. L-112.

### H-44. Getting ready to sell through WooCommerce (26 to 27 Dec)

- **Why:** the owner wants ERPNext, both apps, WooCommerce and the Delivery Engine selling together as soon as it is safe.
- **How:** WooCommerce journeys with the real payment plugin on a practice shop, a read-only check of a fresh copy of a shop, a daily check for staff that begins with the money, and a check that each product would find its Item before the first order is read ([suite 241](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/241), [suite 246](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/246), [suite 266](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/266)). A collection order was walked with the Delivery Engine on staging and passed.
- **Left:** each shop starts on the owner's word, with a backup first. L-107 to L-111.

### H-45. A web order from the basket to the parcel (27 to 28 Dec)

- **Why:** the shops had to sell on the new road, and a sale touches the shop, the payment company, ERPNext, the store and the parcel.
- **How:** orders were walked on a practice shop and on staging, by card and by mobile money, for the buyer and for somebody else, for collection and for delivery ([suite 283](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/283), [suite 284](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/284), [suite 290](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/290)). Repairs: the stock taken once for each payment ([Bridge 213](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/213)), who waits for which goods ([Bridge 207](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/207)), a paper that names the receiver ([suite 291](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/291)). A way out for the launch day was written as a program ([suite 285](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/285)).
- **Left:** what was merged into the Bridge after 0.37.3 waits for the version after the launch. No unaided trial by real staff. L-116 to L-125.

### H-46. The launch day, and the standstill (28 to 30 Dec)

- **Why:** the owner had set 28 December for the first sales through WooCommerce.
- **How:** the production update planned for the early morning did not start at its hour, because something it needed was not ready. It was planned again for midday, and the hour of the launch was moved twice, to 17:00. About 12:30 the use limit of the shared account ran out, and the work of all threads stopped until 19:00 on 30 December. The daily runs of this knowledge base on 28 and 29 December did not happen either.
- **Result:** production got PIM 0.43.0 and Bridge 0.37.3 on the evening of 30 December, all checks passed (from the release thread's record; not looked at for this page). L-131.

### H-47. The whole project is audited, and gets a record that stays alive (31 Dec)

- **Why:** a question about product codes was answered for one web shop only. The owner had said before that a SKU tells apart the same item sold by different companies, in any shop. He had to say it a third time, and asked for a record that makes another recovery of the project unnecessary.
- **How:** all his messages since 15 December and his two requirement documents were read beside the code. New: [docs/business](../business/README.md) with the companies and shops, a register of his decisions, the nine workflows, and what was wanted beside what is real. `CLAUDE.md` leads each session there.
- **Result:** 44 requirements compared, fifteen gaps. The first one is the SKU itself: decided on 18 and 26 December, built in the PIM, and not what a shop is given. Our own rule had said "code first" when pages disagree. It is corrected.
- **Left:** the repair of the gaps; reading the live systems. L-135, L-136.

### H-48. Getting ready for the first of January (31 Dec)

- **Why:** the companies' own books begin on 1 January 2027, the staff are to try staging, and the audit of the morning had shown what decided things had not arrived.
- **How:** 55 pull requests in the three repositories since the evening of 30 December. Three releases of the store app and one of the PIM (Bridge 0.38.0, 0.38.1, 0.39.0; PIM 0.44.0), walked first with every switch on that a site would have, then on staging ([suite 311](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/311), [suite 313](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/313)). Each task of the staff test was done first by role on a practice shop ([Bridge 233](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/233)). The first step of each company's own SKU went on at the Medusa staging store ([Bridge 236](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/236)).
- **Result:** the owner decided that ERPNext alone works out the final price, tax inside, with all the steps and wholesale prices, for every shop (BD-72). Repairs for G-01, G-16 and G-17 are in one open pull request ([Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237)).
- **Left:** that pull request and the tests over the turn of the year ([Bridge 239](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/239)); the staff test by real people. L-137 to L-150.

### H-49. Turn of the year: prices, places and tax (31 Dec evening, 1 Jan)

- **Why:** each company's own books start on 1 January 2027, prices are to come from ERPNext for every shop (BD-72), and the owner asked for a review of all taxes, at home and abroad.
- **How:** PIM 0.45.0 and Bridge 0.40.0 were released in the evening with the repairs for G-01, G-16, G-17, G-20 and G-21 ([PIM 170](https://github.com/WB-DevWorld/cetech_pim/pull/170), [Bridge 240](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/240)). All teams that handle addresses agreed on places ([suite 340](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/340), [suite 341](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/341), BD-73). Two reviews of tax, tried on a throwaway ERPNext, gave the page [Tax](../business/TAX.md), G-22, G-23 and a proposal, ADR-0046 ([suite 342](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/342), [suite 343](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/343)).
- **Result:** the tests had failed at once when the year turned, because their site had no Fiscal Year for the year before ([Bridge 239](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/239)); that was repaired before the release. No tax setting was changed.
- **Left:** the new pair on staging ([suite 339](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/339), open on 1 January), and with it the proof for the five gaps. L-151 to L-166.
