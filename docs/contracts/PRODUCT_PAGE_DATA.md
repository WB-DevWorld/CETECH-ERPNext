# Product page data: what each part of the page needs, and where it comes from

What ERPNext, the PIM and the Commerce Bridge hold and send for the CETECH shop's product page design ("International Dreams"). The owner asked on 24 December 2026 that every team accounts for every item on the page, also for what is missing.

**The shared matrix is the storefront team's:** [Complicated-Storefront issue 121](https://github.com/WB-DevWorld/Complicated-Storefront/issues/121). Our answers go there, by its row numbers. This page is the source behind them, and its row numbers are its own.

**VERIFIED** on 24 December 2026 by reading the code of the PIM (0.31.0), the Bridge (0.26.1, and its `main` for what is Built), CETECH_Medusa's `main` and the storefront's new theme (branch `claude/project-thread-4s2bwe`). Rows marked **Medusa** or **Storefront** are our reading of those teams' code. Those teams correct their own rows.

How the fields look exactly is in the Bridge's [MEDUSA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/MEDUSA.md). Where the two differ, that page wins.

## How to read it

| State | Means |
|---|---|
| **Live** | In the Bridge that production runs. It arrives as soon as the product is approved and sent |
| **Staging** | In the Bridge's release for staging, behind a switch that is off |
| **Built** | Merged and tested, off by default, and not in a release yet. Rows 4, 7, 10, 14, 30 and 61 are under one box, Send Product Page Details |
| **To build** | No code yet. A field name in this state is a proposal |
| **Fill in** | The place for it exists and is mostly empty. The business enters it |
| **Other team** | Not ours |

- **How it gets there:** a person approves the product in the PIM. The Bridge sends it to Medusa every hour, or at once with **Send products now**. A changed stock figure follows within about a minute. The storefront reads Medusa's store API and never calls ERPNext or the PIM.
- **An empty value is left out or sent empty.** The page then hides that part. Nobody fills it with an example.
- **A field that is there can still be empty.** With its box on, each field goes for every product, also when the PIM holds nothing for it.
- **Matlao reads all of a product's metadata in its list** and asked us to keep it short. On a server both shops share, its team agrees before a box adds new fields.
- `metadata.*` is on the product unless the row says variant.

## 1. What the product is

| # | On the page | Owned by | The storefront reads | State | Still needed, and from whom |
|---|---|---|---|---|---|
| 1 | Product name | PIM, Localized Title | `title` | Live | Nothing |
| 2 | Web address | PIM, Web Path | `handle` | Live | Nothing |
| 3 | SKU | PIM, Store SKU of the offer | `variants[].sku`. The ERPNext item code is in variant `metadata.erpnext_item` | Live | The owner chooses which code customers see. The design's 49255 is not this product's number: see section 8 |
| 4 | Barcode (not in the picture) | ERPNext, Item Barcode | `variants[].barcode` | Built | Business: scan the maker's codes. A pack gets one only when its own unit has one in ERPNext, because Medusa takes each barcode once |
| 5 | Brand name | PIM, Brand | `metadata.cetech_brand` | Live, fill in | Business: many products have none |
| 6 | Brand logo | Nobody | Nothing | Other team | Storefront: a picture for a brand can be set in its dashboard. Business: the files, with permission |
| 7 | Model | PIM, Manufacturer Model | `metadata.cetech_model`, text or null | Built | Storefront: read it |
| 8 | Product number that never changes | PIM, Product Model Code | `external_id` | Live | Nothing |
| 9 | Breadcrumb and category | PIM, Primary and Additional Categories | `categories`, `metadata.cetech_category` | Staging | Medusa: open the category addresses to the Bridge's key (their issue 53). Business: agree the category tree |

## 2. Its words

| # | On the page | Owned by | The storefront reads | State | Still needed, and from whom |
|---|---|---|---|---|---|
| 10 | Short summary under the price | PIM, Short Description | `subtitle`, in the product's leading language | Built | Matlao: agree before it is switched on, because its contract with Medusa lists `subtitle` for its product card and page. Empty when a product has only a short text, which is then the `description`. The new theme uses the start of the description meanwhile |
| 11 | Description (Overview) | PIM, Long Description | `description`, HTML with the tags below | Live | Business: approve the words. Storefront: show the tags below |
| 12 | Key features | PIM, Benefits | `metadata.cetech_key_features`, `{"en-GH": ["..."]}` | Built | Storefront: read it. The new theme takes the first list in the description instead; use the field first, and the list only without it, so nothing is said twice |
| 13 | Four highlights with drawings | PIM, the first specifications | `metadata.cetech_specifications` | Staging | Nothing new. The theme draws the first four specifications, so their order in the PIM's family decides |
| 14 | What it is for (Application) | PIM, Applications | `metadata.cetech_applications`, `["..."]`, in one language | Built | Storefront: read it. Until then a specification called Application works |
| 15 | Words for one country, or for this shop alone | PIM, Local Text | `metadata.cetech_local_texts` | Live | Nothing |
| 16 | Title and description for search engines | PIM, Search Title and Search Description | `metadata.cetech_search` | Staging, fill in | Business: approve the PIM's suggestions |
| 17 | Questions and answers (FAQ) for one product | Nobody | Nothing | Other team | Storefront: general questions as a page. We hold none for single products, and suggest none for the opening |

**The HTML in a description** (PIM D59, 24 December 2026; for texts written or changed from then on, older ones stay as they were until somebody changes them): `h2`, `h3`, `h4`, `p`, `br`, `strong`, `em`, `u`, `sub`, `sup`, `ul`, `ol`, `li`, `blockquote`, `a` (http, https, mailto, tel), `table` with `caption`, `thead`, `tbody`, `tfoot`, `tr`, `th` and `td`, and rarely `img` with an https address. The only style is `text-align`. No classes, scripts, fonts or colours. The PIM cleans it, and a storefront still puts it through its own list of allowed tags, because texts can reach a shop another way. A table needs a box that scrolls sideways on a phone. The page's title is the `h1`, so a description starts at `h2`. `subtitle` is always plain words, without tags.

## 3. Specifications

All of these are PIM attributes, sent together as `metadata.cetech_specifications`: a list of `{code, name, value, unit}` in the PIM's order. **State: Staging.** A new kind of specification needs no code: a person adds it in the PIM and puts it on the family.

| # | Row in the design | In the PIM | Still needed, and from whom |
|---|---|---|---|
| 18 | Brand, Model | Rows 5 and 7. Not attributes | Storefront: put them at the top of the table |
| 19 | Type | Attribute | Business: enter it |
| 20 | Connection type | Attribute | Business: enter it |
| 21 | Material | Attribute | Business: enter it from the label, never by eye |
| 22 | Application | Attribute, or row 14 | Business: enter it |
| 23 | Warranty | Attribute, for example Warranty: 2 years | Business: the length, who honours it and what it covers. ERPNext's own Warranty Period in days is not used |
| 24 | Colour | Attribute, or a choice when the product is sold in several | Business: enter it |
| 25 | Country of origin (not in the picture) | Attribute recommended. ERPNext's Item has a field too, which nothing reads | Business: enter it from the label |
| 26 | Headings between specifications | Attribute Group in the PIM | Built: `group` in words and `group_order` as a number, both null for none. Business: put each specification in its group |
| 27 | Filters on list pages | The same list | Storefront: built. They work once the list is sent |

## 4. Pictures and files

| # | On the page | Owned by | The storefront reads | State | Still needed, and from whom |
|---|---|---|---|---|---|
| 28 | Main picture and gallery | PIM, Product Media in its order | `thumbnail`, `images[].url` | Live | Business: most products have one picture and the design shows five |
| 29 | Zoom, and small sizes for phones | The shared picture store | `metadata.cetech_pictures[].sizes` | Staging | The owner: the storage bucket. Until then the storefront resizes the pictures itself |
| 30 | What a picture shows, in words | PIM, What the Picture Shows | `metadata.cetech_pictures[].alt` | Staging | Only sent with the picture store on. Without the picture store: `metadata.cetech_picture_words`, `{picture address: words}`, built |
| 31 | Pictures of the chosen colour or size | PIM, Versions It Shows | Variant: `metadata.cetech_variant_pictures` | Live | Nothing |
| 32 | Other pictures for this shop | PIM, choice for each shop | `metadata.cetech_media_by_channel` | Live | Nothing |
| 33 | Manuals and data sheets | PIM, documents | `metadata.cetech_documents[]`: `title`, `kind`, `url` | Live, fill in | Business: add them where the maker gives any |
| 34 | Videos | PIM, videos | `metadata.cetech_videos[]` | Live, fill in | As row 33 |

## 5. Price and buying

| # | On the page | Owned by | The storefront reads | State | Still needed, and from whom |
|---|---|---|---|---|---|
| 35 | Price now, with tax | ERPNext, the shop's price list | `variants[].calculated_price.calculated_amount` | Live | Medusa keeps one cedi price for all its shops, so Matlao and the CETECH shop can't differ |
| 36 | Currency | ERPNext price list, Medusa region | `calculated_price.currency_code` | Live (cedis) | Dollar prices wait for the dollar company and region |
| 37 | Price before, percent saved, red badge | ERPNext, a sale price list with a first and a last day | `calculated_price.original_amount`, and `price_list_type` `sale` | Built | Medusa: let the Bridge's key write sale lists (their issue 64, built, held). Business: real sales only |
| 38 | Retail bulk table | ERPNext, Pricing Rules with a Min Qty | `variants[].prices[]`: `amount`, `min_quantity`, `max_quantity` | Staging | Business: the steps. The storefront works out the percent |
| 39 | Wholesale price for a business | ERPNext, price list of the customer group | Medusa's price for a signed-in customer | Staging | Medusa: open customer groups and price lists. After the opening |
| 40 | Register for B2B | ERPNext, a Lead that sales staff approve | The storefront's own form | Built | Switched on after a trial |
| 41 | In stock, only a few left | ERPNext, stock less a buffer | `variants[].inventory_quantity`, `manage_inventory`, `allow_backorder` | Live, fill in | Business: count the stock |
| 42 | Order now, comes later | ERPNext, purchasing | Nothing | To build, if wanted | Not in the design. Goods without stock can't be bought |
| 43 | Choices such as size and colour | PIM, the family's variant dimensions | `options`, `variants[].options` | Live | Nothing |
| 44 | Boxes and packs | PIM, Sellable Offer | The choice "Pack size", variant `metadata.cetech_units_in_pack` | Staging | Medusa: count a pack and its single pieces together (their issue 63) |
| 45 | Quantity, Add to Cart, Buy Now | Medusa | Its basket | Other team | Built by the storefront |
| 46 | Wishlist, Compare | Storefront | Its own | Other team | Kept in the browser |
| 47 | Pieces sold | Medusa's orders | The storefront's own count | Other team | Storefront: being built, from real orders only. We send no figure |
| 48 | People viewing now | Storefront | Its own count of open pages | Other team | Storefront: being built, counted and never typed in |

## 6. The seller, delivery and trust

| # | On the page | Owned by | The storefront reads | State | Still needed, and from whom |
|---|---|---|---|---|---|
| 49 | Sold by CETECH Ghana | ERPNext Company, through the sales surface | `metadata.company_name`, later variant `metadata.cetech_sellers` | Live. Several sellers: Staging | Medusa: a sales channel for this shop that names `cetech` |
| 50 | Who owns the goods | ERPNext, Owning business of the Item | `metadata.owner_name` | Live | Not shown in the design |
| 51 | Address, directions, opening hours, phone, WhatsApp | The business | The storefront's shop settings | Other team | The owner confirms one version. ERPNext doesn't send it |
| 52 | Google rating, number of customers | The business | The storefront's shop settings | Other team | The owner gives the source, or the page leaves it out |
| 53 | Delivery choices and what they cost | Medusa now, Delivery HQ later | Medusa's shipping options | Other team | The owner confirms the prices for this shop. We only carry the chosen one to the order |
| 54 | Fee paid to the rider | Medusa, a choice of its own | Its shipping option ending in `-delivery-rider` | Other team | Medusa: built, not on a server. The Bridge takes such an order as it is (tested by us) |
| 55 | Delivery by city | Delivery HQ | Nothing | Other team | Delivery HQ is built and not yet deployed |
| 56 | Weight and packed size, for delivery prices | PIM, Offer Logistics | Variant: `weight`, `length`, `width`, `height`, `metadata.cetech_package` | Staging, fill in | Business: weigh and measure the packed goods |
| 57 | Handling: fragile, battery, flammable, may go abroad | PIM, family and pack | `metadata.cetech_handling` | Staging, fill in | Business: answer it for each family |
| 58 | Returns, warranty terms, checked before dispatch | The business | The storefront's pages | Other team | Returns: how many days each shop gives is decision [BD-60](../business/DECISION_REGISTER.md) (an earlier rule of 72 hours is replaced). What happens with faulty or wrong goods is open. Warranty terms and the check before dispatch: the owner |
| 59 | Payment marks | Medusa and Paystack | Medusa's payment providers | Other team | Show only what the live account takes |
| 60 | Rating and reviews | Storefront | Its dashboard | Other team | Real buyers only |
| 61 | You May Also Need | PIM, chosen by a person | `metadata.cetech_related`, `{"needs": [external_id, ...]}` | Built | Business: pick the products under "Goes well with" in the PIM. The list can name a product this shop doesn't have; the page leaves it out. Without a list the theme shows products of the same category |

## 7. What is missing: six answers for each

| # | Missing | In another system? | Readable today? | New field needed? | Bridge work? | Kept up by the business? | Who does it |
|---|---|---|---|---|---|---|---|
| 4 | Barcode | ERPNext, where scanned | No | No, Medusa has one | Done, not released | Yes | Bridge, then shop staff |
| 7 | Model | PIM | No | Metadata only | Done, not released | Yes | Bridge, then storefront |
| 9 | Category | PIM | On staging, off | No | Done | Yes | Medusa opens the address |
| 10 | Short summary | PIM | No | No, Medusa has one | Done, not released | Yes | Bridge, then storefront |
| 12 | Key features | PIM | Not yet | Metadata only | Done, not released | Yes | Storefront reads it, shop staff write them |
| 14 | Application | PIM | No | Metadata only | Done, not released | Yes | Bridge, then storefront |
| 19 to 25 | Values of the specifications | On labels, and partly in the present website's text | On staging, off | No | Done | Yes | Shop staff |
| 26 | Groups of specifications | PIM | No | No | Done, not released | Yes | Shop staff |
| 37 | Sale price | ERPNext | No | No | Done, not released | Yes | Medusa opens it, the owner decides sales |
| 38 | Bulk prices | ERPNext | On staging, off | No | Done | Yes | The owner decides the steps |
| 47, 48 | Sold, viewing | Medusa's orders, the shop's visits | No | No | None | No | Storefront |
| 51, 52, 58 | Shop facts and rules | The present website, where pages disagree | No | In the storefront's settings | None | Yes | The owner, then storefront |
| 55 | Delivery by city | Delivery Engine | No | One calculated choice at Medusa (their issue 56) | Later, places and sizes | Yes | Delivery Engine and Medusa |
| 60 | Reviews | None that we found | No | No | None | No | Storefront |
| 61 | Goes-with products | PIM, empty until a person picks | No | Done, not released | Done, not released | Yes | Shop staff |

Also asked for in issue 121, and not shown in the design:

| Asked for | What we hold | Answer |
|---|---|---|
| Name of the product's family | PIM, `family_name` in the approved copy | Made for staff. Not sent: the page uses the type or the category |
| Safety notes | Documents: safety data sheet, manual, installation guide (row 33). No field for short notes | A document or a specification |
| Customs code | ERPNext's Item has a box that neither the PIM nor the Bridge reads | Not planned until goods are sold abroad |
| Smallest amount and step | PIM, on the offer and in the approved copy | Sent as variant `metadata.cetech_order_rule`, `{"min": 1, "step": 1}`, once Medusa's basket enforces it |
| End of a sale | ERPNext, the sale price list's last day | Built with row 37: variant `metadata.cetech_sale_ends`, a moment with its offset or null. It can name a sale that starts later or is over, so it is shown only while `calculated_price` is a sale and the moment is still to come |
| How it is sold: yard, pair, piece | ERPNext, the item's unit | Built with row 10: variant `metadata.cetech_unit`, exactly as ERPNext names it. The storefront leaves out a unit it has no customer's word for |
| Specifications in French | PIM, names in other languages | To build after the opening, as a field of its own |
| No longer made, and what took its place | PIM, Lifecycle Status. The successor: nowhere | Not planned for the opening. A product marked Discontinued or Archived, or no longer listed, leaves every sales channel, so its page ends |

## 8. The product in the design

The design shows the LONGTIME Quick-On LP gas regulator, model C70. We know it as **43289**. The design's SKU, 49255, is not in the shop's export of 22 December.

| In the design | What we really hold |
|---|---|
| Brand LONGTIME, model C70, Quick-On, high pressure type | On the box in the shop's own picture |
| 2 years warranty | In the website's text, which says it comes from the box. The words on the box in the picture are not clear, so a person checks the real box |
| Adjustable | Yes: the website's text gives 0 to 2 bar out, 0.3 to 16 bar in, at most 8 kg an hour, 20 mm inlet and 8 mm outlet |
| Colour silver and black | Seen in the picture |
| Material "Metal" | No source. From the label |
| "Durable and reliable", "ideal for home, commercial and industrial use" | Advertising words. A person decides |
| Five pictures | One. Four more have to be taken |
| Price before, bulk steps, 4.8 stars, 126 sold, 18 viewing | No source. Please never copy them into a real page |
| Hose, hose clips, leak spray | The shop's export has gas hoses and a hose clip. We found no leak spray |

A page for it is prepared for the PIM. It waits for the open facts above, a stock count and a person's approval, like every product.

## Changes

| Date | What |
|---|---|
| 24 Dec 2026 | First version |
| 24 Dec 2026 | The storefront team's issue 121 is the shared matrix. Its field names taken over in rows 10, 14 and 61, and its further questions answered in section 7 |
| 24 Dec 2026 | The Bridge's part of rows 4, 7, 10, 14, 26, 37 and 61, the end of a sale and the unit are merged. The storefront team accepted the names |
