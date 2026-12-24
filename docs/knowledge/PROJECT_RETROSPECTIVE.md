# Our own review

How well we worked, area by area. Written by the AI agents that did most of the building, about their own work, and open to correction by the people who used it. W, L, K and H numbers point to the other pages.

## Verdict

The base is sound: clear ownership, safe sending, repeatable releases. The two weaknesses that cost the most were seeing real use too late and starting parallel work without splitting it. The first shop had not opened when this was written, so the most important test is still ahead.

| Area | Verdict | One reason |
|---|---|---|
| Architecture and planning | Good after 15 Dec, loose before | Three repositories and one owner for each fact ended most disputes |
| Code organisation | Good | Two apps, one public surface, one module that can move out |
| Workflows | Strong since 21 Dec | From a day of hand work to a release without hands |
| Technology | Right choice | ERPNext is never patched; updates stay routine |
| Components and reuse | Late | The shared page layer came in the last week |
| Data | Careful, not yet clean | Nothing lost or overwritten; several lists wait for a person |
| Integrations | Good design, tested late | Stand-ins agreed with our mistakes |
| Security and performance | Cautious; load unknown | Least access and drafts; no load test |
| Testing | Strong on code, weak on people | Over a thousand tests; no watched member of staff |
| Documentation | Good, sometimes out of date | Decisions are findable; lists aged within days |
| Priorities and time | Mixed | Fast delivery; launch version moved too often |
| Collaboration | Improving | Clear hand-overs, after some collisions |

## Architecture and planning

**Went well.** Boundaries were drawn from the question "who may change this?" and tests hold them. The record of decisions made it possible to stop two outside plans that would have built the same thing twice.
**Went badly.** The business model was still moving while code for it was merged (W-02). The first plan rested on a version number nobody had checked (L-47).
**Why.** We trusted written notes, and we took an answer about companies as final when it was a first answer.

## Code organisation

**Went well.** The PIM names no shop. The pricing module imports nothing from the app it lives in, and a test holds that.
**Went badly.** For a month the Bridge used the PIM's insides because nothing said it may not (H-07). Old script copies remain in the apps (K-10).

## Development workflows

**Went well.** Small slices, one pull request each, merged automatically when green, with a short list of changes that wait for the owner. Dry run by default.
**Went badly.** Early releases depended on hand-made tags. GitHub's queue became the slowest step when many threads pushed on one evening.
**Why.** We improved the road only after it had hurt us.

## Technology

**Went well.** Frappe gave permissions, forms, jobs and history for nothing. Using its hooks and leaving ERPNext alone kept upgrades short.
**Went badly.** Frappe's helpful defaults surprised us: it fills in a unit, shrinks a photo, copies a template's fields to its variants and hides form buttons behind a menu on phones. Each cost us a fault.
**Would we choose it again?** Yes, with a list of those defaults from the start (the list is in [AI_AGENT_GUIDE.md](AI_AGENT_GUIDE.md)).

## Components and reuse

**Went well.** The send list, sealed copies and store connection served a second kind of shop with little change.
**Went badly.** Screens were built one by one (W-05). A helper for WooCommerce was first a loose file for one shop; the owner asked the obvious question, and it became a plugin for any shop ([Bridge 71](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/71)).

## Database and data

**Went well.** Loads could be undone and were tried in both directions. Codes carry no meaning, so nothing needs renaming.
**Went badly.** Units (L-28), and lists made from staging that production did not match (L-29).

## Integrations

**Went well.** Signed messages, repeats dropped, retries that end at a person, drafts for money, a daily comparison.
**Went badly.** The first real call came too late (L-11). Formats were agreed after both sides had written code (L-12).

## Security and performance

**Went well.** Keys are typed by the owner and never pass through a chat. Each connection has only the access it needs. A check stops addresses and keys from entering the public repositories. Nobody can approve their own work.
**Went badly.** That check came after the repositories were in use. Cost figures were visible to till staff in two places for a short time on staging before they were hidden (H-16).
**Unknown.** Behaviour under load (K-02).

## Testing and debugging

**Went well.** Tests for the rules that must never break, screen walks for each role, rehearsals on real data. The best debugging was read-only and from the right machine.
**Went badly.** Twice we wrote down a cause we had only guessed (L-01, L-08). In both cases the correction was public and quick.
**Missing.** Real staff, a screen reader, load.

## Documentation and communication

**Went well.** Reports say what was not tested. Decisions keep the owner's own words.
**Went badly.** Lists of open work lagged behind the code (L-52). Some reports to the owner were too long, and some questions used our words and not theirs. A tax test that typed the same number at the till and at the desk is the clearest case (L-34).

## Priorities and time

**Went well.** Overselling was fixed first. Late requests were split into "before" and "after" the launch, with switches.
**Went badly.** A known gap in pricing waited because nobody owned it (W-03). In the last two days a great deal was built that nobody can use before the launch, while practice orders were still waiting.
**Why.** Building was always possible; the steps that needed people were not. We should have pushed harder on those.

## Collaboration

**Went well.** Threads corrected each other without fuss: a wrong image fingerprint, a wrong cause, a missing list. Splitting files before writing worked every time it was done.
**Went badly.** Two sessions on one environment, twice (L-40). A broad request sent to many threads at once (W-15). Cards asking the owner about something already settled.
