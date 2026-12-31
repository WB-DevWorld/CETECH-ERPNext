# Load test: twenty staff at once, ten thousand products

It finds out where the staff pages become slow, **on a test site**. Two scripts, Python's standard library only.

| File | What it does |
|---|---|
| `seed.py` | Fills a test site: one draft and one approved product made the way staff make them, copies of both up to 10,000, twenty logins, and a note that says "load test site" |
| `run.py` | Signs in twenty people and lets each do its job for some minutes: 12 editors who look for, open and save products, 4 reviewers, 2 managers, 2 who use ERPNext's own Item pages. Then the times |

Both refuse unless you say that it is a test site **and** the site says so: `seed.py` wants `allow_tests` in the site's config and every store Disabled, `run.py` wants the note.

## How

On a throwaway site with ERPNext, the PIM and the Bridge, after ERPNext's set-up wizard, never on one that somebody uses:

```bash
# in the bench container, from the sites folder. Scheduler off, sending off.
bench --site <test site> set-config -p allow_tests 1
LOAD_PASSWORD=<made up> ../env/bin/python <here>/seed.py <test site> --this-is-a-test-site --products 10000
# from another machine, so that the test does not take the site's own strength
LOAD_PASSWORD=<the same> python3 run.py https://<test site> --this-is-a-test-site --minutes 10 --out result.json
```

`--host <site>` when the address is not the site's name. `--pause 1` makes everybody five times as quick, to look for the limit. Throw the site away afterwards: the test logins are on it.

**Pass marks:** no error, 95 of 100 readings within 1 second, 95 of 100 saves within 2 seconds. They are ours (25 December 2026) and measured without the line to Ghana and without the browser's own work.

**Say with every figure** which machine it was, what else ran on it, and which version. A figure from one machine says nothing about another.

## What it does not test

Pictures being uploaded, till sales, orders, sending to shops, a slow telephone line, background jobs at the same time. R-09 in [Recommendations](../../docs/knowledge/RECOMMENDATIONS.md) keeps what is left. The copies all look alike and have no sealed copies for a shop, so opening an approved one is lighter here than in real life.

## Results

25 December 2026, on a **shared development machine**: 4 processor cores and 15 GB, used at the same time by six other benches (load 5 to 7 on 4 cores), database and cache on the same machine. PIM 0.34.0, Bridge 0.28.0, Frappe 16.60.2, two web workers of four threads as in our Compose files. 10,000 products, 20 logins. **Not production, not staging.** Milliseconds:

| | Usual pace, 5 minutes, 1,200 requests | | Five times as quick, 2 minutes, 2,043 requests | |
|---|---|---|---|---|
| | middle | 95 of 100 | middle | 95 of 100 |
| Start page | 39 | 91 | 64 | 160 |
| Product list | 24 | 59 | 39 | 109 |
| Search | 46 | 478 | 70 | 158 |
| Open a draft | 110 | 791 | 213 | 462 |
| Open an approved one | 101 | 1,032 | 232 | 418 |
| Save a text | 242 | 1,539 | 407 | 917 |
| Save a detail | 246 | 1,474 | 447 | 946 |
| Open the site, all twenty in the same seconds | 10,247 | 11,880 | 3,352 | 4,926 |

Both runs: no error, every save kept, pass marks met. That the quicker run has better slow answers shows how much the other work on the machine weighs.

**To look at on staging:** the first opening of the site when everybody signs in at once. It was 3 to 10 seconds here. INFERRED: it is Frappe's own start data, worked out anew for each person who signs in and after each clearing of the cache.
