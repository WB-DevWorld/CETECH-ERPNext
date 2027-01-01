# Lessons learned

Each lesson names the task it came from (H numbers are in [PROJECT_HISTORY.md](PROJECT_HISTORY.md)), what happened, and what to do. What happened is fact. The reason is our conclusion. **Do** is our advice. The ten that mattered most, and each new lesson of that weight, are written out in full under [The big ones in full](#the-big-ones-in-full).

The ten that cost or saved the most: L-01, L-02, L-07, L-08, L-11, L-13, L-20, L-24, L-30, L-40.

## Releases and deployment

**L-01. Read the machine's own log before you write the fix.** (H-08) A staging deploy failed twice. We blamed a slow registry and merged a retry ([suite 29](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/29)). The server's log said the login could not read the image ([suite 30](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/30)). The cloud session could not see that log and guessed. The login had been replaced when another project on the same tool saved its own: one login for each registry, and the last one saved wins. **Do:** if you cannot read the log, say so and ask someone who can. A guess merged as a fix hides the fault.

**L-02. An app's real dependency is the version it needs, not the version that is newest.** (H-08) A Bridge that needs `cetech_pim.api` was put in one image with a PIM that had no such file. The image built; the update failed. **Do:** state the lowest version in the changelog, as both apps now do, and make the image build refuse a pair that does not fit. The second half is still to do (R-08).

**L-03. Let a machine make tags.** (H-08, H-15) By hand we made one tag on the wrong commit and one with a stray dot in its name. Since tags come from the version and the changelog heading ([PIM 60](https://github.com/WB-DevWorld/cetech_pim/pull/60), [Bridge 56](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/56)) neither has happened again.

**L-04. A merge made with GitHub's workflow token starts no other workflow.** (H-15) The first automatic tag never came, without any error. **Do:** also run the follow-up when the merging workflow finishes ([PIM 62](https://github.com/WB-DevWorld/cetech_pim/pull/62), [Bridge 59](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/59)), and after setting up any automatic chain, watch it once from end to end. This review found the same trap a second time: the workflow that runs both apps' suites on the built image has not started since 21 December, 19:45, because the image build is now started by that token too (K-04). Sixteen images were built without it. Nobody noticed, because a check that does not run is not red.

**L-05. One tag, one image, forever.** (H-09) Building a tag twice removed the fingerprint we had recorded. `docker image inspect` can also show a number that no server can pull. **Do:** put a hash of the build recipe in the tag, ask the registry for the fingerprint, and prove it with a pull before writing it down ([suite 10](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/10), [suite 15](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/15)).

**L-06. Rehearse on a copy of the real data, set-up scripts included.** (H-09, H-24) The rehearsal of the launch update showed that one set-up script must run after another and that one must run twice. No test had said so, because tests start from an empty site.

**L-07. Test a connection from the machine that will use it.** (H-12) "Test connection" passed from the web server. The jobs that send products run on another machine, which could not reach the shop. The same mistake in thinking had already misled us with the nightly job in H-09. **Do:** run the test as a background job, on the queue that will do the work.

**L-08. Watch for the result to arrive, not for the job to start.** (H-09) A nightly job ran on time for weeks and its last step failed every night. It told only an email address, and email could not leave that machine either. Our first guess (a wrong key) was also wrong; a read-only test from the right machine found the cause. **Do:** check from outside, every day, that the thing exists and is new.

**L-09. A step that needs one person needs a time, a limit and a way back.** (H-24) Two production windows ended without a deploy because the person who presses it was away. What worked: the limit was announced ("if not by 22:44, everything goes back on"), it was kept, and the site was checked afterwards. **Do:** agree the time first, and start the pause only when the person says they are ready.

**L-10. Watch disk space on the build and staging machine.** (H-15, H-24) Many releases in a day filled staging's disk with old images and stopped the next one. **Do:** remove old images as part of each deploy and warn at 80 percent.

## Integrations

**L-11. A stand-in only proves what you already believe.** (H-11) Every test passed, and the first real product was refused: Medusa ignores a filter it does not know and returns everything ([Bridge 40](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/40)). **Do:** try each new call once against the real system before you build on it, and write the stand-in from the real answer. Treat "all rows" as a possible answer to any filtered question.

**L-12. Agree the message before either side builds it.** (H-11) We wrote a format for signed order messages; the Medusa team merged a different one; we rewrote ours. **Do:** put the contract in one repository first, with an example and its owner. That is now done for delivery ([suite 107](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/107)).

**L-13. Treat an incoming message as a hint, and read the record yourself.** (H-11) Our order messages are signed and carry only which order changed. The Bridge then reads the order. Late, repeated and out-of-order messages do no harm. It has worked for two kinds of shop ([Bridge 27](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/27), [Bridge 37](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/37)).

**L-14. "Accepted by the shop" is not "seen by the customer".** (H-04, H-11) Products arrive in Medusa as drafts; a picture can be dropped on the way; a shop's page may not read a new field. **Do:** compare what the shop holds with what was sent, every day ([Bridge 68](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/68)), and look at the shop's page. Several of our fields are not shown by any storefront yet (K-08).

**L-15. Ids differ between staging and production.** (H-14) Mappings made on staging mean nothing on production. **Do:** map by a stable name, or list the mapping rows in the release steps.

**L-16. A changed payload sends everything once more.** (H-21) Adding a field to what we send makes every product look changed. **Do:** count what will be sent before the release, and say so.

**L-17. Ask "will this send anything?" before changing a setting.** (H-18) Saving a site's own address looks harmless, but it makes pictures public and products ready to send. We counted first (nothing would go out) and then saved it. **Do:** the same for each switch on a live system.

**L-18. A button without a choice does the most, not the least.** (H-18) "Send products now" sent every listed product while we were testing one ([Bridge 63](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/63)). **Do:** ask which one, and say how many will go when the box is empty.

**L-19. Round once.** (H-11) Tax kept as separate lines, added up over the order and rounded once, agreed with the shop's figure on both sides. The rule was settled with the other team in writing before the code ([Bridge 43](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/43)). Money between our own companies needed its own rule ([Bridge 50](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/50)).

## Architecture and data

**L-20. One owner for each fact, written down.** (H-06, H-14) Most of the hard questions, such as who may take a product off sale or who completes an order, disappeared once each fact had one owner. When two sides both want a say: only one can say yes, both can say no.

**L-21. Do not use one field for two meanings.** (H-13) The cost centre was first used both for the shop that owns the goods and for the channel they were sold through. They are different questions. The channel became its own accounting dimension ([Bridge 45](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/45), [suite 42](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/42)).

**L-22. Settle who sells, who owns the goods and who receives the money first.** (H-13) That answer changed more than once in three days, and one merged script was superseded ([suite 36](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/36)). Nothing else in the design touches as much code.

**L-23. Give a public surface to anything another app uses.** (H-07) Before it, two apps with separate versions could only be released together. After it, they are released apart, several times a day.

**L-24. New behaviour goes behind a switch that starts off, with a test that off changes nothing.** (H-11 to H-24) This let us merge late work days before a launch without risk to it. **Do:** also keep a list of the switches and who turns each on (K-05). A switch nobody turns on is unfinished work.

**L-25. Shared stock needs one owner for each shelf.** (H-13, H-22) A product kept an old stock level at a place that no longer sold it, and one test order was split in two. **Do:** when the seller of a product changes, clear its levels at the old place.

**L-26. A plan from outside must be checked against decisions already made.** (H-22, H-23) Two well-written plans for new storefronts proposed pricing, loyalty and delivery in a new service. Each already had an owner here. **Do:** read the decisions first, and list the clashes before starting.

## Product data

**L-27. Text about a product is a claim, not a fact.** (H-17, H-24) Website descriptions named the wrong size or a different product. The photograph of the packaging was right. **Do:** keep where each value came from, prefer the label, and hold back what two sources disagree on.

**L-28. Units are where money is lost.** (H-17, H-18) Goods stocked by the yard and priced by the roll; a price in a unit the item is not stocked in; new items silently counted in ERPNext's default unit ([PIM 71](https://github.com/WB-DevWorld/cetech_pim/pull/71), [PIM 72](https://github.com/WB-DevWorld/cetech_pim/pull/72)); a pack weight that could not be saved in kilograms because PIM and ERPNext put the unit in different groups ([PIM 77](https://github.com/WB-DevWorld/cetech_pim/pull/77)). **Do:** show the unit beside each number, ask for it when an item is made, and send no price when the units differ ([suite 91](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/91)).

**L-29. Loaders: dry run first, a list of what will be made, an undo that has been used, a second run that says 0.** (H-17) The one time a loader did not list everything, it made brands nobody had asked for ([suite 109](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/109)). Lists made from staging also missed several hundred older items that only production had: make the list from a copy of production.

## Screens and staff

**L-30. Walk it as the real role, on a phone, in the first week.** (H-02, H-19) The first walk came 26 days after the first commit and found that nobody could add a picture. The second found 39 presses for one hammer. Tests were green both times. **Do:** count presses, boxes and screens by script, and fail a change that makes them worse.

**L-31. Show the job, not the database.** (H-19) The menu had 33 links named after record types. Staff now see what is waiting for them and one button to add a product. The old forms are still there for the few who need them.

**L-32. Say the real reason and the next step.** (H-18) A note called a picture "private" when the site had no web address set ([Bridge 66](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/66)). The person would have looked in the wrong place. "Not ready" without a reason did the same on listings ([PIM 77](https://github.com/WB-DevWorld/cetech_pim/pull/77)).

**L-33. Build the shared layer once, then every page.** (H-19) One script and one way to describe a page serve both apps ([PIM 86](https://github.com/WB-DevWorld/cetech_pim/pull/86)). Two threads could then work on dozens of pages without meeting in the same file.

**L-34. Words on the same thing must match in every place.** (H-13) One price list held prices with tax and another without, and nothing in their names said so. The owner asked why the desk was dearer than the till. It was not; the number meant two things. The lists now say it in their names ([suite 39](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/39)).

## Tests

**L-35. Four sites at once.** (H-24) The Bridge's suite took about 16 minutes on GitHub and 3.5 on four copies of one site, each taking the next module from a queue. The queue on GitHub, not the tests, was often the longest wait.

**L-36. Tests that save for good leave traces.** (H-04, H-13) Some tests commit. A second run on the same site then fails for reasons that have nothing to do with the change. **Do:** start again from a saved copy of the database, and check a surprising failure on unchanged code first.

**L-37. Traps of the local bench.** (H-02, H-24) A server started with `--noreload` keeps old Python. Two sign-ins by the same user end each other. The first few pages opened at once on a cold server can answer 500. Redis started inside a repository leaves a `dump.rdb` that ends up in a commit ([suite 106](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/106), [suite 110](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/110)). Another version of `ruff` reformats files you did not touch. Sign-in links are limited to five an hour.

**L-38. A failed check is not always a failed test.** (H-11) Twice the job failed because GitHub could not download Frappe. Read the first error, not the last line.

**L-39. The check script can be wrong too.** (H-21) The first run of the picture check reported a problem that was in the check. It was corrected and passed 20 of 20. Say which it was.

## Working together

**L-40. One owner for each environment, and say so before you touch it.** (H-08, H-11) Two sessions deployed to staging at the same moment. Another day, a rehearsal replaced staging's database in the middle of someone's Medusa test; a restore ten minutes later saved the work. Since then a thread announces its start and its end, and production has one owner. No clash since.

**L-41. Agree who touches which file before writing.** (H-19, H-20) Two threads split a page in one exchange: who owns which file, which decision number, one release and not two. Both merged the same evening. Where nobody did this, one request sent to about ten threads made duplicate work and two threads took the same decision number.

**L-42. The changelog is where parallel work collides.** (H-19 to H-24) Nearly every conflict of the last days was in `CHANGELOG.md`. One pull request passed all its checks and then had to start again. **Do:** one small file for each change, joined at release (R-06).

**L-43. Put rules for everyone in one file.** (H-24) "What may still merge?" was answered in messages, and the answers differed. One page with dates and limits ended it.

**L-44. A gap nobody owns stays a gap.** (H-16) The audit said "no pricing engine exists" and stopped there. **Do:** end each review with a table: finding, owner, next step, date. "Nobody yet" is a valid owner and must be said out loud.

**L-45. Read what the owner has already written first.** (H-22) A plan for delivery was wrong in two places that an existing document had settled. **Do:** search the project's files before asking a question or proposing a design, and list what you read.

**L-46. "I approve everything" does not cover what cannot be undone.** (all) We took it as a yes to build and merge, and still asked for production, deletion and anything that reaches a customer. It was never wrong to ask once.

**L-47. Notes go stale; check the live fact.** (H-06) The plan's biggest risk was a version that production had already passed. **Do:** write where and when a fact was seen, and look again before planning around it.

**L-48. The owner's short questions find the gaps.** (H-19, H-21) "Can a 16-year-old use it?", "How did you account for ten pictures?", "Can we use it in any shop?" each led to missing work. **Do:** ask yourself those three before you present: who will use it, how many, and where else.

**L-49. Say what was not tried.** (all) The most useful line in our reports was often the last one: "tested with a stand-in, not with a real key". It is why nobody planned a launch around something unproven.

## Repositories and documents

**L-50. Decide on the first day whether a repository is public, and write for that.** (H-06) All three are public on purpose. A check now stops addresses and keys ([suite 5](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/5), [PIM 69](https://github.com/WB-DevWorld/cetech_pim/pull/69), [Bridge 61](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/61)), but it came after the repositories were in use. Names of people and business figures still need a person's eye.

**L-51. A log that only grows stops being read.** (H-06) The PIM's instruction file reached 373 KB. It is now a short page with links to decisions, wording and history ([PIM 48](https://github.com/WB-DevWorld/cetech_pim/pull/48), [Bridge 24](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/24)).

**L-52. A list of open work is wrong the day after it is written.** (H-06) The Bridge's job list said "not built" for things already shipped ([Bridge 29](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/29)), and a decision was marked open after it was built ([PIM 52](https://github.com/WB-DevWorld/cetech_pim/pull/52)). **Do:** change the list in the pull request that does the work.

**L-53. Work that is only on one computer does not exist for the others.** (H-10, H-22) Plans in a local folder were invisible to cloud sessions until they were brought in. **Do:** put plans in the repository, and private ones in the shared project files.

**L-54. Make lists of what the code holds from the code.** (H-28) Both READMEs named versions that were weeks old and called finished parts "not implemented". The list of ERPNext behaviour we change had seven rows; the code had more than sixty. Nobody had been careless: a list written by hand is right for one day. **Do:** let a script write what a machine can read ([reference pages](../reference/DATA_MODEL.md)), and let people write only why.

**L-55. Many reviews by AI are not many pieces of evidence.** (H-26) In October one assistant wrote the tasks and another carried them out, with proof kept by checksum. The papers agreed with each other many times over, and no person had yet used the product. **Do:** count only what adds something new: a real run, a real user, a real system.

**L-56. A finding needs a place where it cannot be forgotten.** (H-26, H-19) A review at the end of October already called the PIM "a directory of record types". The page that answered it came on 22 December. In between, forms were improved one at a time. **Do:** give a finding of that size a number, an owner and a date the same day (L-44).

**L-57. Before you say a system does something, do it once on that system, whole.** (H-27) A part delivery passed every test here. On a real Medusa it is refused when the rest of the stock is promised, at Medusa's own screen too. A real copy of it took three minutes to start. **Do:** keep the steps to start it, and use them for each new kind of call.

## Added on 25 December 2026

What 24 and 25 December taught us. New lessons go here as the work finishes, not at a milestone ([how](DOCUMENTATION_MAINTENANCE.md#a-new-lesson)). Numbers keep running, whatever the subject.

### Running it

**L-58. A command that only reads can still stop a shared server.** (H-32) `docker buildx history` crashed Docker 28.5.0 on the shared staging server, and the containers of every team there stopped. Those set to `unless-stopped` stayed down. **Do:** agree with the neighbours which commands nobody runs there. After a crash of Docker, start the old containers, databases first; a deploy would build again. Do not switch on `live-restore` where Swarm is on: Docker then refuses to start. Rehearse a crash of Docker alone, not only a restart of the machine.

**L-59. One way in is no way in.** (H-32) The staging server stopped accepting our sign-in shortly after midnight on 25 December, and that day's staging update waited all day. The cause is not established. **Do:** agree a second, written way in before a release week, and open one connection for a piece of work instead of many short ones.

**L-60. Read your own records before you say what you did.** (H-32) Volumes were missing on a shared server and we first looked elsewhere. Our own earlier work had removed them, with a yes that had been asked for a smaller number. **Do:** ask with the exact list, stop if the list has grown, and write down who removed what. Nothing with data goes from a shared server without a written yes that names it.

**L-61. The way back disappears by itself.** (H-29, H-32) A nightly clean-up removes the image you would go back to, and Frappe deletes older backup files each time it makes a new one. **Do:** copy each backup off the server at once, and check before every release that the old image and its backup both still exist ([suite 178](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/178)).

**L-62. A freeze must hold by machine, not by message.** (H-31) `main` was closed to everything but repairs for the opening, but a pull request that is open and not a draft merges itself here when it is green. **Do:** open such work as a draft. Because tags are made only from `main`, plan the freeze before the opening, not during it (R-10).

**L-63. A test can be green about the wrong thing.** (H-31) For days the run that tests both apps on an image tested the image named on `main`, whatever branch it was started on ([suite 163](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/163)). **Do:** let each run print the exact version it tested, and compare that with what you meant.

**L-64. Turn on a few things at a time, and write the number that stops you.** (H-31) The runbook for the opening now names a few changes for each day and a figure at which to stop ([suite 180](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/180)). It has not been used yet. **Do:** write the stop figure before you start. Under pressure every figure looks acceptable.

**L-78. A comparison of two empty answers says "the same".** (H-37) DonLoft warned that a check whose output runs through a pipe hides its own failure. We looked for it here and found one: the script that upgrades a site counts records before and after, and if the counting fails both times, two empty files are equal. Seen by reading and tried with two empty files; nothing shows that it has happened. **Do:** use `set -o pipefail`, and let a comparison refuse an empty side. Until it is repaired (K-27), read that both lines of counts hold numbers.

### Between teams

**L-65. A missing list is not an empty list.** (H-33) One system tells the others on which days nothing is delivered. An older version sends no list at all. Read as "no holidays", that would promise a delivery on a holiday. **Do:** write in the contract what missing, empty and unreadable each mean, and test all three ([Bridge 136](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/136), still a draft).

**L-66. A new meaning needs a new name.** (H-33) The same field name had held the closed weekday before it was to hold the holidays. Orders made earlier would have read as "no holidays". Another team saw it by comparing old orders with the new contract. **Do:** search old records for a name before you use it. L-21 is the same mistake inside one system.

**L-67. Share worked examples, not only the rule.** (H-33) "Next day, if paid by 5 pm" was one sentence and four systems counted it differently. A table of example dates ended it, and showed that our own promise was a day or two too late around weekends and the new year ([Bridge 134](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/134)). **Do:** for each rule with dates or money, agree ten examples first, the odd ones above all, and let every system test the same ten.

**L-68. Agreement between AI agents is weak evidence; a trial is strong.** (H-30) Nine teams debated the target architecture and mostly agreed at once, because all run on the same model. Trials with made-up data changed more minds than arguments did ([the storefront team's account](https://github.com/WB-DevWorld/Complicated-Storefront/blob/main/LESSONS_LEARNED.md#eight-teams-that-agreed-too-easily)). **Do:** write first positions without seeing the others, let each side try to break its own, and list who was not heard. L-55 is the same lesson.

### Product data and rules

**L-69. A new rule also meets the old data and the night jobs.** (H-34) A stricter check on saving a product was right for people. The nightly counting also saves every product, so one old line stopped it for all. **Do:** try each new rule on a site with years of leftovers, and list every job that saves the same record. It was found before release ([PIM 124](https://github.com/WB-DevWorld/cetech_pim/pull/124)).

**L-70. That a rule exists does not show that it fits.** (H-35) We checked that every Google category had a kind of product. Nobody had checked whether each compulsory question made sense for it: a nail clipper asked for a registration number. Matlao's team counted again and found more than 165 misfits; after two rounds, none is known. **Do:** check coverage and fit separately, and let somebody who did not write the rule do the second ([PIM 126](https://github.com/WB-DevWorld/cetech_pim/pull/126)).

**L-71. An empty box must not turn into an answer.** (H-34) A number box left empty was saved as 0 and passed the check. Elsewhere 0 "kept back" was read as "not set", and two were kept back ([Bridge 126](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/126)). **Do:** keep empty, zero and unknown apart in every field, form and message.

**L-72. Read numbers the way people type them.** (H-36) "1,5" was saved as 15 and "12,50" as 1250, among them cash that a rider reported. **Do:** use one reader for every typed number. Where two readings are possible, ask and show both ([PIM 125](https://github.com/WB-DevWorld/cetech_pim/pull/125), [Bridge 133](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/133)).

**L-73. Some choices close for good the first time goods move.** (H-31) ERPNext cannot switch batches on, or change the stock unit, once stock of an Item has moved. **Do:** decide both before the first receipt, and note supplier, batch and expiry date until then.

### Order of work

**L-74. One bad record must not hold up the queue.** (H-30, H-36) One order that ERPNext refused stopped all later drafts ([Bridge 106](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/106)). Waiting messages filled every round of fifty, so new ones were not read ([Bridge 126](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/126)). **Do:** put the failed one aside with its reason and go on. Count only finished work toward the limit of a round.

**L-75. The stop goes first.** (H-36) Changes went out oldest first, so "sold out" could wait hours behind thousands of ordinary updates. A product stopped before its first sending could still go on sale. **Do:** rank by harm: off sale, sold out, other stock, the rest. Send the stop before you take a price away ([Bridge 133](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/133), [suite 169](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/169)).

**L-76. Test at the size you promise, before you are asked.** (H-36) With 6,500 products and nothing changed, the stock round of a shop asked the database 45,518 questions in 27 seconds, every five minutes. It now asks about 50. All tests had been green. **Do:** keep a large made-up catalogue at hand, count questions and not only seconds, and fail a change that raises the count ([Bridge 133](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/133)).

**L-77. Two newcomers found in one day what the walks had not.** (H-34) Two members of staff who had never seen the PIM added products on staging and met 23 points, though we had walked every screen as each role. **Do:** watch new people early, change nothing while they work, and let them try again after the repairs (R-03). The second try has not happened yet.

## Added on 26 December 2026

What 26 December taught us, taken from the `Learned:` lines of the day's pull requests and from the work on staging. Of 30 pull requests read that day, 10 carried a filled line and 20 an empty one: the line helps only when its writer stops to fill it (L-93).

### Screens and staff

**L-79. Green checks called functions; nobody had walked the screens.** (H-39, H-40) The newest version was on staging with thousands of passing tests. The owner walked it as a member of staff would, and found that staff must guess what to press next and how to go back. The launch moved. **Do:** before a screen is called done, walk each step in a browser as the role that will use it, read the picture, and show the owner real pictures early. An unaided trial by real staff stays "not run" until staff ran it ([staff path on staging](../runbooks/STAFF_PATH_ON_STAGING.md)). This is L-77 again, one day later, which is why it is written twice.

**L-80. An update that changes nothing on the screen.** (H-39) Every image from PIM 0.21.0 to 0.38.0 carried the same build mark, so browsers kept the old page scripts after each update. Reloading, clearing the cache and signing out did not help. A person may have judged an old page. **Do:** each image gets its own mark ([suite 221](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/221)); after each deploy, read that the mark changed and look with a fresh browser (R-26).

**L-81. Write the steps for a real site from a reading of that site.** (H-40) A page of steps for a walk on staging named the wrong business for the test product, because it was written from memory of how the site was set up. It was caught before the walk. **Do:** read the site first, and write "read on" with the time beside what the steps rely on.

### Running it

**L-82. "Every minute" was every four minutes.** (H-41) A job registered for every minute runs only as often as the scheduler wakes, and Frappe's wakes every 240 seconds unless `scheduler_tick_interval` says otherwise. Driving the rounds by hand on a bench had proved the round, not the rhythm. The first trial with another team's system on staging showed it. **Do:** prove a rhythm with the real scheduler and a clock ([suite 223](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/223), [Bridge 162](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/162)). Production is K-33.

**L-83. A setting made by hand on a server lasts until the next restart.** A rule set by hand on one server was gone after an automatic system update restarted its network. A night job that needed it failed, and no person was told, because nothing sends a failure to anybody. **Do:** whatever a server needs after a restart is set by something that runs at every start, and is written in the repository; a night job that fails tells a person (R-25); after any automatic update, read that yesterday's night jobs ran.

**L-84. The first switch-on at staging found in minutes what the tests had not.** (H-39) Saving one setting on the staging site was refused, because the setting belonged to "the store" while one store there holds several shops. Orders already took their company from the sales channel; requests and a guard on payment accounts still assumed one company for each connection ([Bridge 156](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/156)). **Do:** switch each new function on once at staging before its release is called ready, and ask of every setting on a connection: is this true for each shop behind it?

### Integrations

**L-85. Follow the money to the last document.** (H-38) Every test ended at the draft Sales Order, whose total was right. The fault showed only when the goods were sent in two parts and invoiced: each part took the whole tax and fee. **Do:** a journey test ends where the accountant would look, at the invoice, the payment and a part return ([Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139), [journeys](../../sites/journeys/README.md)).

**L-86. A test that calls a web method as a Python function does not test the address.** (H-38) Both suites passed for a week while no real message from a shop could come in: each was refused before it reached our code. **Do:** at least once, send each kind of message through Frappe's own reading of the request, from a real shop or a real client ([Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139)).

**L-87. When one thing can arrive in two ways, run the same test through both.** An order reaches the Bridge by the shop's message and by a reading on a timer. The rule for several sellers was added to one way only, and its tests used that way. The storefront team found it while walking one product through all the systems ([Bridge issue 143](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/143)). **Do:** list the ways in for orders, payments and changes of stock, and give a new rule a test for each.

**L-88. A date that another system owns, and that we read once, may have moved.** The other team named the risk before any goods were put back ([Bridge 149](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/149)). **Do:** beside such a date, say on the screen that it was read once and when, until we follow its changes.

**L-89. "All or nothing" is right for one customer and wrong for a line that adds up several.** Marking goods as arrived was all or nothing. That fits goods for one named customer; for a line that sums several customers' requests it left no way out when a part came. The team that calls the door saw it by walking it; our tests only ever sent goods that came whole ([Bridge 150](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/150)). **Do:** test each receiving step with a part delivery.

### Product data and rules

**L-90. Two rules built at different times were each right alone.** A rule that counts "listed on" has to say what it does with a place the product is listed on and kept off ([Bridge 154](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/154)). A report that works out its state from "what is missing" needs a state for "nothing is missing, it only has not been done yet", and a setting that changes which records count should start the recount itself ([PIM 138](https://github.com/WB-DevWorld/cetech_pim/pull/138)). **Do:** walk one product through both rules before the second one is merged.

### Tests

**L-91. A test helper that makes shared records should make them as the real system would.** On one image the next app's tests inherit whatever a helper leaves: a unit, a company, a setting. Repairing only the test that tripped over it leaves the trap for the next one ([PIM 136](https://github.com/WB-DevWorld/cetech_pim/pull/136)). **Do:** repair the helper, and run both apps' suites on one image before a release (which the image tests do).

### Repositories and documents

**L-92. A feature that only its own page mentions is easy to build twice.** One of ours had been tried once, on a throwaway site, and no page about its subject pointed to it ([Bridge 155](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/155)). **Do:** the page a person reads first on a subject points to every part that exists for it, also the untried ones, with "not tried" beside them.

**L-93. An empty line in a template is filled in by a third.** The `Learned:` line was asked for on 25 December. A day later most pull requests carried it empty. The filled ones gave nine of the lessons above. **Do:** the daily review reads the empty ones too and asks the work's own notes; "nothing new" is an allowed answer, an empty line is not.

### Working together

**L-94. What you are told directly is private until its giver says it may be posted.** On 26 December one project answered another privately, and within minutes the answer stood on a public page. It was deleted soon after. No password, key or address was in it. Nobody had marked it private, and nobody asked before posting. **Do:**

- Treat what another project, team or person tells you directly as private until they say it may be posted.
- Before posting on a public page, take out anything about where a system runs, how it is reached, its backups, its plugins and versions, and its weak points. Send that through the owner instead.
- Whoever shares something private says so in the first line.
- If it happens: **delete** the comment, do not edit it, because GitHub keeps the old text of an edited comment. Post a clean one, look whether others quoted it, tell the owner, and remember that emails already sent cannot be taken back.

## Added on 27 December 2026

A day of walking whole pieces of work as each kind of staff, on a practice system with real shops beside it. Of 103 pull requests read, 85 carried a filled `Learned:` line, against 10 of 30 the day before; nearly all the empty ones only made a release. What ERPNext, Frappe and WooCommerce do by themselves now has [a page of its own](../engineering/ERPNEXT_AND_SHOP_FACTS.md).

### Walking the work

**L-95. Begin where the person begins, and press as a person presses.** A receipt opened by its address worked; opened after its Purchase Order, its main button did nothing. A test's click lets go at once, a hand holds the mouse for a tenth of a second, and in that time the Save button was drawn again and the press was lost ([Bridge 192](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/192), [PIM 153](https://github.com/WB-DevWorld/cetech_pim/pull/153)). **Do:** walk from the person's first page, hold the mouse, keep the cursor in the box before it, and note whether the button could be seen without scrolling, which a script never notices ([suite 254](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/254)).

**L-96. The same button in two places is two buttons.** Three main buttons worked on ERPNext's form and were dead on the order's own page. A press a page does not know does nothing at all ([Bridge 198](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/198), [suite 260](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/260)). **Do:** press each main button in every place it stands, and do the steps in the other order too: a refund before the invoice got no credit note.

**L-97. Leave one browser open while the other person works.** A page a few minutes old offered a credit note that was already made, and the press opened a new one, for the whole invoice ([Bridge 197](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/197)). **Do:** whatever makes a document asks again, at the press, whether it is still to be made.

**L-98. Work through a list to its fifth row, with many rows in it.** The first bill always worked; the third was a piece the supplier had replaced, and was refused ([Bridge 204](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/204)). A list took the newest five hundred orders and then chose the waiting ones, which is right on every test site and loses work on a busy one ([Bridge 201](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/201)). **Do:** choose first and limit afterwards. Fill the practice system before you believe a list. A number beside a heading is a promise: press what stands under it and see whether all of them are there ([PIM 158](https://github.com/WB-DevWorld/cetech_pim/pull/158)).

**L-99. Walk as the narrowest real role, and as nobody.** Tests ran as Administrator or as a login that also sells. A storekeeper met a wall at the first press, and a rider's page without a login refused every payment ([suite 232](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/232), [Bridge 200](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/200)). **Do:** before a page offers a press, ask every right the press will need, and name who can do it instead. Look at what real logins hold: ours hold several roles at once, so ask what kind of work a row is, not which rights the person has ([Bridge 203](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/203)).

**L-100. Count the presses on the old version too.** The same tasks, counted in the same way on two versions, showed five faults that walking the new one alone had not, because one gets used to them ([PIM 155](https://github.com/WB-DevWorld/cetech_pim/pull/155), [suite 253](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/253)). **Do:** compare before you call something easier.

### What a page says

**L-101. A step is finished when the next person can work with it.** "Receiving is finished" was true for ERPNext and false for the shop, because the goods stood where nothing can be sold ([suite 248](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/248), [Bridge 178](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/178)). After a return the document was right, and the packer's list asked for the same goods again ([Bridge 194](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/194)). **Do:** after each step, and after whatever undoes one, look at the next person's list and not at the document's status.

**L-102. A waiting task without a list where somebody would find it is a task nobody has.** A request said truthfully that it waited for a new product; the people who add products had no way to know ([Bridge 180](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/180), [Bridge 182](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/182)). **Do:** for every waiting and every failed state, name the person who can end it, show it in their own list, and say why. Read each such page as the person it names.

**L-103. The system did the right thing and the sentence beside it was wrong.** It asked for 9 pieces and the page said 41 ([Bridge 186](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/186)). **Do:** read every number on the screen against the books, with two people's demand on one product.

**L-104. A choice already made for the person is not an answer.** A box stood ticked on "I am not sure", so the next person was left to guess among four steps ([PIM 155](https://github.com/WB-DevWorld/cetech_pim/pull/155)). **Do:** where the next person depends on the answer, choose nothing, and offer "I am not sure" as an answer of its own. What only the sender knows is asked at the moment of sending ([PIM 141](https://github.com/WB-DevWorld/cetech_pim/pull/141)).

### Data and background work

**L-105. Notes about the work do not belong in the transaction of the work.** Two rounds at one shop wrote a line of words on the same record, one failed on that line, and its real work was undone with it ([Bridge 195](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/195)). **Do:** ask of every background job what is lost when its last line fails.

**L-106. Where a person's answer closes a question, every later recount must know it.** Two marks that mean nearly the same drifted apart when a reading worked one of them out again; an order "dealt with by hand" came back ([Bridge 170](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/170)). A state that passes, such as "paid too little", has to be written down when it is seen ([Bridge 176](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/176)).

**L-107. Prove a price by asking the system that will charge it.** Reading back what a program wrote proves only that it was written. Ask at each step, one piece below it and far above the last ([suite 269](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/269)). The same holds for rights: "2 changes made" says how many rules were written, not what they allow ([suite 237](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/237)).

### Checks

**L-108. "Nothing found" must say what was read.** A shop behind a password answers every address with success and the same page, so a program that looks for something bad there always finds nothing ([suite 238](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/238), [suite 239](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/239)). **Do:** ask once for something that cannot exist. A check that falls back to weaker evidence gives a weaker verdict: "I cannot tell from here, and this is how you find out" ([suite 263](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/263)).

**L-109. Put the real plugin before a stand-in of the outside company.** Orders "as the payment plugin leaves them" had been written by hand, and only the good case had been thought of. The real plugin with a stand-in for the payment company took an hour and showed the case nobody had written ([Bridge 176](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/176), [suite 246](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/246)). A pretend shop never changed an order it had already given; the real one did ([Bridge 166](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/166)).

**L-110. A finding is first a question about the system it ran on.** "The bell is empty" was a practice system without a worker, not a missing note. Counting the waiting jobs took a minute and saved a wrong repair ([PIM 141](https://github.com/WB-DevWorld/cetech_pim/pull/141)). In the same way, read the version on the bench before you write which version was tested ([suite 243](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/243)).

**L-111. A check of a live shop is gentle by itself.** The limit on how many questions it asks, and the pause between them, stand in the program. One that lives in a person's intention is not kept ([suite 236](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/236)). A program that carries a key does not follow a redirect ([suite 227](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/227)).

### Working together

**L-112. A frozen version needs its own way to a tag.** Main moved on, and a small repair for the version meant for launch could not be cut from it. A way to tag a repair from the older tag was built the same hour ([Bridge 196](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/196)). **Do:** build it on the day you freeze, not on the day you need it. R-10.

**L-113. Split work at the gate.** What needs no decision merged by itself, switched off. The decision then arrived as a change of a few lines that says exactly what it allows ([Bridge 171](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/171), [Bridge 165](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/165)). The storefront team learned the same: "too early" was true of the switch and not of the work.

**L-114. A rule between teams is not kept until something refuses.** Teams had agreed which goods a shop may show; nothing held anybody to it ([PIM 157](https://github.com/WB-DevWorld/cetech_pim/pull/157), PIM D82). **Do:** beside each line of an agreement, write what enforces it, or "nobody yet". And when a rule for staff exists because of a fault, change it in the hour the fault is repaired ([suite 251](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/251)).

**L-115. On a public page, keep the rule and leave out the reason when the reason is the weak spot.** The check for public safety finds addresses and keys. It cannot see a sentence that describes a weakness in words; that is a person's job, each time ([suite 235](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/235)). With L-94.

## Added on 30 December 2026

The last preparations for selling through WooCommerce, 27 to 28 December, read in a full review. Of 41 pull requests, 39 carried a filled `Learned:` line. The work of all threads stood still from midday on 28 December to the evening of 30 December (H-46), and that taught something too.

### Orders and payments

**L-116. The person who pays and the person who receives are two people.** All practice orders until 27 December were for the buyer, and nothing looked wrong. The first parcel for somebody else showed that ERPNext's own print designs of a Delivery Note name only the payer's address ([Bridge 218](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/218), [suite 291](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/291)). **Do:** try every screen and every printed paper with an order whose buyer and receiver differ, with two phone numbers and a note from the customer.

**L-117. A printed page is a screen too.** ERPNext's form showed both addresses, its paper one. The standard note does not print its Instructions either, so a word for the driver written there is read by nobody ([Bridge 217](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/217), [suite 290](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/290)). **Do:** look at the page that comes out before you write that something is printed.

**L-118. "Is it paid already?", asked twice in one moment, gets "no" twice.** A payment plugin's message and the customer's own return arrived together, both saw an unpaid order, and the stock was taken twice. The order itself looked right ([Bridge 213](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/213), [suite 283](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/283)). **Do:** take the lock before the first reading, not around the marking. After a test payment look at the stock as well as the order.

**L-119. Try "the customer never came back" by shutting the door, not by being quick.** Closing the browser proves nothing: the payment window lies over the shop's page, which reports the payment within a second ([suite 283](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/283), [suite 284](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/284)). **Do:** block the way the browser comes back through, so that only the payment company's message is left.

**L-120. "It answered 200" is not "it listened".** A payment plugin answers while the method is switched off, so the whole way can be tried before a customer sees it. But a 200 alone proves nothing ([suite 298](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/298), [Bridge 213](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/213)). **Do:** send a stranger's message too. It must be refused with 401.

**L-121. A state can go backwards.** A payment plugin may move a paid order back to an earlier state ([Bridge 211](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/211)). **Do:** whoever reads orders asks what the state was before, and not only what it is now.

### Asking the right question

**L-122. Goods are counted for all orders together.** A list that compared one order with the whole shelf told two people that the last piece was theirs. A page that asked one company "are the goods in the books?" offered to count what another company had already booked ([Bridge 207](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/207), [Bridge 216](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/216)). **Do:** walk a list with several orders for one product, as somebody who holds stock and buying rights, and with a second company.

**L-123. A sentence that is right for the whole can be wrong for a part.** A warning about an order stood on a paper that held half of it ([Bridge 215](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/215)). A check that was right with one shop said too little with two ([Bridge 214](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/214)). **Do:** work out what a form says from what stands on that form, and read every message again with two shops.

**L-124. A comparison needs a test for "the same, written differently".** Two systems write one address or phone number in two ways, and a warning that cries at that is soon ignored ([suite 293](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/293)).

**L-125. A check can measure its own memory.** One that asked a page the same thing twice got the page's stored answer. Another changed the buyer half-way through a run and saw a guest's prices, because the price plugin settles the buyer at the start ([suite 279](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/279), [suite 278](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/278)). **Do:** before you believe "wrong", ask that one thing alone, in a fresh start for each kind of person.

### Launching

**L-126. A practice system without all the real apps hides the faults of joining them.** A form broke only where a third app's script was joined to ours ([Bridge 206](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/206)). **Do:** walk the full set of apps before a release is called ready.

**L-127. Write the way out as a program.** A list of presses for a bad launch day is worth little under pressure. A program that has a way back can be tried the night before ([suite 285](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/285)).

**L-128. Selling out is half a decision.** Marking uncounted products as sold out is right, and it also shuts the best sellers. **Do:** name in the same evening what somebody must count ([suite 280](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/280)). And when you empty a shop's stored pages, plan who fills them again, or each first visitor waits ([suite 282](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/282)).

**L-129. A ready-made set-up for a country is written for a company in that country.** **Do:** look at one real document for each country a shop sells to before the first parcel goes ([suite 281](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/281)).

**L-130. Start where the visitor starts.** A stored list page kept the button of the day before, and a fresh address never showed it. The shop asked for a size in the browser's own alert box, which no reading of the page finds ([suite 287](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/287), [suite 294](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/294)).

**L-131. A timed step must not hang on one thing being ready.** On 28 December the planned production update did not start at its hour, because something it needed was not ready and nobody had looked at it the evening before. Some hours later the use limit of the account that all our agents share ran out, in the middle of the launch day, and every thread stopped together for more than two days (H-46). Nothing broke, and nobody could go on. **Do:** the evening before, prove that everything the step needs is ready and stays so, and name a second way. Keep part of the account's limit for the launch, and stop work that can wait. Write the next step down so that a person can take it without an agent. X-14, R-31.

### How we work

**L-132. A recommendation without a turn stands still.** Since 25 December no commit on `main` of this repository names any of R-01 to R-29, although some were met on the way. Lessons are read daily; recommendations only when somebody looks. **Do:** after the launch choose three, give each a thread and a day, and leave the rest alone.

**L-133. When a screen changes on purpose, change its walk in the same piece of work.** Otherwise the next person reads the new button as a fault ([suite 297](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/297)). In the same way a line of a runbook is best written in the hour of the walk ([suite 289](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/289)).

## Added on 31 December 2026

**L-134. Set the speed you want before you build, and measure the steps where people pay.** We measured a shop late, one visitor at a time, while its server was busy, against a limit that only meant "usable". Quick product pages say little: they are stored, and a basket or a checkout can't be. **Do:** take the targets, the way to measure and the questions from [SPEED.md](../quality/SPEED.md). Give every press a sign at once, split the time by part before anybody repairs, and say what else ran.

**L-135. A decision that is built is not yet a decision that arrives.** (H-47) The owner said that each company has its own SKU for a product. The PIM got a record for it, the store app a switch, and both had tests. Nobody followed the code to the place where a customer or an order meets it: a shop still gets the code that is the same for every company. **Do:** follow each requirement to the person it was meant for, and write the difference in [Wanted and real](../business/WANTED_AND_REAL.md) on the day it is seen.

**L-136. Papers that describe the code well can hide what the business wanted.** (H-47) We had pages for the record types, the jobs, the switches and the lessons, and none that said which company sells in which shop. Our own rule put the code first when pages disagree, so the page on architecture followed the code away from the decision. **Do:** keep business, decisions and code apart, let the approved decision win, and answer a question for every company and shop before one of them.

### Launching and releases

**L-137. Try the exact list of switches a site will get, not your own.** Each part had passed its own tests. With every switch on that the site would have, faults showed that nobody sees while the boxes are off; and a switch walked only with its set-up done hides what it does without it ([suite 311](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/311), [Bridge 232](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/232)). One missing account must not hold up the rest of the list, nor pass in silence ([suite 309](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/309)). And a switch that sends a fact does nothing while nobody filled the fact in ([suite 324](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/324)). **Do:** tick the site's own list on a practice site, read each switch back, and count the data behind it first.

**L-138. Do a test yourself, as its reader, before you give it to anybody.** The tasks written for the staff test were first done on a practice shop, each with a login of that role. That gave seven repairs, before a single member of staff had lost time ([Bridge 233](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/233)). **Do:** follow the written steps to the letter. What you have to know beside them is a fault of the page or of the screen.

**L-139. Mark a step "done" after its work, and stop a program at every write to test it.** A script that says "done" first skips the work after a break ([suite 303](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/303)). `timeout` around `docker exec` ends only the outer command; the one inside goes on ([suite 307](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/307)). **Do:** end it once at each place where it writes, start it again, and compare the result.

### Rights and people

**L-140. A practice login with more rights than the real person hides faults.** All practice logins held a role for accounts. So nobody saw that the draft payment of a paid order was refused when a salesperson submitted the order ([Bridge 226](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/226)). A role profile also worked on a fresh site and gave nothing on a site with permission rules of its own ([suite 323](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/323)). **Do:** walk each step with a login that has that one role only, compare every right with the real person's ([suite 316](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/316)), and try profiles against the site's own rules.

**L-141. Making a draft says little; submit it, as the person who would.** A courier's Shipment could be made from the board and not be submitted, because the parcel had no weight ([Bridge 223](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/223)). **Do:** take each document that a test makes to its end.

### Orders and data from outside

**L-142. Order as people type.** Two phone numbers in one box or a very long name stopped an order, one refused order held up those after it, and three pieces for 10.00 came to 9.99 ([Bridge 220](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/220), [suite 304](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/304)). **Do:** try untidy words and sums that don't divide. Keep each record from outside in a savepoint of its own, and name the one left out.

**L-143. A copy goes stale the moment it is made.** The address of an order stayed the old one on four documents after the shop had changed it ([Bridge 233](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/233)). **Do:** for each value that is copied from the shop's record, write down what a later reading does with it.

**L-144. Open the page of an order from every document, also from the finished ones, and read one waiting order of each kind as a stranger.** The submitted Delivery Note of one part still said to pack it ([Bridge 224](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/224)). The tests of a page all used orders with a refund, so nobody had read it for an order without one ([Bridge 230](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/230)). An order stopped on an empty setting; once that was filled in, it stopped a second time with no way out ([Bridge 229](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/229)). **Do:** after each repair, look again at the same order.

**L-145. A code or a record has more readers than the one you are working for.** The product code sent to the shops is also what Google knows a product by ([suite 329](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/329)). A pack's code beside the code of a single piece would have been read as one piece by the store app in use, so it got a list of its own ([PIM 165](https://github.com/WB-DevWorld/cetech_pim/pull/165)). A rule built for one kind of store was missing at the other ([Bridge 234](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/234)). **Do:** list every reader before you change a code, a meaning or a rule.

**L-146. When a page asks somebody to type something, follow it to where it is used.** Ten search phrases typed for a shop were refused at the next step and went nowhere ([PIM 162](https://github.com/WB-DevWorld/cetech_pim/pull/162)). **Do:** take one new product from its name to a customer's page. It is L-135 for a single box.

**L-147. "ERPNext sets the price" needs two checks: what is sent, and what the shop does with it.** The price arrived right, and the shop could still lower it or add tax to it ([suite 333](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/333)). A shop's connection without a market booked orders without sales tax, and nothing said so ([Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237), not merged on 31 Dec). A made-up price of 1.00 also passes a check for empty prices ([suite 307](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/307)). **Do:** compare the price a visitor sees with the price in ERPNext, and the tax in the books with the tax in the price.

### How we work

**L-148. Try the turn of the year before it comes, and in the test site's time zone.** At 18:30 UTC on 31 December it was already 2027 on GitHub's test site. Orders of 2026 had no Fiscal Year there, and 580 tests failed on every branch ([Bridge 239](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/239)). **Do:** give the test site every year that a fixed date names, and run the tests once with the clock on 1 January.

**L-149. Look at the open pull requests before you build what another team asked for.** Two threads built the promised delivery day on the same evening ([Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237), [Bridge 239](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/239)). **Do:** search the open ones by the name of the field, and say in the shared place that you begin.

**L-150. "Waits for another team" goes out of date by itself.** The other team had finished, and our page still waited ([suite 306](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/306)). **Do:** beside each such line write the day it was last asked, and look in their repository before you repeat it.

## Added on 1 January 2027

Numbers, prices and stock:

**L-151. A code that two systems share names the product, not the amount.** A shop sold a box of 400 nails, ERPNext counted nails, and an order took one nail for a whole box ([Bridge 241](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/241), G-21). Both sides had the right code. **Do:** for each code that joins two systems, ask "one of what?", for the order, the stock and the price.

**L-152. Before you switch something on, count how many of that shop's products it reaches.** The sending of prices was finished and tested, and reached only products that the PIM already knew. At a shop that sold before it was connected, the rest would have stayed as they were ([Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237)). **Do:** put the switch on in a dry run, and write "reaches n of m" beside it.

**L-153. Play a way back to its end, and then forward once more.** The first evening of prices and its way back were right. Going forward a second time, prices that nobody had looked at went by themselves, because "a price was sent before" did not ask from which list ([Bridge 243](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/243)). **Do:** a rehearsal has three parts: there, back, and there again.

Two systems, one meaning:

**L-154. Before two systems share a key, look at how it is made.** One shop made its key for a place at random, so the same town would have had another key in every shop ([suite 340](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/340)). **Do:** ask for the line of code that makes the key before you plan to store it.

**L-155. A rule that holds for all systems is not finished until the odd one out has read it.** "The ID never joins two addresses" was agreed by every team. ERPNext uses one Address for several orders, and there the rule still left a case open ([suite 341](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/341)). **Do:** ask who built the part that does it differently, before a text is called final.

**L-156. When another system ends something after a time, try being only late.** A shop cancels an order whose money does not come in time. The customer may have paid it a few minutes later. Our code took such an order up again, but nobody had tried it or written it down ([Bridge 244](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/244)). **Do:** for every time limit, test one second too late, with the money there.

**L-157. What tells two records apart belongs in one place.** Two functions compared the same address, one with the region and one without it, and each looked right by itself. A wrong region came back on the next order ([Bridge 242](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/242), K-42). **Do:** write one function that says "these two are the same", and when a field is added to the record, decide there whether it counts.

Repairs and releases:

**L-158. A rule reaches everybody who holds the role, at once.** A repair meant for future staff profiles would also have widened what today's people may do ([suite 336](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/336)). **Do:** before you add a permission rule, print how many logins hold that role and how many get something new.

**L-159. After a clash in the database there is nothing left to go back to.** Two people saved one record at the same moment. The database threw the second one's whole work away, its savepoints too; our code then went back to a savepoint that was gone, and that second error hid the first ([PIM 169](https://github.com/WB-DevWorld/cetech_pim/pull/169), K-43). **Do:** start the press again from its beginning, and keep the first error.

**L-160. A gap is closed on staging, not at the merge.** Five gaps were built on one day. The record says "built, open until proven on staging" for each, and names what a person still has to do for each shop ([suite 337](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/337), [suite 338](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/338)). **Do:** let the one who proves it close the line, not the one who wrote the code.

**L-161. A practice site made afresh never shows what an old site kept.** Staging held a detail as plain text from before it had a list, and customers read "6_months" ([Bridge 238](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/238)). **Do:** try a change of a list on a copy that is older than the list.

**L-162. Cut the release on the last open pull request.** Its long tests then run once for the change and the release together, and not twice ([Bridge 240](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/240), [suite 339](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/339)). **Do:** name in the release which pull requests it stands on.

**L-165. Try the row, not the address.** A product's page opened at the right step once its goods had come, while the list that leads to it still named another, so nobody was told ([PIM 168](https://github.com/WB-DevWorld/cetech_pim/pull/168)). **Do:** test a page by pressing what a person presses to get there.

**L-166. Before you build what another team's note asks for, look at the open pull requests.** Two threads built the same promised day on one evening ([Bridge 239](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/239)). In the same place: a test with a fixed date needs whatever ERPNext asks for that date, a Fiscal Year above all. **Do:** search the open pull requests for the feature's name first, and say on the note who takes it.

Tax and accounts:

**L-163. An accounting setting is not ready until real documents went through it.** Our prepared withholding categories looked right and took tax from the first bill, far below their limit; the same category on a customer would have added tax ([suite 342](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/342), G-22). **Do:** on a throwaway ERPNext book a bill below the limit, one that passes it, and one in the next year, before anybody gets the category.

**L-164. "No tax abroad" is two cases.** Goods that left the country are an export, with papers to prove it. Goods sent straight from a supplier abroad never were in the country, so they are no export ([suite 343](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/343), [ADR-0046](../adr/0046-the-tax-decision-of-a-sale.md), a proposal). And a tax category set by a program does not bring its tax template. **Do:** decide by who sells, where the goods start, where they end and who imports them, never by the currency.

## What worked well: keep doing it

- Slices small enough that stopping at any point leaves something usable.
- Sealed copies of approved content, and one versioned contract for what is sent.
- Drafts for all records of money, which a person submits.
- Dry run by default for every script.
- A way back that was tried, not only written.
- Plain-language reports: done, next, left.
- Asking a colleague thread one precise question, with the reason.

## What we should not do again

- Merge a fix for a cause we have not seen.
- Test only with a stand-in, then call it done.
- Start a production window before the person who must press the button is there.
- Build for a business model that is still being decided.
- Give the same open request to many threads without splitting it.
- Take a number, a version or an item list from memory or from staging and use it on production.

## The big ones in full

The form for a lesson that cost or saved a lot. **Cause** says whether it was seen (VERIFIED) or is our reading (INFERRED). Copy the last block for a new one.

### Guessing at a cause: L-01

- **Context:** a new staging, updated by a workflow in the cloud (H-08).
- **Challenge:** two deploys failed while fetching the image. The cloud session could not read the server's log.
- **Cause:** VERIFIED in the server's log: the registry login had been replaced by another project's.
- **Action:** a retry was merged for a cause nobody had seen; then someone with access read the log and the login was put right.
- **Outcome:** deploys work. The retry hid the fault for a while.
- **Learned:** a likely story costs more than "I cannot see it".
- **Recommendation:** name who can read the log and ask them, before any fix.

### Two versions that do not fit: L-02

- **Context:** two apps in one image, released apart (H-08).
- **Challenge:** the image built, and the update of the site failed.
- **Cause:** VERIFIED: the Bridge called a file its partner's version did not have.
- **Action:** both changelogs name the lowest version of the other.
- **Outcome:** it has not happened again. A person still has to read it.
- **Learned:** a build that succeeds says nothing about parts that meet only at run time.
- **Recommendation:** write the lowest version as data and let the build refuse (R-08).

### Testing from the wrong machine: L-07

- **Context:** first installation on production, with web and workers on separate servers (H-12).
- **Challenge:** "Test connection" passed; nothing could be sent.
- **Cause:** VERIFIED: the web server could reach the shop, the workers' server could not.
- **Action:** the workers' way to the shop was put right.
- **Outcome:** sending works.
- **Learned:** a test proves only the path it takes.
- **Recommendation:** run every connection test on the queue that will do the work.

### A job that ran and did nothing: L-08

- **Context:** nightly copies off the server (H-09).
- **Challenge:** the job was on time for weeks. No copy arrived.
- **Cause:** VERIFIED from the right machine: its last step could not get out of that server. The first explanation, a wrong key, was a guess and was wrong.
- **Action:** a read-only test from that server found the true cause.
- **Outcome:** production's copies are recorded as working ([CONNECTIONS.md](../CONNECTIONS.md) row 9). Nothing outside the site watches them yet.
- **Learned:** success is the thing that arrived, not the job that started.
- **Recommendation:** each day, look from outside for the newest file and its size (R-15).

### Tests that agree with you: L-11

- **Context:** products sent to Medusa for the first time (H-11).
- **Challenge:** every test was green and the first real product was refused.
- **Cause:** VERIFIED: Medusa ignores a filter it does not know and returns everything. Our stand-in had been written from what we expected.
- **Action:** the right filter; a guard for "all rows"; the stand-in rewritten from the real answer.
- **Outcome:** products arrive, each once.
- **Learned:** a stand-in repeats your own belief back to you.
- **Recommendation:** one real call before building, and its answer kept as test data (R-02).

### A message is only a hint: L-13

- **Context:** shops tell us an order changed (H-04, H-11).
- **Challenge:** messages come late, twice, out of order, or not at all.
- **Cause:** VERIFIED: that is how such messages work everywhere.
- **Action:** the message carries only which order; the Bridge reads the order itself, and also asks on a schedule what changed.
- **Outcome:** one design served two kinds of shop.
- **Learned:** trust the record, not the news of it.
- **Recommendation:** P-02 in [REUSABLE_PATTERNS.md](REUSABLE_PATTERNS.md).

### One owner for each fact: L-20

- **Context:** ERPNext, PIM, shops and a marketplace all hold products (H-06, H-14).
- **Challenge:** who may take a product off sale, change its price, or finish an order?
- **Cause:** INFERRED: each system can do it, so each team assumed it should.
- **Action:** a table with one writer for each fact; the sale of a product needs our yes, and a shop can only say no.
- **Outcome:** later designs for delivery and new shops could be checked against the table in minutes.
- **Learned:** most arguments about design are about ownership.
- **Recommendation:** make the table before the first connection.

### Off until switched on: L-24

- **Context:** much new work in the days before a launch (H-11 to H-27).
- **Challenge:** waiting would waste it; merging could break the launch.
- **Cause:** INFERRED: building was always faster than the steps that need people.
- **Action:** every new behaviour starts off, with a test that off changes nothing.
- **Outcome:** dozens of merges, no fault traced to one that was off.
- **Learned:** the cost moves to the switches: somebody must turn them on.
- **Recommendation:** a list with who, when and after which check (R-14).

### Walking it as staff: L-30

- **Context:** a PIM built from the data model outwards (H-01, H-02, H-19).
- **Challenge:** all tests were green, and nobody could add a picture. Later, one hammer took 39 presses.
- **Cause:** INFERRED: we tested what we had built, as Administrator, on a large screen.
- **Action:** walks as each role on a phone, counted by script; one page over the old records.
- **Outcome:** 15 to 16 presses and one page. UNKNOWN: whether real staff find it easy (K-01).
- **Learned:** a person's task is the unit of quality, not a function.
- **Recommendation:** walk in the first week, count, and watch real people before adding more.

### Two hands on one environment: L-40

- **Context:** several sessions at work at once (H-08, H-11).
- **Challenge:** two deploys at the same moment; another day a rehearsal replaced a database in the middle of a test.
- **Cause:** VERIFIED: nobody had said they were using it.
- **Action:** a copy put back ten minutes later saved the work. Since then: announce the start and the end; one owner for production.
- **Outcome:** no clash since.
- **Learned:** the environment is shared even when the code is not.
- **Recommendation:** one owner, named in writing, from the day there are two people.

### One bad command, every team down: L-58

- **Context:** several teams share one staging server (H-32).
- **Challenge:** on 24 December, shortly after 20:00 UTC, Docker crashed there and every team's apps stopped.
- **Cause:** VERIFIED: a command that lists old builds, `docker buildx history`, crashes Docker 28.5.0.
- **Action:** the old containers were started again, databases first, without a build. All teams agreed on a list of commands not to run.
- **Outcome:** no loss of data is known. The server still runs that version, so the rule matters until it is updated.
- **Learned:** "it only reads" is no proof that a command is safe.
- **Recommendation:** rehearse a crash of Docker alone, and know which apps do not come back by themselves.

### Missing is not empty: L-65 and L-66

- **Context:** one list of holidays for all shops, asked for by the owner on 25 December (H-33).
- **Challenge:** four systems were to read one list, while older versions send none or use the same name for something else.
- **Cause:** VERIFIED: the name had held a weekday until that evening.
- **Action:** the weekday got a new name. The Bridge treats a missing or unreadable list as "ask ERPNext", and only a real empty list as "no holidays".
- **Outcome:** built and tested with examples. Not yet tried between two running systems.
- **Learned:** most trouble between systems lies in what is *not* sent.
- **Recommendation:** put three rows in every contract: missing, empty, unreadable.

### Empty form for the next one

- **Context:** what we were doing, and the task number.
- **Challenge:** what went wrong, or what we did not expect.
- **Cause:** VERIFIED or INFERRED, and how we know. "Not established" is allowed.
- **Action:** what was done.
- **Outcome:** what came of it, with a link.
- **Learned:** one sentence.
- **Recommendation:** one thing to do next time.
