# Technical decisions, looked at again

The decisions are recorded in the [ADRs](../adr/) and in the PIM's [DECISIONS.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md). This page does not repeat them. It says, for the ones that shaped the most, why they were taken, what they cost, and whether we would take them again.

| Decision | Why | What else was considered | What it cost | Again? |
|---|---|---|---|---|
| Apps beside ERPNext, never patches ([ARCHITECTURE §3](../ARCHITECTURE.md)) | Upgrades stay routine | Changing ERPNext itself | Some wishes are hard: a rule must work through hooks | Yes |
| Two apps, one suite repository ([ADR-0001](../adr/0001-three-repositories.md), [0003](../adr/0003-keep-two-app-repositories-no-monorepo.md)) | Content and selling change for different reasons | One repository for all; four repositories | Changes that touch both need two pull requests in the right order | Yes, from day one |
| A public surface between them ([ADR-0005](../adr/0005-pim-public-surface.md)) | Release them apart | Web calls inside one site | Every new need is a small addition to `api.py` | Yes |
| One image from a manifest ([ADR-0004](../adr/0004-suite-image-and-release-manifest.md)) | What was tested is what runs | An image for each app | Every release goes through this repository | Yes |
| Public repositories ([ADR-0008](../adr/0008-public-and-safe.md)) | Free builds, and other teams can read | Private, with a small monthly allowance | Constant care about what is written | Yes, with the check in the first commit |
| Sealed copy of what was approved, with a versioned contract | A shop can only ever show what a person approved | Sending live records | Copies must be made again when something they depend on changes; one fault came from that ([PIM 81](https://github.com/WB-DevWorld/cetech_pim/pull/81)) | Yes |
| A code only identifies (D21, D32) | Owners, colours and sizes change; codes must not | Codes with meaning; a prefix for each company | Staff read the name, not the code | Yes |
| One item has one owner of the goods (D31, [ADR-0011](../adr/0011-shop-company-sells.md)) | Stock, supply prices and settlement need to know whose goods were sold | Several owners on one item | Two items when two businesses sell the same thing | Yes |
| A shop company sells, others supply it ([ADR-0011](../adr/0011-shop-company-sells.md)) | One basket, one checkout, one receipt | Splitting the payment; one company with cost centres | Internal invoices and a settlement routine | Yes, but settled first (W-02) |
| One product, several sellers, decided by shop, listing and currency ([ADR-0014](../adr/0014-several-sellers-of-one-product.md)) | One web address and one stock count for the same goods | One product or one stock level for each seller | One price in each currency for all shops of a store; Medusa has to follow the seller of each line | Too early: built, not yet tried on a real store |
| Staff sign-in with AccessLobby lives in the Bridge, beside the password ([ADR-0015](../adr/0015-staff-sign-in-with-accesslobby.md)) | AccessLobby forbids finding people by email and asks that sessions end with its own | ERPNext's Social Login Key; a proxy in front; a third app | Each person connects their account once | Too early to say: on at staging since 24 Dec 2026 |
| Shop as cost centre, channel as its own dimension | Two different questions | One field for both | One more field on each sale | Yes |
| Only upstream says yes, either side says no (D33) | Two teams, one rule | Either side decides alone | A product needs both sides to be willing | Yes |
| Medusa as a kind of store inside the Bridge ([ADR-0009](../adr/0009-medusa-as-a-bridge-store-kind.md)) | Reuse the send list, retries and comparisons | A separate connector | Some names in the code still say WooCommerce | Yes |
| Payment records as drafts ([ADR-0010](../adr/0010-payment-records-for-paid-online-orders.md)) | Money is confirmed by a person | Fully automatic; none at all | A daily task for accounts | Yes, until the daily comparison has run clean for a while |
| Pricing engine as a module in the PIM (D34) | The owner's choice for speed; kept apart so it can move | An app of its own | The PIM's rule "never touches prices" needed an exception | Yes, and move it when it grows |
| One simple page over many records (D36) | People do a job, not record types | Fewer record types | Two ways to see the same product | Yes, much earlier |
| One picture store, a choice for each shop (D42, D43) | No copies, and still different shops | Each shop's own library; another team's media library | A storefront must read its own set | Yes. Not yet proven in use |
| Text for a place or a shop (D37) | One English text cannot serve every country | A product for each market | More text to approve | Yes. Not yet shown by a storefront |
| A person accepts every AI suggestion (D37, D38) | A product page is a promise | Publishing by itself | Slower | Yes |
| One delivery authority, reusing the existing engine ([ADR-0012](../adr/0012-delivery-hq-connected-mode.md)) | One price and one promise in every shop | New logic in each shop; a new service | Not built yet beyond the first parts | Yes, on present knowledge |
| Update production in place | The path had been rehearsed on real data | A clean installation; a second temporary production | Old choices in the data stay | Yes |
| Switches that start off, no feature freeze | The owner wanted building to go on | A freeze before launch | A growing list of switches (K-05) | Yes, with a list of them |

## Decisions still open

These are the owner's. They are listed so that nobody builds on an assumption.

- Who packs and hands over online orders, and which stock place they work from.
- One answer about returns for till, receipt, website and support (Bridge audit EA-007).
- What happens when a paid online line cannot be filled (Bridge audit EA-005).
- Other currencies at checkout, and when.
- Whether each version of a product stays its own ERPNext Item, or becomes a variant of a template. We recommend its own Item.
