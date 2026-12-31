# Data model: every record type of the two apps

<!-- Made by scripts/make_reference.py. Do not edit by hand. -->

Read from the code of `cetech_pim` 0.43.0 at `56c01e95`; `cetech_commerce_bridge` 0.37.0 at `0f83f806`. This is what `main` holds, which can be newer than what a site runs.

What each record holds is in its own words, from the app's code. Records of ERPNext itself are not listed; which of them the apps read or change is in [ARCHITECTURE.md](../ARCHITECTURE.md), sections 4 and 7. How the records follow each other from product to order is in [DATA_FLOWS.md](../engineering/DATA_FLOWS.md).

**Kind:** *settings* is one record for the site, *row* lives inside another record, *submitted* is final once submitted, *record* is everything else. **Boxes** counts the fields that hold a value. **Links to** names the other record types it points at. **Changed by** names the roles that may write it, besides rows, which follow the record they are in.

## PIM: 72 record types

### Module ItemProduct Pricing

| Record type | Kind | Boxes | What it is | Links to | Changed by |
|---|---|---|---|---|---|
| Item Landed Cost | record | 19 | What one stock unit of an Item costs to bring in, part by part. The prices are worked out from it. | Company, Currency, Item | Accounts Manager, Purchase Manager, System Manager |
| ItemProduct Pricing Settings | settings | 6 | How the price floors of ItemProduct Pricing are used. | Company | Accounts Manager, System Manager |
| Price Floor | record | 16 | The lowest price of an Item on a price list, worked out from its landed cost and its pricing policy. Made and changed only by ItemProduct Pricing. | Company, Item, Price List, Pricing Policy |  |
| Price Floor Exception | submitted | 9 | A Pricing Approver's permission to sell an Item below its floor, down to a price, until a date. Saved by anyone who may ask; it counts only once a Pricing Approver submits it. | Item, Price List, User | Accounts Manager, Item Manager, Pricing Approver, Sales Manager, System Manager |
| Price History | record | 12 | Every change of a selling price or a landed cost: from what to what, who, when and why. Written by the system, never typed or changed. | User |  |
| Pricing Policy | record | 15 | The margins a business needs on its goods. Staff enter only the landed cost on an Item; the floors come from this. | Company, Item Group, Pricing Policy Price List, Sales Taxes and Charges Template | Accounts Manager, System Manager |
| Pricing Policy Price List | row | 3 | One price list a pricing policy works out floors for. | Price List |  |
| Purchase Cost | record | 6 | The latest cost of one stock unit of an Item, from the purchases of the business that owns it. Written by ItemProduct Pricing when its settings take the cost from purchases; never typed. | Company, DocType, Item |  |

### Module PIM

| Record type | Kind | Boxes | What it is | Links to | Changed by |
|---|---|---|---|---|---|
| PIM AI Prompt | record | 6 | The prompt library: ready-made wishes for the AI, each with a title and what it is used for. Staff choose one where they start the AI, and may add a sentence of their own. A prompt is added after the PIM's own rules and never replaces them. |  | PIM Manager, System Manager |
| PIM AI Proposal | record | 14 | What an AI provider proposed for one product, value by value, each naming its evidence. Nothing reaches the product until a person accepts it. | PIM AI Proposed Value, PIM AI Question, PIM AI Run, PIM Product Model, User | PIM Editor, PIM Manager, System Manager |
| PIM AI Proposed Value | row | 15 | One value an AI provider proposed for a product, the evidence it named, and the person's decision. | PIM Attribute, UOM, User |  |
| PIM AI Question | row | 3 | Something the evidence did not say. It stays empty on the product until a person finds the answer. |  |  |
| PIM AI Run | record | 24 | Each run shows which instructions were used, the provider and model, who started it and when, the tokens and the cost, and what came of each product. The PIM writes it; nobody changes it. | PIM AI Prompt, PIM AI Run Product, User |  |
| PIM AI Run Product | row | 13 | One product of a write-up run, with what it cost and what came of it. | PIM AI Proposal, PIM Check In, PIM Local Text, PIM Product Media, PIM Product Model |  |
| PIM AI Settings | settings | 16 | How the PIM asks an AI provider for write-ups and for refined pictures: the switches, the provider and its key, the prices and the spending limits. |  | PIM Manager, System Manager |
| PIM Application | record | 4 | Controlled vocabulary of what a product is used for. Not a category. |  | PIM Manager, System Manager |
| PIM Attribute | record | 12 | Reusable typed product attribute definition. | DocType, PIM Attribute Group, PIM Attribute Unit | PIM Manager, System Manager |
| PIM Attribute Group | record | 5 | Organises product attributes into stable catalogue groups. |  | PIM Manager, System Manager |
| PIM Attribute Option | record | 5 | One allowed value for a Select or Multi Select attribute. | PIM Attribute | PIM Manager, System Manager |
| PIM Attribute Unit | row | 1 | (no description in the code) | UOM |  |
| PIM Audience | record | 4 | Who a listing is for. Not a locale and not a sales surface. |  | PIM Manager, System Manager |
| PIM Category | record | 10 | CETECH internal catalogue taxonomy. Not an ERPNext Item Group. | PIM Google Category | PIM Manager, System Manager |
| PIM Check In | record | 29 | Photos of goods taken at check-in, before they are a product. Used on the page Start from photos. | PIM AI Run, PIM Check In Photo, PIM Product Family, PIM Product Model, UOM, User | PIM Editor, PIM Manager, System Manager |
| PIM Check In Photo | row | 5 | One photo of goods being checked in. | File |  |
| PIM Company SKU | record | 4 | The code one company sells one item under. The item itself keeps its one PIM code and its one ERPNext Item. | Company, PIM SKU | PIM Manager, System Manager |
| PIM Content Benefit | row | 2 | One structured benefit for a localized content record. |  |  |
| PIM Example Record | record | 3 | One row for each record the example products created. Remove example products deletes exactly these. |  |  |
| PIM External Entity Mapping | record | 9 | Instance-scoped external id. This record does not call the remote system. | Language, PIM External Instance | PIM Manager, System Manager |
| PIM External Instance | record | 8 | One copy of an External System, such as the staging store or the live store. Create its External System first. Saving this connects to nothing. | PIM External System | PIM Manager, System Manager |
| PIM External System | record | 5 | A kind of platform, such as WooCommerce. Not a site, an address or a password. Create this first, then an External Instance, then a Sales Surface. |  | PIM Manager, System Manager |
| PIM Family Attribute | row | 6 | Schema row linking one attribute to a product family. | PIM Attribute |  |
| PIM Family Media Requirement | row | 2 | Extra media required for products in one family. | PIM Media Role |  |
| PIM Google Category | record | 10 | Google's list of product categories, in English and in French, as Google publishes it. Loaded by the PIM from Google's own files; nobody changes it by hand. |  |  |
| PIM Listing | record | 32 | One sellable offer on one sales surface in one locale. Audiences are not a separate listing. | Language, PIM Listing Audience, PIM Sales Surface, PIM Sellable Offer, User, Workflow State | PIM Editor, PIM Manager, PIM Reviewer, System Manager |
| PIM Listing Audience | row | 1 | One audience on a listing. | PIM Audience |  |
| PIM Local Text | record | 27 | What is different in a product's text for one place and one language. It has its own check; the product's approval is not touched. | Language, PIM Place, PIM Product Model, PIM Sales Surface, User | PIM Editor, PIM Manager, System Manager |
| PIM Localized Content | record | 13 | Customer-facing copy for one product and one locale. Not a sales surface. | Language, PIM Content Benefit, PIM Product Model | PIM Editor, PIM Manager, System Manager |
| PIM Media Asset | record | 16 | Reusable media identity. The binary lives on Frappe File, or the source is an external URL that is not fetched. | File | PIM Editor, PIM Manager, System Manager |
| PIM Media Role | record | 9 | Controlled media placement role. The code is the identity, not the label. |  | PIM Manager, System Manager |
| PIM Name Translation | record | 6 | The name of a specification, a group of specifications, a choice, a unit or an offer in a language other than English, such as French. A listing in that language uses it; where there is none, the English name is used and the catalogue snapshot says so. | Language | PIM Editor, PIM Manager, System Manager |
| PIM Offer Logistics | record | 20 | Package size and gross weight of one sellable offer. This is not the ERPNext Item weight. | PIM Sellable Offer, UOM, User | PIM Editor, PIM Manager, System Manager |
| PIM Picture Copy | record | 19 | A copy of a product picture, offered beside the original: a cleaned copy made on the site (trimmed, set on a white square, resized), or a picture refined by AI. A person accepts or refuses each one, and the original is always kept. An accepted cleaned copy takes the original's place on the product; an accepted picture refined by AI is placed beside it. | File, PIM AI Run, PIM Media Asset, PIM Media Role, PIM Product Media, PIM Product Model, User | PIM Editor, PIM Manager, System Manager |
| PIM Place | record | 10 | A country, region or city that product text can be written for. | Country, PIM Required Locale | PIM Manager, System Manager |
| PIM Private Paper | record | 10 | Proof that a product may be sold, such as a brand's permission or a supplier's invoice. Never shown to customers and never sent to the AI provider. | Company, PIM Product Model, User | PIM Editor, PIM Manager, System Manager |
| PIM Product Application | row | 1 | One use assigned to a Product Model. | PIM Application |  |
| PIM Product Attribute Value | row | 18 | Typed value for one attribute on a product model. Multi Select uses one row per option. | PIM Attribute, PIM Attribute Option, UOM, User |  |
| PIM Product Category | row | 1 | Additional PIM Category placement for one Product Model. | PIM Category |  |
| PIM Product Evidence | record | 17 | What a write-up may be based on: a picture or a document of the product, the shop's present text, a note typed by staff or read by the AI, or the product's one source text. Ticked rows are sent to the AI provider; a source text only once a person has checked it. | File, PIM Media Asset, PIM Product Model, User | PIM Editor, PIM Manager, System Manager |
| PIM Product Family | record | 18 | Product-information schema for a family of products. | Cost Center, Item Group, PIM Family Attribute, PIM Family Media Requirement | PIM Manager, System Manager |
| PIM Product Goes With | row | 1 | One product a customer may also need with this one. | PIM Product Model |  |
| PIM Product Media | record | 11 | One placement of a media asset on a product in a role. Standalone so it can be queried, indexed, and reused. | PIM Media Asset, PIM Media Role, PIM Product Media Unit, PIM Product Media Version, PIM Product Model | PIM Editor, PIM Manager, System Manager |
| PIM Product Media Unit | row | 2 | A way of selling, such as Carton of 72, that a picture shows. |  |  |
| PIM Product Media Version | row | 4 | A value, such as Colour Red, that a picture shows. | PIM Attribute, PIM Attribute Option |  |
| PIM Product Model | record | 60 | The products of the catalogue. Each product has its items (SKUs) under it, one for each thing on the shelf. | Brand, Company, Cost Center, PIM Category, PIM External Instance, PIM Google Category, PIM Product Application, PIM Product Attribute Value, PIM Product Category, PIM Product Family, PIM Product Goes With, PIM Product Not Sold On, User, Workflow State | PIM Editor, PIM Manager, PIM Reviewer, System Manager |
| PIM Product Not Sold On | row | 2 | One sales surface a product is not sold on, and why. | PIM Sales Surface |  |
| PIM Publication Snapshot | record | 18 | Immutable approved catalogue payload for one Listing. This is not a published channel state. | Language, PIM External Instance, PIM Listing, PIM Product Model, PIM Sales Surface, PIM Sellable Offer, User |  |
| PIM Quality Issue | record | 13 | One current or historical quality finding. The quality engine updates it; users do not type the status. | DocType, PIM Attribute, PIM Quality Rule | System Manager |
| PIM Quality Rule | record | 9 | Enabled catalogue-quality check. The evaluator key selects application code and is not executable text. |  | PIM Manager, System Manager |
| PIM Required Locale | row | 1 | One language every product needs its text in. | Language |  |
| PIM Required Media Role | row | 2 | One globally required media role. | PIM Media Role |  |
| PIM Sales Surface | record | 17 | A place where offers are sold, such as the web store or the shop counter. Three short forms, in this order: first an External System, then an External Instance, then the Sales Surface. All three are under Channels. | Country, Language, PIM External Instance, PIM Surface Audience, PIM Surface Business Not Sold | PIM Manager, System Manager |
| PIM Search Phrase | record | 7 | What people really type when they look for goods, by language and country, with where it was read. The AI uses the ones that fit a product. | Country, Language | PIM Editor, PIM Manager, System Manager |
| PIM Sellable Offer | record | 17 | A package or unit in which one PIM SKU can be sold. Not a stock identity, variant, barcode, or price. | PIM SKU, UOM | PIM Editor, PIM Manager, System Manager |
| PIM Settings | settings | 29 | Settings of the catalogue: its languages, the pictures and documents every product needs, the review rule and ERPNext Items. | Company, Item Group, Language, PIM Required Locale, PIM Required Media Role, UOM | PIM Manager, System Manager |
| PIM Shop Media | record | 5 | What one shop shows of one product's pictures, videos and documents, where it differs from the shop's usual. | PIM Product Model, PIM Sales Surface, PIM Shop Media Choice | PIM Editor, PIM Manager, System Manager |
| PIM Shop Media Choice | row | 3 | One picture, video or document chosen for one shop. | PIM Product Media |  |
| PIM SKU | record | 14 | PIM enrichment link between a product model and one ERPNext Item. | Item, PIM Product Attribute Value, PIM Product Model, UOM | PIM Editor, PIM Manager, System Manager |
| PIM SKU Logistics | record | 8 | Physical dimensions of one stock identity. ERPNext Item weight is shown read-only. | PIM SKU, UOM | PIM Editor, PIM Manager, System Manager |
| PIM Surface Audience | row | 1 | One audience allowed on a sales surface. | PIM Audience |  |
| PIM Surface Business Not Sold | row | 2 | One business whose goods are not sold on a sales surface, and why. | Company |  |
| PIM Sync Log | record | 18 | Local integration ledger. A row records a preflight, snapshot, or identity write. A Sent to Store row records a change that a store has confirmed to the store app. The PIM itself sends nothing. | PIM External Instance, PIM Listing, PIM Publication Snapshot, PIM Sales Surface |  |
| PIM Use Count | record | 6 | How often a page, report or button of the PIM and the apps beside it was used on one day, and by how many people. No names and no content. |  |  |

## Commerce Bridge: 58 record types

### Module Commerce Bridge

| Record type | Kind | Boxes | What it is | Links to | Changed by |
|---|---|---|---|---|---|
| AccessLobby Link | record | 6 | Which AccessLobby person opens which ERPNext user. Each member of staff makes their own; delete one to take the connection away. | User |  |
| AccessLobby Session | record | 10 | Each sign-in made with AccessLobby, open or ended. The store app fills this in. Ended ones are removed after 30 days. | User |  |
| AccessLobby Settings | settings | 6 | Lets staff sign in with AccessLobby, the companies' own sign-in service, beside their password. Off until ticked. How to set it up: docs/SIGN_IN.md. |  | System Manager |
| Bridge Alerts | settings | 5 | Whether PIM Managers are told when something needs them, and what was counted last time. |  | PIM Manager, System Manager |
| Bridge B2BKing Group | row | 5 | One B2BKing group of a store, with the ERPNext Customer Group and the price list it is paired with. | Customer Group, Price List |  |
| Bridge Closed Day | row | 3 | One day on which a company, or one storefront, location, market or country of it, is closed, or is open although the level above is closed. |  |  |
| Bridge Company Settings | record | 11 | A company's settings, and what one storefront, location, market or country of it keeps differently. The whole company's record is the default everywhere. A record for one place holds only what differs there: everything else follows the company by itself. The page Company Settings shows them together and says where each value comes from. | Bridge Closed Day, Bridge Market, Bridge Setting Value, Bridge Settings Level, Company, Country, Sales Channel, Warehouse | PIM Manager, System Manager |
| Bridge Customer Request | record | 31 | A customer asked for goods we could not give them: who asked, for what, and where they want it. It leads to ERPNext's own Material Request, which stays the buying document (docs/CUSTOMER_REQUESTS.md). | Company, Customer, Item, Material Request, PIM External Instance, PIM Product Model, UOM, User, Warehouse | Purchase Manager, Purchase User, Sales Manager, Sales User, Stock Manager, Stock User, System Manager |
| Bridge Delivery Choice | row | 5 | One delivery or pick-up choice a shop offers its customers in one country or place, in words. It holds no price. |  |  |
| Bridge Delivery Set-up | record | 11 | What one shop offers its customers for delivery and pick-up in one country, or in one region or town of it, in words. The delivery system keeps the areas, the prices and the rules: nothing here prices a delivery, and nothing here is sent to a shop. A set-up counts once it is enabled, holds at least one choice and a person has checked it. | Bridge Delivery Choice, Country, PIM External Instance, User | PIM Manager, System Manager |
| Bridge Difference | record | 15 | One difference the regular comparison found between a store and what the store app and the PIM hold. A PIM Manager looks, puts it right, and marks it. | Bridge Import Run, Bridge Store Product, DocType, PIM External Instance, User |  |
| Bridge Dispatch Run | record | 7 | One rider's run, as a Delivery Trip, with its link and each drop's delivery code and cash (CETECH-ERPNext ADR-0013). Made from the Dispatch Board. | Bridge Dispatch Run Stop, Delivery Trip, Driver, Journal Entry | System Manager |
| Bridge Dispatch Run Stop | row | 11 | (no description in the code) | Customer, Delivery Note, Payment Entry, User |  |
| Bridge Dispatch Settings | settings | 16 | Packing and delivering customer orders (CETECH-ERPNext ADR-0013): the fulfilment plan of each paid order, the dispatch board and the rider page. Everything is off until ticked here. | Account, Address, Company, Vehicle, Warehouse | System Manager |
| Bridge Erasure | record | 8 | Each time a customer's details were erased from the store app because the customer asked: who did it, when, and how many records. It never says whose. | User |  |
| Bridge Handling Attempt | record | 9 | One attempt to deal with an incoming message, with what came of it. Written by the incoming list and never changed. | Bridge Incoming Message |  |
| Bridge Import Run | record | 22 | One reading of a store's products into the holding list. Reads only. | PIM External Instance, User |  |
| Bridge Incoming Message | record | 29 | One message from a store, kept until it has been dealt with. Written by the incoming list, not by hand. | PIM External Instance, User |  |
| Bridge Intake Batch | record | 11 | One approval of several store products at once: matches confirmed, or left for later. It can be undone. | Bridge Intake Batch Item, Bridge Take-In Run, PIM External Instance, User |  |
| Bridge Intake Batch Item | row | 10 | One store product in an intake batch, and what it was before. | Bridge Store Product, PIM External Entity Mapping, PIM Product Model |  |
| Bridge Intake Exception | record | 17 | What Take in as imported could not read into the PIM, kept as the store wrote it, with the reason, for a person. | Bridge Intake Batch, Bridge Map Line, Bridge Store Product, Bridge Take-In Run, PIM External Instance, PIM Product Model, PIM SKU, User |  |
| Bridge Map Line | record | 17 | One category, attribute or brand as a store has it, and the PIM record it becomes. Filled from the products brought in; a PIM Manager confirms or corrects it. | Brand, PIM Attribute, PIM Category, PIM External Instance, PIM Product Family, User | PIM Manager, System Manager |
| Bridge Market | record | 15 | A market: the country and currency stores sell in, and the company, warehouses, price lists and tax they use. A store belongs to a market when its Store Connection names it; its stores are listed under Connections on its form. | Account, Bridge Stock Warehouse, Company, Cost Center, Country, Currency, Price List, Sales Region, Sales Taxes and Charges Template, Warehouse | System Manager |
| Bridge Medusa Channel | row | 7 | A sales channel of a Medusa store, the Sales Channel its orders are tagged with in ERPNext, and the PIM sales surface that says what may be sold in it. | PIM Sales Surface, Sales Channel, User, Warehouse |  |
| Bridge Medusa Sale | record | 5 | One sale at a Medusa store: the price list the Bridge made there for one shop and all its sale prices with the same first and last day. Made by the Bridge; the prices themselves are in ERPNext's Price List for Sale Prices. | PIM External Instance | System Manager |
| Bridge Medusa Seller | row | 6 | In one sales channel of a Medusa store: a company, the PIM sales surface whose products it sells there, and the price list it sells them from. | Company, Currency, PIM Sales Surface, Price List, Warehouse |  |
| Bridge Medusa Surface | row | 2 | A PIM Sales Surface of a Medusa store, and the ERPNext Company that sells what is listed on it. | Company, PIM Sales Surface |  |
| Bridge Medusa Trade Group | row | 7 | (no description in the code) | Customer Group, Price List |  |
| Bridge Outgoing Change | record | 34 | One change waiting to go to a store, or already sent. Written by the send list, not by hand. | DocType, Language, PIM External Instance, User |  |
| Bridge Payment Account | row | 3 | The account a store's payment method is paid into, for draft Payment Entries. | Account, Mode of Payment |  |
| Bridge Picture Copy | record | 18 | One approved picture or document and the addresses of its public copies. Made by the store app. | PIM Media Asset, User |  |
| Bridge Picture Store | settings | 15 | Where approved product pictures are copied, so that shops load them from fast public storage and not from this site. |  | System Manager |
| Bridge Product Delivery | record | 6 | The seller's wish for how one product reaches customers of one shop, where it differs from the shop's delivery set-up. It holds no price and no rule: the delivery system keeps those. | PIM External Instance, PIM Product Model | PIM Manager, System Manager |
| Bridge Product Feed | record | 21 | A product file in Google's format, made from the approved listings of one sales surface, with the price from an ERPNext price list and availability from stock. The file is only made here and downloaded. Nothing is sent to Google, and nothing in ERPNext is changed. | Bridge Product Feed Line, Bridge Stock Warehouse, Currency, Language, PIM Sales Surface, Price List, User | PIM Manager, System Manager |
| Bridge Product Feed Line | row | 7 | One listing in the last product file made: in the file, in it with problems, or left out, and why. | PIM Listing |  |
| Bridge Send Attempt | record | 10 | One attempt to send an outgoing change, with what came of it. Written by the send list and never changed. | Bridge Outgoing Change |  |
| Bridge Setting Value | row | 3 | One setting as a company keeps it, or as one storefront, location, market or country keeps it differently. A setting with no line follows the level above. |  |  |
| Bridge Settings Level | row | 1 | One of the four levels at which a company's setting may differ, in the order in which they win when two disagree. |  |  |
| Bridge Shared Payment | row | 11 | In one sales channel of a Medusa store: the company that takes the payments, another company that sells there, and the two accounts that show what the first owes the second. | Account, Company |  |
| Bridge Shop Number | row | 2 | Which ERPNext Item a product or choice of a WooCommerce shop is, by its number at the shop. | Item |  |
| Bridge Stock Hold Back | row | 2 | Units of each item of one PIM family kept back from what a store may sell. | PIM Product Family |  |
| Bridge Stock Warehouse | row | 1 | One warehouse whose stock a store shows. | Warehouse |  |
| Bridge Store Connection | record | 135 | How the store app reaches one store: the store's key, kept encrypted, and the last test. Only a System Manager may enter or change a key. | Account, Bridge B2BKing Group, Bridge Market, Bridge Medusa Channel, Bridge Medusa Seller, Bridge Medusa Surface, Bridge Medusa Trade Group, Bridge Payment Account, Bridge Shared Payment, Bridge Shop Number, Bridge Stock Hold Back, Bridge Stock Warehouse, Company, Cost Center, PIM External Instance, Price List, Sales Channel, User, Warehouse | System Manager |
| Bridge Store Customer | record | 10 | Which ERPNext Customer a customer of a store is, by the customer number the store gives them. Kept by the store app, so that a customer who changes their email at the store keeps one Customer. | Bridge Store Order, Customer, PIM External Instance |  |
| Bridge Store Order | record | 70 | One order from a store, as the store has it, and the draft Sales Order made from it. | Bridge Outgoing Change, Company, Cost Center, Currency, Customer, Delivery Note, Journal Entry, PIM External Instance, Payment Entry, Sales Order, User, Warehouse |  |
| Bridge Store Price Line | record | 15 | One wholesale price, quantity price or price rule a store holds, as the last reading found it, beside what ERPNext holds. The store app only reads these; a person decides what to change, in ERPNext or at the store. | Customer Group, Item, PIM External Instance |  |
| Bridge Store Product | record | 39 | One product or variation as a store has it, brought in by an import to be matched to the PIM. Changes nothing in the PIM, in ERPNext or at the store. | Bridge Import Run, Bridge Intake Batch, DocType, Item, PIM External Instance, PIM Product Model |  |
| Bridge Take-In Run | record | 26 | One run of Take in as imported: every product of a store's holding list made a draft PIM product, a batch at a time, with what could not be read listed. | Bridge Store Product, PIM External Instance, User |  |
| Bridge Trade Customer | record | 7 | Which customer at a Medusa store is which ERPNext Customer, for trade prices. Made when a Customer is made from a trade request, or typed by sales staff who checked it; never from an email alone. | Bridge Trade Request, Customer, PIM External Instance | Sales Manager, System Manager |
| Bridge Trade Request | record | 18 | A business asked the shop for a trade account. Made by the shop through the Bridge (docs/TRADE_PRICES.md); never typed here. | Customer, Lead, PIM External Instance |  |
| Delivery HQ Origin | row | 5 | (no description in the code) | Warehouse |  |
| Delivery HQ Settings | settings | 2 | Delivery HQ, the one delivery authority (CETECH-ERPNext ADR-0012): which warehouses it is told about, and a preview of what would be sent. Nothing is sent from this version. | Delivery HQ Origin | System Manager |
| PIM WooCommerce Plan Snapshot | record | 19 | Captured for review; publication not approved | Language, PIM External Instance, PIM Product Model, PIM Sales Surface, PIM WooCommerce Plan Snapshot Source, PIM WooCommerce Publication Profile, User |  |
| PIM WooCommerce Plan Snapshot Source | row | 2 | (no description in the code) | PIM Publication Snapshot |  |
| PIM WooCommerce Profile Listing | row | 1 | (no description in the code) | PIM Listing |  |
| PIM WooCommerce Publication Profile | record | 9 | How one product on one WooCommerce surface is grouped. This is not a remote product and it stores no credentials. | Language, PIM External Instance, PIM Product Model, PIM Sales Surface, PIM WooCommerce Profile Listing | PIM Manager, System Manager |
| Sales Channel | record | 2 | Where a customer placed the order: the shop till, the desk, the CETECH web store, the Matlao app. Not the shop or business that earns the sale (that is the cost centre, from the Item) and not where the goods are kept (that is the warehouse). ERPNext's accounting dimension on Sales Channel puts it on every ledger line beside the cost centre, so profit and loss can be read by channel and by shop. Its store connections are listed under Connections on its form. |  | System Manager |
| Sales Region | record | 1 | A place where sales are made, such as Ghana, Nigeria or Togo, so that ERPNext's accounts can show revenue, cost and profit for each place. A market names its Sales Region, and the store app puts it on the draft Sales Orders it makes for that market's stores. Its markets are listed under Connections on its form. |  | System Manager |
