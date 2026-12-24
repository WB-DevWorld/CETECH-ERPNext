# How information moves

The main journeys, end to end. Who owns each fact is in [ARCHITECTURE.md](../ARCHITECTURE.md) section 4. Exact functions, jobs and switches are in the [reference pages](../reference/INTERFACES.md), made from the code. Everything that leaves the site is off until a person switches it on ([SWITCHES.md](../reference/SWITCHES.md)).

## 1. A product, from photo to shop

```mermaid
sequenceDiagram
  actor E as Editor
  actor R as Reviewer
  participant P as PIM
  participant X as ERPNext
  participant B as Bridge
  participant S as Shop
  E->>P: Photos, words, sizes
  P-->>E: What is still missing
  P->>X: Makes the Item, identity only (when switched on)
  E->>P: Send for checking
  R->>P: Pass (never the same person)
  P->>P: Seals a copy of what was approved
  B->>P: Reads the sealed copy
  B->>B: Puts the change on the send list
  B->>S: Sends it, reads the answer
  B->>P: Records the shop's id for the product
  Note over S: Arrives hidden or as a draft. A person publishes it
  B->>S: Compares once a day, lists differences
```

What keeps it safe: a sealed copy cannot change; a later edit needs a new approval; the shop's id is kept, so a product is never made twice.

## 2. Stock and prices

```mermaid
flowchart LR
  SALE["Sale at the till,<br/>receipt, order"] --> LEDGER["ERPNext stock ledger"]
  LEDGER -->|"changed Items, each minute"| CALC["What may be sold:<br/>chosen warehouses, less reserved, less sold<br/>and not yet booked"]
  CALC --> LIST["Send list"]
  PRICE["ERPNext Item Price"] -->|"each hour"| LIST
  LIST --> SHOP["Shop"]
```

A shop never writes stock or prices back. No price is sent when its unit differs from the unit the product is sold in (L-28).

## 3. An order

```mermaid
sequenceDiagram
  participant S as Shop
  participant B as Bridge
  participant X as ERPNext
  actor H as Sales staff
  S->>B: "Order 123 changed" (signed; a hint only)
  B->>S: Reads order 123 itself
  Note over B,S: Also reads "changed since" on a schedule, so a lost message does no harm
  B->>B: Store Order. Seen before? Then the same record
  B->>X: Draft Sales Order, Customer, addresses
  B->>X: Draft Payment Entry, if paid (when switched on)
  H->>X: Checks and submits
  X->>B: Delivery Note submitted
  B->>S: Fulfilled, through the send list
```

Waits for a person: totals that differ, one payment reference on two orders, a refund, an order changed after its draft, a product the site does not know. The conditions are in the Bridge's [ORDERS.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/ORDERS.md) and [MEDUSA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/MEDUSA.md).

## 4. When a send fails

```mermaid
stateDiagram-v2
  [*] --> Waiting
  Waiting --> Sending
  Sending --> Sent: the shop confirms
  Sending --> WillRetry: it failed
  WillRetry --> Sending: after 1, 5, 15, 60, 240 minutes
  WillRetry --> NeedsAttention: five failures
  Sending --> NotConfirmed: no answer came back
  NeedsAttention --> Waiting: a person tries again
  NotConfirmed --> Sent: a person looked, it arrived
  NotConfirmed --> Waiting: a person looked, it did not
  Waiting --> Replaced: newer news for the same thing
```

All stages and what a person may do in each: [SEND_LIST.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/SEND_LIST.md).

## 5. A release

```mermaid
flowchart LR
  PR["Pull request, checks green"] --> MAIN["main"]
  MAIN -->|"version + changelog heading"| TAG["tag"]
  TAG --> CAND["candidate manifest"]
  CAND --> IMG["suite image"]
  IMG --> DIG["digest into the manifest"]
  DIG --> STG["staging, by itself"]
  DIG --> INT["both suites on that image"]
  STG --> REH["rehearsal on a copy<br/>of production"]
  INT --> REH
  REH --> OWN{"the owner"}
  OWN --> PROD["production"]
```

Steps and commands: [DEVELOPMENT_GUIDE.md](DEVELOPMENT_GUIDE.md) and [OPERATIONS_GUIDE.md](../operations/OPERATIONS_GUIDE.md).

## 6. Personal data

Orders bring names, emails, phones and addresses into the Bridge's Store Orders and ERPNext's own records. Product data holds none. AI providers receive product facts, not customers. What is kept, what is left out and why nothing is cleared by a clock: [PERSONAL_DATA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/PERSONAL_DATA.md).
