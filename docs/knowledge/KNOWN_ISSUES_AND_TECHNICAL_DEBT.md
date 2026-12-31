# Known issues and technical debt

State on 24 December 2026. Each line says how we know. The open findings about screens and journeys have their own lists, which stay the source: [PIM audit](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/quality/EXPERIENCE-AUDIT.md) and [Bridge audit](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/quality/EXPERIENCE-AUDIT.md). What the Bridge still has to build is in its [job list](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/JOBS.md). Launch matters are on the [status page](../status/LAUNCH_STATUS.md).

**Not listed here on purpose:** anything about security that is still open. That goes to the owner directly, never into a public file.

## Not proven yet

| No. | What | How we know | What it means |
|---|---|---|---|
| K-01 | No real member of staff has been watched using the simple pages, and nobody has tried them with a screen reader | PIM audit EA-002, EA-006, EA-015 | "Easy" is measured in presses, not seen in people |
| K-02 | The staff pages have been load-tested on a development machine only ([figures](../../sites/load_test/README.md)). The system has never been given many orders at once | Audit of 19 Dec; the test of 25 Dec | We do not know the limit |
| K-03 | Medusa's newer parts (order changes after the draft, daily comparison, promised day) were tried with stand-ins | Work record of the change; [Bridge 67](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/67), [Bridge 68](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/68) | Expect surprises of the kind in L-11 |
| K-05 | Many switches that are off. [SWITCHES.md](../reference/SWITCHES.md) now lists every one from the code, but not who turns each on, when and after which check | Made from the record types of both apps, 24 Dec | Finished work can stay unused, or be turned on without its check (R-14) |
| K-06 | Photo reading, AI suggestions and voice notes were tested with a stand-in for the provider, and only a few times with a real one on staging (27 to 29 Dec): texts and one picture came, no usable reading of a photo | Work records; PIM audit EA-021; staging, read on 31 Dec | Quality and cost on real goods are unknown (G-07) |
| K-07 | One PIM test failed once in CI and passed when repeated (`test_simple_pages`). The cause was not found | Work record, 23 Dec | If it fails again, look for the cause before running it again |

## Built, but no customer sees it yet

| No. | What | Waits for |
|---|---|---|
| K-08 | Storefronts read only a part of what the Bridge sends to Medusa. In their public code of 24 to 31 Dec: Matlao reads `cetech_media_by_channel`, `cetech_variant_pictures` and `cetech_local_texts`; the new CETECH shop reads `cetech_local_texts` only; neither reads `cetech_words_by_channel` | The storefront teams. The fields are described in the Bridge's [PICTURE_STORE.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/PICTURE_STORE.md) and [MEDUSA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/MEDUSA.md) |
| K-09 | The shared picture store is off. Until then a picture that staff add stays private and does not reach Medusa | The owner's storage bucket |

## Debt in the code and repositories

| No. | What | How we know | Do |
|---|---|---|---|
| K-10 | Old build files and site scripts are still under `dev/` in both apps. Thirteen files in `cetech_pim/dev/practice_site` have no copy here | Compared by name, 23 Dec | After the launch: keep what is still used, then remove (R-07) |
| K-11 | Record types of the Bridge still named `PIM WooCommerce ...` | Bridge engineering notes | Rename last; it touches records |
| K-12 | Two planned repository renames | [MIGRATION.md](../MIGRATION.md) section 2 | After the launch, or drop them: every link in three repositories points at the old names |
| K-13 | Three workflows for the first images of November are kept and marked legacy (`build-images`, `smoke-install`, `verify-images`) | The files | Remove once nothing uses those images |
| K-14 | The pull request that records a new image's fingerprint is made by hand each time | [suite 87](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/87), [suite 100](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/100), [suite 103](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/103) | Let the image workflow open it (R-06) |
| K-15 | `CHANGELOG.md` is one file for all parallel work | L-42 | R-06 |
| K-16 | The minimum PIM version a Bridge needs is written in words only | Changelogs; the image build imports only the two `hooks` files | R-08 |
| K-17 | A Medusa pack of several units and its single pieces are not added up in one basket by Medusa, so the switch Send Packs of Several Units stays off | [Bridge 80](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/80), merged 24 Dec after a trial on a real Medusa 2.24.0 | Wait for the Medusa team, then the owner's word on the pack's price |
| K-18 | Two stock places for one product can split an order | One staging order, 23 Dec. [Bridge 80](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/80), merged 24 Dec, sends stock only to the place of the company that sells the product | Try it again on staging with that version, then close |
| K-19 | A changed detail field sends every product again | L-16 | Count before each release |
| K-20 | Two documents still called the app repositories private; they are public on purpose since 22 Dec | [ADR-0007](../adr/0007-ownership-on-github-free.md) and earlier text | ARCHITECTURE.md corrected with this review; branch protection can now be looked at again (R-12) |
| K-21 | Medusa 2.24.0 refuses to mark part of an order line as delivered when all of that item's stock there is promised | Tried on a real Medusa, 24 Dec; the same at Medusa's own screen | [Bridge 80](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/80) works around it. Until that version is live, [section D of the update page](../runbooks/PRODUCTION_UPDATE_2026-12.md) |
| K-22 | The laptop stack is built on Frappe 16.52.0 and ERPNext 16.51.1, CI on 16.60.2 and 16.60.0 | The Dockerfile and `ci.yml`, 24 Dec | R-20 |
| K-23 | This repository has no licence file; both apps are MIT | The files, 24 Dec | The owner chooses (R-18) |
| K-24 | Five record types have no description in their own file | [DATA_MODEL.md](../reference/DATA_MODEL.md), 24 Dec | Add one with the next change to each |
| K-26 | The shared staging server runs a Docker version that a listing command can crash, and apps then stay down | L-58; seen on 24 Dec | Do not run it. The teams plan the update together in January |
| K-27 | `sites/upgrade_site.sh` says "the same before and after" when the counting gave nothing both times, and goes on when the checks print nothing | Read on 25 Dec, L-78 | Read the counts and the line `ALL CHECKS PASSED` yourself. Repair it after the opening, because the present script is the one that was rehearsed |
| K-28 | Our compose files set no limit for container logs. Whether the servers set one themselves was not looked at | The files under `deploy/`, 25 Dec | Set one on staging in January as agreed with the other teams, then on production |
| K-29 | An online order invoiced in parts takes the whole tax and delivery fee each time, up to and including Bridge 0.29.0. A credit note for a part does the same | Walked on 25 Dec; [Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139) | One invoice for each order until a release has it |
| K-30 | A shop's own messages are all refused, up to and including Bridge 0.29.0. Orders are read on a timer | Walked with a real Medusa, 25 Dec; [Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139) | Leave the messages' secret empty until a release has it |
| K-31 | Till sales carry no Sales Channel, up to and including Bridge 0.29.0. Making the channel compulsory would stop the till | The till's screen, 25 Dec; [Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139) | Do not run `sales_channels.py --mandatory` before a release has it. Earlier sales stay without |
| K-32 | Each reading of a Medusa shop's orders asks two questions for every order, up to and including Bridge 0.29.0 | 109 questions for 53 orders, 11 with the repair; [Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139) | Release it within weeks of the opening |
| K-33 | Production has no `scheduler_tick_interval`, so a job registered for every minute runs about every four minutes | Read on 26 Dec, L-82; staging has 60 seconds since [suite 223](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/223) | Stock and order rounds are slower there than the pages say. The line is in production's set-up since 26 Dec, on the owner's yes ([suite 230](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/230)), and starts to count with the next production update |
| K-34 | Images built before [suite 221](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/221) all carry one build mark, so a browser keeps old page scripts after an update | Seen on staging 26 Dec, L-80 | Production needs an image with that change in its next update. Until then: a fresh browser after an update |
| K-35 | ERPNext refuses a courier Shipment when the selling company has no address | The Delivery Engine trial on staging, 26 Dec | Read each selling company for an address before the first courier delivery |
| K-36 | Bridge 0.37.3 and before: the lists of orders look only through the newest 500; a discarded draft Purchase Order hides its request from the buyer; "Riders Collect Cash" does not work | Walked on 27 Dec; repaired on main, [Bridge 200](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/200) and [Bridge 201](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/201) | Delete a draft instead of discarding it, keep riders' cash off, and release the next version before a shop has 500 orders newer than one still waiting |
| K-37 | The Google product feed is made by a person's press or a command only. No job makes it, though our list of connections said so until 27 Dec | `hooks.py` of the Bridge at `f763f65` | Make the file by hand after changes, or add the job before the feed is given to Google |
| K-38 | Our restore test and update script repeat lines of an error as the database wrote them. Such a line can hold a customer's row, and would then stand on the screen or in a log | INFERRED from `sites/restore_test.py` and `sites/upgrade_site.sh`, 30 Dec, after five other teams saw it with their own. Not tried on ours | Run both only where the output stays private, and never paste it into an issue or a chat. R-30 |
| K-39 | ERPNext's own print designs of a Delivery Note show only the payer's address and leave out the Instructions | Seen on paper, 28 Dec, [suite 291](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/291), [Bridge 217](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/217) | Our design "Parcel paper" names the receiver. It has to be put on each site by its script. Until then read the receiver on the order |
| K-40 | At a Medusa store a product's web address changes when its title is changed, if nobody typed a web path of its own: the old link then leads nowhere, for customers and for search engines | VERIFIED in code, 31 Dec: `medusa/products.py` makes `handle` from the path, or else the title, at every sending; the PIM's simple page offers no box for the path. Found first by our own test of 26 Dec | Keep the first address a store was given for a product, unless a person types another. Until then type the web path before the first sending, or leave the title |
| K-41 | Bridge 0.39.0 and before: a delivery address that changes at the shop after the Sales Order was made stays the old one on the Sales Order, the Delivery Note, the riders' board and a courier's Shipment. And accounts cannot save the invoice of an order of which a part came back before it was invoiced | Seen on the practice shop, 31 Dec; repaired in [Bridge 233](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/233), merged on 31 Dec, in the version after 0.39.0 | Look at the address on the shop's order before the goods leave; leave such an invoice until the next version |

## Closed since the last review

| No. | What it was | How it was closed |
|---|---|---|
| K-04 | Both apps' suites did not run by themselves on a built image after 21 December, because a run started with GitHub's own token starts nothing after it | [suite 114](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/114), merged 24 December. VERIFIED an hour later: run 51500453832 was started by the workflow for the image recorded that night, and passed |
| K-25 | The repairs of the staff trial and of the audit of 25 December were not on production | HISTORICAL, from the release thread's record: production has had PIM 0.43.0 and Bridge 0.37.3 since 30 December, which hold them |
