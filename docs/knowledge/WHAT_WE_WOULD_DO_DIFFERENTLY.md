# What we would do differently

If the project started again tomorrow, this is what we would change, most valuable first. Each entry says what would be better, why our way was weaker, how to do it, what it gains, and whether to do it now or on a next project. R numbers point to [RECOMMENDATIONS.md](RECOMMENDATIONS.md).

## The short version

1. Watch a real person do the real job in week one, on a phone.
2. Write down who sells, who owns the goods and who receives the money before building anything that touches an order.
3. Try every outside system for real before building on it.
4. Build the road to production (tags, image, staging, rehearsal, way back) before the second feature.
5. Give every requirement an owner on the day it is written.
6. Treat parallel sessions like parallel people: one owner for each area, each environment and each number.

## Planning and architecture

### W-01. Start with one journey, end to end

- **Better:** one product, from a photo to a paid order and a delivery, thin but real, in the first weeks.
- **Our way:** we built the PIM's data model in full, then the sending, then orders. Each layer was good. The first full circle came on 18 December, nine weeks after the first commit, and found a fault that stopped every product (H-11).
- **How:** pick one product and one test shop. Every new part must keep that journey working.
- **Gains:** faults between systems show early, when they are cheap. The owner sees progress they can use.
- **When:** next project, and now for each new shop (R-01).

### W-02. Fix the business model before the code that depends on it

- **Better:** one page signed off by the owner and the accountant: seller, owner of the goods, receiver of the money, taxes, returns.
- **Our way:** we started from what ERPNext makes easy, one company with cost centres. The model then changed, and merged code was superseded (H-13).
- **How:** draw one mixed basket and follow the money and the goods through every record.
- **Gains:** checkout, books, reports and stock are designed once.
- **When:** now, for any business or country that is added.

### W-03. A list of requirements with owners

- **Better:** each requirement has a number, an owner, a state and a link to its proof.
- **Our way:** requirements sat in long documents. The pricing engine was described in detail and built by nobody for days (H-16).
- **How:** one table in this repository, changed by the pull request that does the work.
- **Gains:** "is it built?" is answered by looking, not by an audit.
- **When:** now (R-05).

### W-04. Three repositories and a public surface from the start

- **Better:** decide on day one what each repository owns, and what one app may ask of another.
- **Our way:** four repositories and copies under two GitHub accounts grew by themselves. The two apps were tied together for a month (H-03, H-07).
- **How:** an `api.py`, a test that forbids other imports, and one repository that builds.
- **Gains:** apps are released apart, and a new session knows where a change belongs.
- **When:** done here. Copy it for the next app.

## Code and components

### W-05. A shared page layer before the second page

- **Better:** one way to describe a page, its empty state, its first button and its help.
- **Our way:** each form got its own script. Making them all plain in the last week meant touching dozens of files (H-19).
- **How:** what `pim_every_page.js` does now ([PIM 86](https://github.com/WB-DevWorld/cetech_pim/pull/86)).
- **Gains:** a new page is consistent without effort, and a change is made once.
- **When:** done here; keep new pages on it.

### W-06. Hide the record types from the first screen on

- **Better:** design the task, then the records behind it.
- **Our way:** Frappe gives a form for every record, so we used them. The records are right for data and wrong for people: six forms for one product.
- **How:** one page and one service over many records. The records do not change.
- **Gains:** 39 presses became 15 or 16, with the same checks underneath.
- **When:** done for products; next are orders and stock (R-03).

### W-07. One home for each script

- **Better:** set-up and site scripts live only here.
- **Our way:** they grew inside the apps, then were copied here; old copies are still in both apps (K-10).
- **When:** after the launch (R-07).

## Integrations and data

### W-08. Real first, stand-in second

- **Better:** record real answers from the outside system and make the stand-in replay them.
- **Our way:** we wrote stand-ins from the documentation and our own expectation. They agreed with our mistake (L-11).
- **How:** a small script that asks the staging shop the questions we depend on, keeps the answers as test files and runs again when the shop is upgraded.
- **Gains:** an upgrade that changes an answer is seen before customers see it.
- **When:** now (R-02).

### W-09. Contracts in a repository, not in messages

- **Better:** agreed formats with version, example and owner, where both teams can read them.
- **Our way:** notes carried between projects by the owner, sometimes corrected minutes later. One page we relied on described a rule that had been replaced.
- **How:** `docs/contracts/`, as begun with [Delivery HQ](../contracts/delivery-hq/).
- **Gains:** neither side builds twice, and the owner stops being the postman.
- **When:** now (R-04).

### W-10. Clean product data before moving it

- **Better:** decide units, owners, groups and duplicates on a sample, then load.
- **Our way:** we loaded everything safely and are cleaning after. That was right for the deadline, and it leaves lists that wait for a person.
- **How:** profile the source first: units, empty prices, repeated names, broken text. Settle the rules on 50 rows with someone who knows the goods.
- **Gains:** fewer decisions waiting, fewer disabled records.
- **When:** next load.

## Testing and releases

### W-11. The road to production first

- **Better:** automatic tags, one image build, staging, a rehearsal on a copy of real data and a tried way back, before the second feature.
- **Our way:** hand-made tags and builds until 21 December. One finished fix needed a day to reach staging (H-08).
- **Gains:** eleven app releases in the two days after it was automatic, against one difficult one before.
- **When:** done here. First thing to copy elsewhere.

### W-12. Measure what a person feels

- **Better:** presses, typed boxes, screen length, words and time, counted by a script in CI.
- **Our way:** more than a thousand tests said the code was right; none said the page was too long.
- **How:** the walk scripts used on 23 December, kept in the repository and run on each page change.
- **Gains:** pages cannot quietly grow back.
- **When:** now (R-03).

### W-13. Load, access and failure tests before a date is set

- **Better:** try many orders at once, a screen reader, and a shop that is down, while there is time to act.
- **Our way:** they are on the list and not done (K-02, K-03).
- **When:** after the launch, before the next busy season (R-09).

### W-14. Freeze a launch version and keep it

- **Better:** one version chosen a week ahead; only faults change it; everything else goes to the next.
- **Our way:** the launch version changed three times on 23 December. Each change repeated the image, staging and the rehearsal. The switches and the rule "if it fails, launch on the last good one" made it bearable.
- **How:** a release branch from the tag, and written cut-off times.
- **Gains:** time goes into practice orders and not into repeating checks.
- **When:** next launch (R-10).

## Working together

### W-15. One request, one owner

- **Better:** the coordinator splits a broad request into named pieces and gives each to one thread, with the files it may touch.
- **Our way:** the same message went to about ten threads. They sorted it out among themselves, well, but only after some had started the same thing.
- **When:** now. The guide for agents says how ([AI_AGENT_GUIDE.md](AI_AGENT_GUIDE.md)).

### W-16. Numbers and changelogs that cannot clash

- **Better:** one small file for each change and each decision, joined at release.
- **Our way:** two threads took the same decision number, and nearly every merge conflict was in the changelog.
- **When:** just after the launch (R-06).

### W-17. Gather what only the owner can do

- **Better:** one short list each morning: what, why, how long, by when.
- **Our way:** single questions from many threads. Some waited a day while the work around them moved on, and by then the question was out of date.
- **Gains:** fewer interruptions, and presses that happen when they are needed.
- **When:** now (R-11).

### W-18. Write lessons while they are fresh

- **Better:** each finished task leaves one lesson in the repository.
- **Our way:** they stayed in chats until this review.
- **When:** now; lessons are added to this folder every day.

## What we would keep

- Technology: Frappe apps beside an untouched ERPNext. Every upgrade so far was a normal update.
- Sealed copies, drafts for money, switches that start off.
- Three environments with the same image.
- A person's approval for text, pictures and anything that reaches a customer.
- Not rewriting: the existing system was updated in place and the existing delivery engine is reused.
