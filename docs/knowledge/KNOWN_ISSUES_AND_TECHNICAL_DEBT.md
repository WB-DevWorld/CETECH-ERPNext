# Known issues and technical debt

State on 23 December 2026. Each line says how we know. The open findings about screens and journeys have their own lists, which stay the source: [PIM audit](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/quality/EXPERIENCE-AUDIT.md) and [Bridge audit](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/quality/EXPERIENCE-AUDIT.md). What the Bridge still has to build is in its [job list](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/JOBS.md). Launch matters are on the [status page](../status/LAUNCH_STATUS.md).

**Not listed here on purpose:** anything about security that is still open. That goes to the owner directly, never into a public file.

## Not proven yet

| No. | What | How we know | What it means |
|---|---|---|---|
| K-01 | No real member of staff has been watched using the simple pages, and nobody has tried them with a screen reader | PIM audit EA-002, EA-006, EA-015 | "Easy" is measured in presses, not seen in people |
| K-02 | No load test. The system has never been given many orders at once | Audit of 19 Dec; no test found in the repositories | We do not know the limit |
| K-03 | Medusa's newer parts (order changes after the draft, daily comparison, promised day) were tried with stand-ins | Work record of the change; [Bridge 67](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/67), [Bridge 68](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/68) | Expect surprises of the kind in L-11 |
| K-04 | **Both apps' suites did not run by themselves on a built image after 21 December.** `integration.yml` waited for "Suite image", which `auto-merge.yml` started with GitHub's own token, and such a run starts nothing after it. `auto-merge.yml` now starts it directly. Close this line once it has been seen to start for a new image | Workflow runs, read 23 Dec: last one 50883844715; 16 images since | Each app's own CI still runs. The two together, in the image that ships, are checked only by the rehearsal. The launch image was given its run by hand on 23 Dec (51467828596) |
| K-05 | A growing number of switches that are off, with no single list of who turns each on, when and after which check | `PIM Settings`, `Bridge Store Connection` and the module settings | Finished work can stay unused, or be turned on without its check |
| K-06 | Photo reading, AI suggestions and voice notes were tested with a stand-in for the provider | Work records; PIM audit EA-021 | Quality and cost on real goods are unknown |
| K-07 | One PIM test failed once in CI and passed when repeated (`test_simple_pages`). The cause was not found | Work record, 23 Dec | If it fails again, look for the cause before running it again |

## Built, but no customer sees it yet

| No. | What | Waits for |
|---|---|---|
| K-08 | Storefronts do not read `cetech_media_by_channel`, `cetech_variant_pictures` or `cetech_local_texts` from Medusa | The storefront teams. The fields are described in the Bridge's [PICTURE_STORE.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/PICTURE_STORE.md) and [MEDUSA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/MEDUSA.md) |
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
| K-17 | A Medusa pack of several units is left out until [Bridge 80](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/80) is tried on staging | The pull request, a draft on purpose | After the launch |
| K-18 | Two stock places for one product can split an order | One staging order, 23 Dec. The likely cause is known, not confirmed; [Bridge 80](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/80) | After the launch |
| K-19 | A changed detail field sends every product again | L-16 | Count before each release |
| K-20 | Two documents still called the app repositories private; they are public on purpose since 22 Dec | [ADR-0007](../adr/0007-ownership-on-github-free.md) and earlier text | ARCHITECTURE.md corrected with this review; branch protection can now be looked at again (R-12) |

## Closed since the last review

First review: nothing yet.
