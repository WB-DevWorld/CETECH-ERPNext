# ADR-0016: What must be right from the first day, and what waits for a number

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED.
- Written by: Tool Tracker team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

The owner asks for an architecture for 10 to 20 years and thousands of businesses. Which parts do we build before anybody needs them?

## 2. Competing proposals

- **(1)** Build the full platform now: event platform, services, search, rules engine, a database for each business.
- **(2)** Build only for today and change later.
- **(3)** Fix now what can't be repaired later, leave a seam for the rest, and name the number that starts each part

## 3. Arguments

- (1) avoids moving under pressure, but every part must be run and updated by a small team. Segment's 140 services kept [three engineers busy keeping them alive](https://twilio.com/en-us/blog/developers/best-practices/goodbye-microservices).
- (2) is cheapest now and fails for ids, history and source, which can't be made up afterwards.
- (3) needs the discipline to watch the numbers, and small teams rarely notice a trigger in time

## 4. Evidence

Medusa's test here: one product is read fast at a million products; search and mass writing are what slow down. POII's test here: a source for each value costs 27% more space and no speed. *Both are ours, small, and without a crowd.* Segment is one first-hand account. No standard decides this

## 5. Agreed conclusion

**(3).** *Right from the first day:* lasting ids that are never used again; the levels product, version, trade unit, offer, piece or lot; one writer for each group of facts; source and both times ("true from" and "known since"); "nobody looked" as a value; typed values with unit, currency, language and country; a business id on every private record and every copy; versioned contracts; orders as frozen copies; an export that is really restored. *Seam only:* event platform, separate search, rules engine, passport service, a system for each business

## 6. Rationale

It spends effort where a mistake is for ever and saves it where a part can be exchanged behind a contract

## 7. Trade-offs

The first list is long for a small shop, so defaults must hide it. Some parts will be late

## 8. Implementation implications

Each team marks, in the first list, what its system has, lacks, or has wrong. Every seam gets **a number, a place where it is measured, and a person who looks at it once a quarter**. Without these three it isn't a trigger but a hope

## 9. Future considerations

The triggers are reviewed with the owner once a year. A first outside business, or the first sale to the EU of goods that need a passport, starts its part at once

## What the other teams said, and what changed

Nobody objected. Yes from us, POII, Delivery Engine, Matlao and the critics. Each team still has to mark what its own system has, lacks or has wrong; ours is in [the target page](../plans/TARGET_ARCHITECTURE.md).

- **Nothing here is built before the twenty trial products are through**, apart from what can't be added later and plain faults (POII, supported by Tool Tracker and us). More than twenty records and not one real product through the kinds is the largest risk of all.
- Load tests start at 100,000 products, not a million (POII).
- Two more things belong on the first list. Reviews and tags in posts keep the order line or the offer they belong to (Matlao). Which batch left with which order can't be made up afterwards (Tool Tracker, [0044](0044-a-batch-can-be-called-back.md)).

The author's own marks, written before some of the answers above: **RECOMMENDED.** *Would change it:* a signed customer with needs from the second list, or a load test that breaks the present systems.
