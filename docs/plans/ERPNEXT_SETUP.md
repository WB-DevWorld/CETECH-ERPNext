# ERPNext set-up for full business use

Written 16 Dec 2026. Owner and only approver: Frank. The full plan with current figures is the Claude Doc "CETECH ERPNext: step-by-step setup for full business use"; this is the repository copy, with environments named by role only.

## Rule

Every step is rehearsed on **staging** with a fresh copy of **production's** newest backup (email muted, timed jobs paused, shop connections off). Production receives a step only after it passed on staging and Frank said go for that step, in a window he picks, after a checked backup. Production is the live business system: never damage it.

## Route for each step

1. Fresh copy of production onto staging (one a day, within the off-site storage's free download limit).
2. Dry run of the step's script on staging; keep the report.
3. Apply on staging; a second run must change nothing; the step's tests run as the real role (cashier, buyer, Accounts lead), never as Administrator.
4. Frank's go: what changes, when, how to undo it.
5. Apply on production after a checked backup; read every changed value back.

## The steps

| # | Step | What gets set | Covered by | Needs from Frank |
| --- | --- | --- | --- | --- |
| 1 | Baseline | Fresh copy; dry run of both scripts; compare with the 4 Dec 2026 result (64 changes, 9 held) | `erpnext/pim`, `erpnext/bridge` (dry run) | Nothing |
| 2 | Company and books | Sales Discounts as discount account; unrealised exchange account; USD, CNY; duplicate supplier bill check; time zone Africa/Accra; credit-note series; TIN; immutable ledger at go-live | PIM script G1-G4, H1 | TIN (typed by Frank); books start date and opening trial balance |
| 3 | Chart of accounts | Additions only: till cash, over/short, cash in transit, card and gateway clearing, gateway charges, Delivery Income, withholding accounts, zero-rated and exempt sales | PIM script C, B9 | Other banks' names (no numbers) |
| 4 | Tax and E-VAT | Item tax template with VAT, NHIL, GETFund; zero-rated and exempt templates; categories and rules; withholding 3/5/7.5% (GHS 2,000 a year) and 7% withholding VAT. Rounding waits for GRA's sheet. E-VAT signing is its own app after GRA onboarding | PIM script A | E-VAT scope (accountant or GRA); exempt goods by tariff code (accountant) |
| 5 | Warehouses and stock | FIFO, no negative stock; no prices created by transactions; back-dating for Stock Managers only; shop from Item Group; opening stock as an opening reconciliation | PIM script E | Q15, Q43, the web shop's warehouses, count date and team |
| 6 | Pricing | One price writer; B2B Users and seven group lists tied to customer groups; delivery as a taxable line | PIM script B; Bridge script | Two price editors |
| 7 | Till | Tax-included template (urgent: the till charges no tax today); Cash, Mobile Money, Card; write-off GHS 0.50; discounts 0% cashier, 10% supervisor; open session closed; TIN on the receipt, GRA block after E-VAT | PIM script B2, C | Cashiers, who closes each day, printer model |
| 8 | Buying | Purchase Order and Receipt before a bill, cash-bill exception; Frank approves above GHS 5,000; landed costs; supplier TINs | PIM script E | Nothing beyond the defaults |
| 9 | Users and roles | System Managers down to Frank plus one service account; buyers lose Item, price and stock-count editing; Accounts lead; least privilege; two-step sign-in once email works | PIM script F | Accounts lead, two Item maintainers, two Stock Managers |
| 10 | Outgoing email | One sending account; SPF, DKIM, DMARC; a way out for the worker server; staging sends to a test mailbox only | New | Provider (Gmail or Brevo) and address |
| 11 | Insights | Own site on the Insights server; read-only database user without salary or personal HR data; dashboards: sales and margin by shop, VAT by month, stock value by shop, till over/short | New, with the infrastructure work | Nothing now |
| 12 | Server hardening | SSH keys only, root password sign-in off; firewall 22/80/443, database and workers private; Dokploy behind two-step sign-in; automatic security updates; failed sign-ins blocked; strong Administrator password | New, with the infrastructure work | Frank's own key added first |

Payroll is prepared, not switched on (accountant, salary details, Tier 2 trustee).

## Decisions for Frank

1. E-VAT: is CETECH in GRA's mandatory group; start onboarding.
2. The till's tax fix on production ahead of the other steps.
3. The company TIN.
4. Outgoing email provider and address (recommended: Brevo).
5. Names: Accounts lead, cashiers, price editors, Item maintainers, Stock Managers, remaining System Managers.
6. Shops and stock: Machine Shop, Item Group to shop, Live in Market ownership, the web shop's warehouses.
7. Books start date (recommended 1 Jan 2027) and the opening stock count.
8. The production window for each batch (recommended: a Sunday).

Everything else follows Frank's 11 Dec 2026 "yes to every default" of the 78 set-up questions.
