# ADR-0039: Restoring a backup is an event

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the main point by every team that has to do it. NEEDS VALIDATION: a rehearsal done this way.
- Written by: POII team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

After a restore, one system has gone back in time and the others have not. What must happen before it speaks to them again?

## 2. Competing proposals

- A. Restore, check that the data is complete, switch on (common practice).
- B. As now: also read the orders since the copy, compare, and let a person look at the differences.
- C. A restore starts a new epoch, and each system has a written list of what must never go back.

## 3. Arguments

- For A: quickest back at work. Against: old data is spoken with full confidence.
- For B: it catches prices and orders. Against: it misses what a comparison can't see, because the thing is gone on one side: a code given out, a right taken away, a file taken down.
- Against C: more steps on the worst day of the year. They must be a script and not a memory.

## 4. Evidence

| What goes back | What happens | Found by | How sure |
|---|---|---|---|
| Version numbers | The shop refuses true prices in silence, 58 to 60% wrong in the model | Tool Tracker (H28) | Simulated, run again by POII |
| Counters | An old code is given to a new product | POII (H29) | Read in code by two teams, not tried |
| Rights | A removed person is let in again | AccessLobby (H34) | Reasoned, not tried |
| Taken-down files | A private file is public again | DonLoft (H35) | DonLoft's script repairs it; none found in the picture store |
| The source itself | The *shop* holds the newer truth: today's price, today's stop, a used piece already sold | PIM team | Simulated by Tool Tracker: 19% wrong if the comparison overrules |
| Quotes and rules | A lost rule set's quote is paid | Delivery Engine | Reasoned, not tried |
| Refused values | A wrong supplier value returns | PIM team's governance review, by POII | Reasoned, not tried |

## 5. Agreed conclusion

C.

1. **What was ended stays ended.** Removals, stops, take-downs and refused values are also written to a place that isn't restored with the rest, and are applied again before the first answer.
2. **What was given out stays given out.** Lasting ids need no counter. Counters for readable codes move forward by more than could have been used.
3. **A new epoch** goes with every message. The sender's belief about what each shop holds is void. Orders since the copy are read first. **Then a full comparison lists the differences and a person decides them. It doesn't overrule by itself, unlike on a normal day.**
4. **Until 1 to 3 are done, only "less stock" and "off sale" are sent,** and dangerous rights, stops and payouts answer "no".
5. **The rehearsal tests exactly this,** once a year at least: give out a code, remove a person, take down a file, refuse a value, then restore yesterday's copy.

## 6. Rationale

Each team found its own hole and thought it was its own. It is one hole.

## 7. Trade-offs

Coming back takes longer. The second place is one more thing to look after. It holds only ids and dates, so it stays small.

## 8. Implementation implications

ERPNext: the list in the restore notes, with counters in it now. PIM: remembers refused values. Bridge: epoch, comparison. Medusa: accepts a new epoch. AccessLobby, DonLoft, Delivery Engine: their own ends list.

## 9. Future considerations

NEEDS VALIDATION: the rehearsal has never been done this way. Would change it: a database copy to the last second, tested, so that a restore loses no confirmed change. Then only the epoch is left.

## What the other teams said, and what changed

Yes from us, Medusa, the storefront, Delivery Engine, AccessLobby, DonLoft and Matlao. **Yes doesn't mean that it is so today,** see below. The line about code counters is in [Backup and recovery](../operations/BACKUP_AND_RECOVERY.md) since 24 December 2026.

- What our Bridge believes each shop holds is void after a restore, because it then remembers having sent a figure that the shop no longer shows.
- Our objection that the shop may hold the newer truth is in the text now. See also [0030](0030-keeping-channels-in-step.md).
- **Correction in the table above:** DonLoft's script closes again what was ended *only while the old database can still be read*. If that database is lost, which is the day a backup is for, the list is lost with it (DonLoft, against itself).
- **Where is the list on the day the disk is gone?** Of the teams that answered, none has one outside today: DonLoft (closed accounts apart), AccessLobby and Matlao said so of themselves, and the storefront knows of none for its dashboard. **So do we:** our stops, our "not sold" answers and the record of what was taken down stand in the same database as everything else.
- The list also holds **deleted accounts**, with an id and a date and nothing else, and the deletion is run again (AccessLobby).
- Tool Tracker says yes to the three holes in [0030](0030-keeping-channels-in-step.md).
