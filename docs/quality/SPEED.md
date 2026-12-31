# How fast a shop and an app should be

For every team that builds a shop or an app. It holds the targets, how to measure, and what our own work on a web shop's speed taught us, the good and the bad. Which shop, its times and its parts are private and are not written here.

## Targets

| What | Good | Poor | Where it comes from |
|---|---|---|---|
| The main content of a page is there (LCP) | 2.5 seconds or less | over 4 seconds | [Google's Core Web Vitals](https://web.dev/articles/defining-core-web-vitals-thresholds) |
| The page **shows something** after a press (INP) | 0.2 seconds or less | over 0.5 seconds | Same page |
| The page does not jump while it loads (CLS) | 0.1 or less | over 0.25 | Same page |
| The **result** of a press is there: added to the basket, address changed, saved | about 1 second, 2 at most | | RECOMMENDED by us. We found no official standard |

- Google's three count as met when at least 3 of 4 visits (the 75th percentile) are good. One good visit proves nothing.
- The second and the fourth row are two things. INP ends when the next picture is drawn. It says nothing about how long the server takes. So a press needs both: a sign at once, and a result soon.
- Basket and checkout pages are pages: the first row holds for them too.

## How to measure

1. **Set the target before you build,** and write it where the work is accepted.
2. **Go step by step as a guest:** list, product, add to basket, basket, checkout, change of address. On a phone and on a computer. Write one time for each step.
3. **Write what else ran at that time.** Then measure again when the server is calm. Keep both figures.
4. **Split the time before you repair:** which part belongs to which plugin or service, to the theme, to the server, to the network, to the page's own scripts. Repair the largest part first.
5. **Measure more than once,** and with several visitors at the same time. Raise the number slowly and stop when the system gets slow.
6. **On a test system first.** A load test never runs on a live shop without its owner's yes.
7. **Measure after each larger change,** not only before a launch.

## What went well

- Measuring as a guest, step by step, showed at once which steps were good and which were not. "The shop is slow" had not.
- A second measurement on a calm server showed how much of the time was the server's other work.
- Asking what the known standard is turned "faster than yesterday" into figures that everybody can check.
- The targets were agreed before the faster version is built, and it is tried on a test system first.

## What went badly

- **We measured late,** close to the launch, when little could still be changed.
- **Our first limit only meant "usable".** It was several times as long as a good shop takes. A shop could pass it and still lose customers.
- **We measured while the server was filling its page store again.** Times were two to three times worse, and at first nobody had written down what else ran.
- **We tried one visitor.** That says nothing about many at once. This is still to be done.
- **Fast pages hid slow steps.** A stored page is quick. The basket and the checkout are made afresh for each customer and can't be stored like that. They need work of their own, and these are the steps where people pay.
- **One plugin alone could not cure it.** The time was spread over several parts, and until it was split each team could only look at its own.
- **A button said nothing while it worked.** People then press again, or leave. A sign at once costs little and helps before anything is faster.

## Questions to ask of your own product

- What are the times of your basket, your checkout and your slowest press, as a guest on a phone?
- Which page is fast only because it is stored? What does the first visitor after a clean-up wait?
- What does each button show in the first 0.2 seconds? What happens when it is pressed twice?
- Who has tried it with ten people at once?

Tell us what you find on [the teams' shared page](https://github.com/WB-DevWorld/POII/issues/446). The lesson is L-134 in [LESSONS_LEARNED.md](../knowledge/LESSONS_LEARNED.md). For filling a page store before customers come: [shop_warm](../../sites/shop_warm/README.md).
