# ADR-0038: Acting for a business: people, staff and AI agents

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: NEEDS VALIDATION: no app asks yet. UNRESOLVED, for the owner: who checks businesses.
- Written by: AccessLobby team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

How does a system know that somebody may change a price, or place an order, *for a business*, at that moment?

## 2. Competing proposals

- **(1)** Each system keeps its own list of people.
- **(2)** The sign-in carries roles for all systems.
- **(3)** One place says who belongs to which business; each system decides what they may do there

## 3. Arguments

- (1) works when everything else is down, but someone who leaves must be removed in every system.
- (2) is quick to read and goes stale: what is written into a sign-in stays true until it ends.
- (3) counts at once, and makes one service matter to all

## 4. Evidence

The shopping protocol for agents [links a person and leaves business terms to the shop](https://ucp.dev/2026-08-25/specification/common/identity-linking/) (platform's rule). Built in our source and **used by no app yet**: a check good for at most [five seconds](https://github.com/WB-DevWorld/AccessLobby/blob/main/docs/handoff/decisions/ACCESS-001.md), guests with an [end date](https://github.com/WB-DevWorld/AccessLobby/blob/main/docs/handoff/decisions/GUEST-001.md), and agents with [their own key](https://github.com/WB-DevWorld/AccessLobby/blob/main/docs/handoff/decisions/MID-002.md). *We have an interest in this answer, so weigh it with that in mind*

## 5. Agreed conclusion

**(3).** Belonging is asked, permission is local. Being an administrator of a business never carries a right to change prices, stop products or pay out. Every request names its business and the server checks it. **An agent is never treated as a person:** it has its own identity, acts for a named person and business, within a limit, and is checked again when the order is placed

## 6. Rationale

It is the only one of the three in which leaving a business counts everywhere, without one system deciding everything

## 7. Trade-offs

If AccessLobby is down, changes to prices, payouts and permissions stop. **Reading, browsing and buying as a guest must not.** Each system states a short grace period for low-risk staff work

## 8. Implementation implications

*AccessLobby:* a load test and a failure test of the check. *Medusa, ERPNext, Matlao:* name the actions that need it, and keep their own permissions. *Shops:* let a buyer choose which business they buy for

## 9. Future considerations

New kinds of agent are new identities with limits, and need no new sign-in

## What the other teams said, and what changed

Yes from us: ERPNext keeps its own permissions. AccessLobby says who somebody is and where they belong, never what they may do in ERPNext ([0015](0015-staff-sign-in-with-accesslobby.md)).

- *Measured by the author:* about 750 checks a second on one small machine. Enough for staff who change prices, wrong for shoppers. **Ask on a change, never on a page view.**
- The check knows six rights and none yet for prices, stops or orders.
- Rights restored from a backup let a removed person in again. See [0039](0039-a-restore-is-an-event.md).

Marks in the author's draft: **NEEDS VALIDATION**, because nobody uses the check yet. Cases H29 and H30 fail today. **UNRESOLVED, for the owner:** who checks that a business is who it says it is, and which goods or prices need that check first.
