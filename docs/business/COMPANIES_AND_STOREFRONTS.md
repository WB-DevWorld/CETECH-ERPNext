# Companies and storefronts

Who sells, who supplies, through which shop, and what that means for a product's codes. State of the decisions on 2 January 2027; what is set up on a live system is not said here. Decided in [ADR-0011](../adr/0011-shop-company-sells.md) and [ADR-0014](../adr/0014-several-sellers-of-one-product.md); BD numbers are in the [register](DECISION_REGISTER.md).

## The companies

| Company | What it is for | Sells to customers | Supplies | State |
|---|---|---|---|---|
| **Consolidated Businesses** | The shop company. Sells in its own name at the shared till and online, in cedis. Fulfils and delivers | Yes: shared till, Matlao | | Decided. Two businesses are cost centres of it: Matlao WareHouse Sorter and Waterhouse Company |
| **CETECH Ghana** | Hardware, paint and more, with several shops as cost centres. Owns every item copied from the old production | Yes: its own till, its own WooCommerce shop, the CETECH web shop, and directly on Matlao | Consolidated Businesses, Intl Buyers Company | Decided and in use |
| **FLAIROC** | A business with books of its own and a web shop of its own | Yes: its own WooCommerce shop and its own shop at Medusa (BD-75) | Consolidated Businesses | Decided. Both shops being prepared |
| **KingSales, Matlao Supplier, Majestic Mane, DesignJenius, Fullfix, Cosmic Electronics** | Businesses with books of their own | Not today. Each may get a shop of its own later | Consolidated Businesses, with a right of return | Decided. Their books start on 1 January 2027; see gap G-02 |
| **Intl Buyers Company** | The same as Consolidated Businesses, in US dollars | Yes, on Matlao and online | | Decided. Not set up |
| **BPA CETECH GLOBAL LTD** | Sells the plans of the Matlao app | Yes, plans only | | Decided |

More companies will come. Nothing may be built for a fixed list.

## The storefronts

| Storefront | Engine | Sold by | Currency | Built and run by |
|---|---|---|---|---|
| Shared till in the shop | ERPNext's own till | Consolidated Businesses | Cedis | Us |
| CETECH Ghana's till | ERPNext's own till | CETECH Ghana | Cedis | Us |
| CETECH Ghana's web shop | WooCommerce | CETECH Ghana | Cedis | The shop's team; our Bridge connects it |
| FLAIROC's web shop | WooCommerce | FLAIROC | Dollars | As above |
| Matlao | Medusa | Several companies in one basket with one payment | Cedis; dollars later | The Matlao and Medusa teams |
| CETECH web shop (new), to open in January 2028 (BD-56) | Medusa | CETECH Ghana to customers in Ghana; Intl Buyers Company to the others (BD-54) | Cedis; US dollars | The storefront team and the Medusa team |
| FLAIROC's second web shop (new, BD-75) | Medusa, on the same storefront platform as the new CETECH web shop | FLAIROC | Cedis, to Ghana first; other currencies later | The storefront team and the Medusa team |
| More WooCommerce and Medusa shops | Both | Any company | Any | Wanted. Shopify and Adobe Commerce are named as later kinds of shop; nothing is built for them |

**A shop does not belong to one company's goods.** The owner's requirement of 19 December 2026: any storefront may sell goods of several connected companies or cost centres, and each product keeps the company it belongs to. Medusa can do this in our code, behind a switch that is off, and its own half has been in place since 28 December. A WooCommerce connection knows one company only (gap G-03).

## How they belong together

```mermaid
flowchart LR
  SUP["KingSales, Matlao Supplier, Majestic Mane,<br/>DesignJenius, Fullfix, Cosmic Electronics"] -->|supply| CB["Consolidated Businesses<br/>(cedis)"]
  FL["FLAIROC"] -->|supplies| CB
  CG["CETECH Ghana"] -->|supplies| CB
  CG -->|supplies| IB["Intl Buyers Company<br/>(dollars)"]
  CB --> TILL["Shared till"]
  CB --> MAT["Matlao (Medusa)"]
  IB --> MAT
  CG --> MAT
  CG --> NEXT["New CETECH web shop (Medusa)"]
  IB --> NEXT
  CG --> OWNT["Its own till"]
  CG --> WOO1["CETECH Ghana's shop (WooCommerce)"]
  FL --> WOO2["FLAIROC's shop (WooCommerce)"]
  FL --> NEXTF["FLAIROC's second shop (Medusa)"]
```

- **Owner and seller are two facts.** Each item has one owner (D31). Several companies may sell it (ADR-0014).
- **The currency decides the seller** between a company that sells in cedis and Intl Buyers Company. Our systems never look at the customer's country. Which currency a customer is shown is the shop's matter: Matlao and the new CETECH shop go by the customer's country (BD-55).
- **Goods that pass between companies** pass through ERPNext's own inter-company documents, exact to the smallest coin.
- **A basket with goods of two companies** is paid once. It becomes one order for each company, and the company that was paid owes the other its part.

## Four codes, and what each is for

The most misunderstood subject of the project. The same item can be sold by several companies, on one shop or on several.

| Code | Says | How many | Given by |
|---|---|---|---|
| **Item code** | Which thing on the shelf | One per item, the same for every company | The PIM, or ERPNext for older items |
| **PIM code of the version** | Which size and colour of which product | One per version, the same for every company | The PIM |
| **Company SKU** | **Which company is selling it.** The code that tells the same item of two companies apart | One for each company that sells the item, for good (D73) | The PIM, from the same counter |
| **The shop's own number** | Which record at that shop | One per shop | The shop |

The rule, in the owner's words of 31 December 2026: the PIM SKU is used "to differentiate the same items sold by different companies on the same or different storefronts" (given before on 18 and 26 December). So:

1. The SKU a customer, a label or an order shows is the **selling company's** SKU, in every shop of every kind.
2. No code says anything by itself: no company, no colour, no pack (D21, D32). The prefix is the same for all.
3. A code is given by the system and never typed, changed or used again.

**The code follows rule 1 behind switches that start off** (gap G-01): for a WooCommerce shop **Send Each Company's SKU** (Bridge 0.40.0), for a Medusa shop its first step, which is on at the Medusa staging store. The WooCommerce half is not on staging yet. Do not put codes on a live shop in bulk before it is proven there.

## Settings

Each company has its own set. A storefront, a location, a market or a country changes only what differs. For a connected shop ERPNext's administrators have the final say; a shop that is not connected is run by its own ([how it works](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/COMPANY_SETTINGS.md)). Ordering and paying are always open; hours and closed days change only the preparation, the choices of delivery and the promised day.
