# ADR-0038: Acting for a business: people, staff and AI agents

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on points 1 to 3 by the teams that build it (AccessLobby; ERPNext, PIM and Bridge; Medusa; storefront; Matlao). NEEDS VALIDATION for the rest: no app asks yet, and four of the rights do not exist. UNRESOLVED, for the owner: who checks businesses.
- Written by: AccessLobby team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

How does a system know that somebody may change a price or place an order *for a business*, at that moment?

## 2. Competing proposals

- **(1)** Each system keeps its own list of people.
- **(2)** The sign-in carries roles for all systems.
- **(3)** One place says who belongs to which business, and each system decides what they may do

## 3. Arguments

- (1) works when everything else is down, and somebody who leaves must be removed everywhere.
- (2) goes stale until the sign-in ends.
- (3) counts at once, and makes one service matter to all

## 4. Evidence

*Tried with our real code, throwaway database, 5,000 made-up businesses:* a person removed from one of two businesses was refused there at once and still allowed in the other. An answer already given lasts up to 5 seconds. About 750 checks a second. *Platform's rule:* the protocol for agents [links a person and leaves business terms to the shop](https://ucp.dev/2026-08-25/specification/common/identity-linking/). *We have an interest in this answer*

## 5. Agreed conclusion

**(3).** **1.** AccessLobby says *who*, never *what*. **2.** Being an administrator of a business never carries a right to change prices, stop products, order or pay out. **3.** Every request names its business, and the server checks it. **4.** It is asked on a change, when payment starts and when the order is placed. Never on a page view. **5.** An agent has its own identity, acts for a named person and business within a limit, and is never treated as a person. **6. Rights that cost money end by themselves** and must be renewed. **7.** No answer means no. **8.** After a restore, what was ended is applied again first (U)

## 6. Rationale

Leaving a business counts everywhere, and no one system decides everything

## 7. Trade-offs

If AccessLobby is down, prices, payouts and permissions can't be changed. **Browsing and buying as a guest must go on**

## 8. Implementation implications

*AccessLobby:* rights for "see business prices", "order", "change prices" and "stop a product"; the list of what was ended; a test with a database that hangs. *Medusa, ERPNext, Matlao:* name the actions that ask, and keep their own permissions. *Shops:* let a buyer choose the business they buy for

## 9. Future considerations

New kinds of agent are new identities with limits

## What the other teams said, and what changed

**This is the author's second text;** the first had no end date for rights. Yes to points 1 to 3 from us, the storefront, Tool Tracker, Delivery Engine and Matlao. Medusa says yes to 1 to 4 and 7: it would ask when payment starts and when the order is placed, and only for a business price. None of it is built. ERPNext keeps its own permissions ([0015](0015-staff-sign-in-with-accesslobby.md)).

- **Point 5, corrected by its author:** part of it is built. An agent can act for a named person, within limits, for at most 90 days. It knows only "read" and "change", and not for which business, and no commerce app uses it.
- **Two cases fail in the real chain today:** a person with two businesses (H30), and an agent whose sponsor lost the right (H31).
- **What AccessLobby would build** ([its answer](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141#issuecomment-8047484274), checked by it against its code; not started, no date): the four rights, one app and one action first; and a list of what was ended that survives a restore. Point 6 is already true of every right it has: none without an end date, at most 400 days ahead. Open: whether a *buying* business must connect every shop first. **Until the first right is built and tried, no app can ask it about prices, orders or stops.**
- **A database that hangs: tried locally by AccessLobby** on 25 December ([its results](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141#issuecomment-8058467011)), not on staging. With 15 callers at once nobody got a yes, and everybody was refused within 11 seconds. When the database answered again, the next check worked without a restart. 11 seconds is long at a payment: **an app that asks sets a shorter limit of its own, and takes no answer as no.**
- Matlao names its actions that would ask: a price or an offer, a stop, a payout, a commission. None is built.

The author's own marks, written before some of the answers above: **RECOMMENDED** on the principle, points 1 to 3: ERPNext, PIM and Bridge, storefront, Tool Tracker and us say yes, and Medusa has no objection. **NEEDS VALIDATION** for the rest: **no app asks yet, and the four rights don't exist.** Points 4, 6 and 8 are new or changed. **Not heard:** Matlao, Delivery Engine. **UNRESOLVED, the owner's:** who checks that a business is who it says it is.
