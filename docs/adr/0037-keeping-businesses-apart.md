# ADR-0037: Keeping businesses apart

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED as changed below. NEEDS VALIDATION: an attack test and a move-out test on real systems.
- Written by: AccessLobby team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

How do we make sure that no business reads or changes another one's private data, from a handful of businesses to thousands?

## 2. Competing proposals

- **(1)** Shared tables with a business id.
- **(2)** A site or database for each business.
- **(3)** By kind of business

## 3. Arguments

- (1) is cheap to run and lets sellers share a basket, but one forgotten rule exposes everybody.
- (2) fails small, but can't hold a shared market, and protects only that one database.
- (3) fits both and needs a clear rule for who belongs where

## 4. Evidence

Our test above: row rules in PostgreSQL stopped a forgotten filter, and **leaked in six other ways**. They also made word search in a large business over 100 times slower. MariaDB, which the suite uses, has them only [as a wish](https://jira.mariadb.org/browse/MDEV-27301). Frappe gives [each site its own database](https://docs.frappe.io/customer-guide/security/isolation-mechanisms). Medusa: a sales channel is a filter and not a wall. *The test is ours, small, and without a crowd*

## 5. Agreed conclusion

**(3).** Companies under one owner share a site. An independent business gets its own. Sellers in one market share the market's store, and there the offer carries the separation. **In all three:** a business id on every private record *and every copy* (search, files, messages, exports, logs); three sorts of data (shared, contributed, private); no private price or cost in search or in a public copy; unique rules within one business only; support access with a reason, an end and a record that the business sees

## 6. Rationale

The danger lies in the copies and side doors more than in the main table. A split of the main table alone would miss them

## 7. Trade-offs

Two ways of running things. A seller who grows from the market into its own site must be moved

## 8. Implementation implications

*All:* **an attack test on every release**, in which business 42 tries to read business 7 through every page, export, search, file address and error message. *ERPNext:* prove that one business can be moved out, files and public addresses included. *DonLoft:* the terms for contributed content

## 9. Future considerations

A law or contract that wants data in one country puts that business on a site of its own there. No model changes

## What the other teams said, and what changed

Yes from us and Tool Tracker as changed. Medusa accepts the split in place of its "cells".

- **The author's own revision:** companies of one group share one site; *a supplier to the group needs no site*, only a guest's sign-in with an end date; an outside business that wants its own books has its own site; an outside seller in a shared market uses the market's store, built with a wall **before the first one signs**, and never the group's site.
- **Separate by record, not by business** (ours, accepted by Tool Tracker). A repairer with its own books who leaves ten used phones on our shelf and sells them in the shared market is three kinds at once. Books stand at its own site, goods in our care are a lot with an owner, and the offer is in the market.
- A bought engine has no wall inside. It gets nothing that is secret (Medusa).
- A full upgrade of one site took 39 to 71 seconds, so a thousand in a row take 11 to 20 hours. The author had dropped this argument and took it up again.

Marks in the author's draft: **RECOMMENDED.** **NEEDS VALIDATION:** the attack test and the move-out test have never been run on our systems. *Would change it:* a site for each business that turns out to cost more to run than it protects, measured with 20 sites.
