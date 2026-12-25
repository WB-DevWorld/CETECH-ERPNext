# Interfaces: what can be called

<!-- Made by scripts/make_reference.py. Do not edit by hand. -->

Read from the code of `cetech_pim` 0.34.0 at `6fd311eb`; `cetech_commerce_bridge` 0.28.1 at `ba03a817`. This is what `main` holds, which can be newer than what a site runs.

Three kinds of door, from the code. **They are not a public API for outside systems.** The web methods serve the apps' own screens, over Frappe's `/api/method/<path>`, and each checks the rights of the signed-in person. Outside systems meet the Bridge through the agreements listed in [contracts](../contracts/README.md) and [CONNECTIONS.md](../CONNECTIONS.md).

## The PIM's public surface: 49 names in `cetech_pim.api`

The only part of the PIM another app may import (ADR-0005).

| Name | Lives in | Takes | What it does |
|---|---|---|---|
| `CONTRACT_VERSION` | `cetech_pim.publication` |  |  |
| `FORBIDDEN_SECRET_KEYS` | `cetech_pim.publication.contract` |  |  |
| `IMPORTED` | `cetech_pim.services.imported` |  |  |
| `OTHER_PICTURE_ROLE` | `cetech_pim.services.media` |  |  |
| `PRIMARY_IMAGE_ROLE` | `cetech_pim.services.media` |  |  |
| `REMOVAL_FLAG` | `cetech_pim.services.examples` |  |  |
| `ItemNotTakenIn` | `cetech_pim.services.imported` |  | An item could not be added to an imported product |
| `add_product_picture` | `cetech_pim.services.media` | product_model, file, media_role | Place one uploaded picture on a product in a single step |
| `add_store_text_as_evidence` | `cetech_pim.services.imported` | product_model, text, source | Keep the store's present text as evidence on the product, where this PIM keeps evidence |
| `append_sync_log` | `cetech_pim.publication.sync_log` | event_type, status, listing, external_instance, sales_surface, publication_snapshot, external_entity_type, external_id, payload_hash, idempotency_key, retryable, error_code, error_message, correlation_id |  |
| `approved_local_texts` | `cetech_pim.services.local_text` | product, sales_surface | The approved texts of a product for places in use, for one shop (`cetech_pim.api`) |
| `assert_no_secrets` | `cetech_pim.publication.contract` | payload | Reject credential-shaped keys |
| `broad_google_categories` | `cetech_pim.services.google_categories` | ids | Those of these Google category numbers that have categories below them, as a set of numbers |
| `canonical_json` | `cetech_pim.publication.canonical` | payload | Return UTF-8 canonical JSON with no incidental whitespace |
| `create_sku_with_item` | `cetech_pim.services.items` | product_model, variant_values, stock_uom, item_group, variant_label, enabled, barcode | Take a product in as new: make one PIM SKU and its ERPNext Item, all or nothing |
| `evaluate_publication_eligibility` | `cetech_pim.services.review` | listing_name | Say whether a listing is internally eligible |
| `family_variant_dimensions` | `cetech_pim.services.variants` | family_name | The family's variant dimensions, in the family's own order |
| `first_version_pictures` | `cetech_pim.services.version_pictures` |  | ``{PIM SKU: PIM Media Asset}``: the first shared picture that shows each item's own version |
| `goes_with` | `cetech_pim.services.goes_with` | products | ``{product: [product codes]}``, in the order a person gave them |
| `handling_answers` | `cetech_pim.services.logistics` | listings | ``{listing: {"fragile", "contains_battery", "flammable"}}``, each True, False or None (D55) |
| `has_main_picture` | `cetech_pim.services.media` | product_model |  |
| `imported` | `cetech_pim.services` |  |  |
| `index_exists` | `cetech_pim.install` | table, index_name |  |
| `is_not_yet_refined` | `cetech_pim.services.imported` | product_model | True while nobody has sent this imported product for review |
| `item_owner` | `cetech_pim.services.where_sold` | item_code | The Owning business of an ERPNext Item, where the site's set-up made that field; else None |
| `item_settings` | `cetech_pim.services.items` |  | What PIM Settings says about making Items |
| `lasting_ids` | `cetech_pim.services.lasting_ids` | listings | ``{listing: {"product", "version", "pack"}}``: the lasting id of each, or None where it has none |
| `latest_snapshot` | `cetech_pim.publication.snapshots` | listing |  |
| `mark_imported` | `cetech_pim.services.imported` | product_model, external_instance | Mark a product as taken in from this store and not yet refined |
| `may_be_sold_on` | `cetech_pim.services.where_sold` | product_model, sales_surface, owners | True when the PIM has no bar on this product for this sales surface |
| `media_for_shop` | `cetech_pim.services.shop_media` | product_model, sales_surface | What one shop shows of an approved product, for other apps (``cetech_pim.api``) |
| `normalize_slug` | `cetech_pim.services.content` | value | Return an ASCII web slug, or blank when the field was left empty |
| `payload_hash` | `cetech_pim.publication.canonical` | payload | Lowercase SHA-256 of the canonical JSON |
| `picture_descriptions` | `cetech_pim.services.media` | product_model | ``{asset_code: words}`` for the pictures of an approved product that were described |
| `plain_text` | `cetech_pim.services.content` | value |  |
| `primary_locale` | `cetech_pim.services.locales` |  |  |
| `record_external_identity` | `cetech_pim.publication.identity` | external_instance, internal_doctype, internal_name, external_id, external_entity_type, locale | Insert a mapping, or return the same one when it is repeated |
| `remove_item_made_by_pim` | `cetech_pim.services.items` | item_code | Remove an ERPNext Item the PIM made, for an undo of what made it |
| `safe_error_message` | `cetech_pim.publication.sync_log` | message | Keep a short summary |
| `sale_bar` | `cetech_pim.services.where_sold` | product_model, sales_surface, owners | Why this product may not be sold on this sales surface, in words for staff; None when it may |
| `sent_abroad` | `cetech_pim.services.logistics` | listings | ``{listing: "yes" \| "ask_first" \| "no" \| None}``: the pack's own answer, else its family's (D49) |
| `snapshot_is_current` | `cetech_pim.publication.snapshots` | snapshot | True when this capture still matches the eligible payload and approval revisions |
| `snapshot_metadata_readable` | `cetech_pim.publication.access` | row, user | Apply native snapshot permissions to metadata already loaded for this read |
| `snapshot_permission_row` | `cetech_pim.publication.access` | filters, order_by | Permission metadata for one publication snapshot, without its canonical payload |
| `specification_groups` | `cetech_pim.services.attributes` | attribute_codes, language | ``{attribute code: {"code", "name", "order"} \| None}``: the heading a specification stands under (D50) |
| `sync_log` | `cetech_pim.publication` |  |  |
| `table_exists` | `cetech_pim.install` | table |  |
| `take_in_item` | `cetech_pim.services.imported` | product_model, item_codes, variant_values, variant_label, enabled | Add one item to an imported product, with the store's codes for it tried in order |
| `written_with_ai` | `cetech_pim.services.ai.written` | product, texts | The names in `texts` (PIM Localized Content's fields: title, short_description, long_description, seo_title, meta_description) whose text was written with AI |

## PIM: 156 web methods

| Method | Takes | HTTP | Without signing in | What it does |
|---|---|---|---|---|
| `cetech_pim.itemproduct_pricing.engine.item_floors` | item_code | any | no | The Item form's table: its floors, and whether the person may use one as the price |
| `cetech_pim.itemproduct_pricing.engine.recalculate_all` |  | any | no | Settings button: work out every Item's floors again (in the background) |
| `cetech_pim.itemproduct_pricing.engine.use_floor_as_price` | floor | any | no | The Item form's "Use as the price": the floor becomes the Item Price of its price list |
| `cetech_pim.itemproduct_pricing.simple_price.selling_prices` | items | any | no | ``items``: ``[{"item_code", "label"}]`` |
| `cetech_pim.itemproduct_pricing.simple_price.set_selling_price` | item_code, price, seen | POST | no | Save the price a person typed, as ERPNext's Item Price, under the person's own rights |
| `cetech_pim.permissions.get_bin_details` |  | any | no |  |
| `cetech_pim.permissions.get_incoming_rate` |  | any | no |  |
| `cetech_pim.permissions.get_warehouse_details` |  | any | no |  |
| `cetech_pim.publication.snapshots.prepare_listing_snapshot` | listing | POST | no | Prepare or reuse the sealed catalogue snapshot for one saved Listing |
| `cetech_pim.publication.snapshots.prepare_listing_snapshots` | listings | POST | no | Prepare or reuse the sealed catalogue snapshot for several saved Listings in one step |
| `cetech_pim.services.ai.decisions.decide` | proposal, row, decision, value, unit, note | any | no | Accept, change or refuse one proposed value |
| `cetech_pim.services.ai.decisions.proposal_view` | proposal | any | no |  |
| `cetech_pim.services.ai.key_check.check` |  | POST | no | Check the saved key and model |
| `cetech_pim.services.ai.page.answer` | product, proposal, row, use, note | POST | no | Use one suggested value, or leave it out |
| `cetech_pim.services.ai.page.ask` | product | POST | no | Write suggestions from everything the product has: its pictures, documents and notes |
| `cetech_pim.services.ai.page.suggestions` | product | any | no | What waits for an answer on this product, and whether more can be asked for |
| `cetech_pim.services.ai.proposals.start_write_up` | product | any | no | Write a proposal for one product, from its page |
| `cetech_pim.services.ai.proposals.start_write_ups` | products | any | no | Write proposals for the products ticked in the product list |
| `cetech_pim.services.ai.proposals.write_up_state` | product | any | no | Asked before the question to write: are write-ups switched on, and what is ticked |
| `cetech_pim.services.ai.settings.spending_by_use` |  | any | no | This month's cost for each kind of work the AI does, for the settings page |
| `cetech_pim.services.attributes.unit_query` | doctype, txt, searchfield, start, page_len, filters | any | no | Units offered in a measurement's unit box: the attribute's own list, or every enabled unit |
| `cetech_pim.services.bulk_items.create_items` | product_model, rows, offer_label | any | no | Create one PIM SKU for each line, and with ``offer_label`` a one-unit offer for each |
| `cetech_pim.services.bulk_items.create_listings` | product_model, sales_surface, locale, audiences, sales_surfaces | any | no | Create a listing on each chosen sales surface for every enabled offer of the product that has none there |
| `cetech_pim.services.bulk_items.create_offers` | product_model, offer_label | any | no | Give each enabled item of the product that has no offer for one unit such an offer, called ``offer_label`` |
| `cetech_pim.services.bulk_items.read_item_table` | product_model | any | no | What the table needs to draw itself: the product's variant dimensions and how each is entered |
| `cetech_pim.services.check_in.add_photo` | check_in, slot, file | POST | no | Keep one uploaded photo |
| `cetech_pim.services.check_in.make_product` | check_in, product_name, product_family, brand, manufacturer_model, erp_item | POST | no | Make the product the person confirmed, and put its photos where they belong |
| `cetech_pim.services.check_in.read` | check_in | POST | no | Have the AI read the photos, in the background, within the limits in AI Settings |
| `cetech_pim.services.check_in.remove_photo` | check_in, photo | POST | no |  |
| `cetech_pim.services.check_in.same` | product_name, manufacturer_model, barcode | any | no | Goods the PIM or ERPNext already has that look like these, asked again as the person types |
| `cetech_pim.services.check_in.start` |  | POST | no | A new, empty check-in |
| `cetech_pim.services.check_in.state` | check_in | any | no | The page: what to photograph, what has been, and what was read |
| `cetech_pim.services.check_in.throw_away` | check_in | POST | no | Remove a check-in that is not wanted, with its photos |
| `cetech_pim.services.check_in.use_known_product` | check_in, product | POST | no | The goods are a product the PIM has |
| `cetech_pim.services.check_in.waiting` |  | any | no | Check-ins that are not products yet, for My Work: one's own first |
| `cetech_pim.services.check_in_many.make` | products | POST | no | Make a product of each confirmed row |
| `cetech_pim.services.check_in_many.overview` |  | any | no | The page: what may be done, the kinds of product, and the photos waiting to become products |
| `cetech_pim.services.check_in_many.rows` |  | any | no | The check-ins waiting, the person's own first, with what was read from each |
| `cetech_pim.services.check_in_measures.look_up` | barcode | any | no | The barcode as it is kept, and the goods that have it |
| `cetech_pim.services.check_in_measures.save_barcode` | check_in, barcode | POST | no |  |
| `cetech_pim.services.check_in_measures.save_sizes` | check_in, values | POST | no | Keep what was measured |
| `cetech_pim.services.deleting.delete_all_linked_docs` | docs, root_doctype, root_name | any | no |  |
| `cetech_pim.services.deleting.get_linked_docs_to_delete` | doctype, name | any | no |  |
| `cetech_pim.services.description_html.limits` |  | any | no | The lengths this site keeps to, and whether a longer text is refused |
| `cetech_pim.services.evidence.add_note` | product, text, source | any | no | Add a typed note as evidence |
| `cetech_pim.services.evidence.add_product_files` | product | any | no | Add each picture and document on the product as evidence |
| `cetech_pim.services.evidence.product_evidence` | product | any | no | The product's evidence, for the Write-up window on the product page |
| `cetech_pim.services.evidence.set_use_in_write_ups` | evidence, use | any | no | Tick or untick one row |
| `cetech_pim.services.examples.example_status` |  | any | no | What the Example products dialog shows: loaded or not, and which Items are still missing |
| `cetech_pim.services.examples.load_examples` |  | any | no | Create the example products |
| `cetech_pim.services.examples.remove_examples` |  | any | no | Delete the example products and everything made from them |
| `cetech_pim.services.external.read_store_system_choices` | current | any | no | What the System Code box offers: the declared kinds, and a saved record's own code |
| `cetech_pim.services.form_guidance.family_attribute_query` | doctype, txt, searchfield, start, page_len, filters | any | no | Link query for a new attribute row |
| `cetech_pim.services.form_guidance.read_listing_status` | name | any | no | Separate listing approval, product freshness, and combined preparation |
| `cetech_pim.services.form_guidance.read_review_guidance` | editorial_state, record_kind, is_new, name | any | no | Next review sentence for the signed-in roles |
| `cetech_pim.services.form_guidance.read_specification_guidance` | product_family, value_rows | any | no | Which required specifications have no answered row |
| `cetech_pim.services.from_items.groups` |  | any | no | The item groups that still have such Items, with how many, and the kind of product each suggests |
| `cetech_pim.services.from_items.make` | codes, product_family | POST | no | Start a draft product for each chosen Item or template |
| `cetech_pim.services.from_items.waiting` | search, item_group, start | any | no | ERPNext Items that no product has yet, found by code or name, in one item group or in all |
| `cetech_pim.services.goes_with.choose` | name, products | POST | no | Keep the whole list, in its order, and give the page back as it now stands |
| `cetech_pim.services.google_categories.choose_google_category` | product, category, reason, note, none_fits | POST | no | The person's own choice from the chooser: a category, or that none fits, with a note |
| `cetech_pim.services.google_categories.confirm_google_categories` | products | POST | no | Confirm the proposed Google category of each ticked product, each on its own |
| `cetech_pim.services.google_categories.confirm_google_category` | product | POST | no | The button Confirm Google category on a product |
| `cetech_pim.services.google_categories.propose_from_category_map` |  | POST | no | Propose the category map's Google category for every product that has none yet |
| `cetech_pim.services.google_categories.send_back_google_category` | product, note | POST | no | A PIM Manager does not take a broader category: the box is emptied and the note says why |
| `cetech_pim.services.google_chooser.browse` | parent | any | no | One level of the list: the categories below ``parent``, or the top of the list without one |
| `cetech_pim.services.google_chooser.exceptions` |  | any | no | Broader categories that wait for a PIM Manager, and what else is worth a look now and then |
| `cetech_pim.services.google_chooser.search` | text | any | no | End categories for what a person typed, in English or French; the best match first |
| `cetech_pim.services.google_chooser.suggestions` | product | any | no | Up to three end categories for a product, each with where it comes from |
| `cetech_pim.services.health.rebuild_catalogue_health` |  | any | no |  |
| `cetech_pim.services.health.refresh_product_model` | product_model | any | no |  |
| `cetech_pim.services.items.read_item_making` | product_model | any | no | What the SKU form needs to say whether the Item box may be left empty, and where the Item goes |
| `cetech_pim.services.kind_setup.add_choices` | attribute, labels | POST | no | Add choices to an attribute, one for each line |
| `cetech_pim.services.kind_setup.plan_versions` | code, product_family | any | no | What `set_up_versions` would change, one sentence each |
| `cetech_pim.services.kind_setup.read_choices` | attribute | any | no | The choices of one attribute, for its form |
| `cetech_pim.services.kind_setup.set_up_versions` | code, product_family | POST | no | Let this kind come in the versions the ERPNext template has |
| `cetech_pim.services.local_text.answer` | product, locale, box, use, place, shop | POST | no | Use one suggestion, or leave it out |
| `cetech_pim.services.local_text.approve` | product, locale, place, shop | POST | no |  |
| `cetech_pim.services.local_text.choices` | product, shop | any | no | The texts a product can have besides its main one, for the one picker on its page |
| `cetech_pim.services.local_text.save` | product, locale, changes, place, shop, seen | POST | no | Save the boxes the person changed and give the text back as it now stands |
| `cetech_pim.services.local_text.send` | product, locale, place, shop | POST | no | Send one text for checking, once it says something the wider text does not |
| `cetech_pim.services.local_text.send_back` | product, locale, place, reason, shop | POST | no | Send a text back with a reason, or take back one's own |
| `cetech_pim.services.local_text.suggest` | product, locale, place, shop | POST | no | Ask the AI for words for this place, in the background |
| `cetech_pim.services.local_text.text` | product, locale, place, shop | any | no | One text as the page shows it: what is written, and what an empty box shows instead |
| `cetech_pim.services.local_words_many.offer` |  | any | no | What the window asks: the places with their languages, and the shops |
| `cetech_pim.services.local_words_many.start` | products, locale, place, shop | POST | no | Ask for words for each product |
| `cetech_pim.services.logistics.set_handling_flags` | sellable_offer, contains_battery, flammable | any | no | For a PIM Reviewer, who may not change the rest of a pack's logistics: tick or untick the battery and flammable flags of one pack |
| `cetech_pim.services.long_sheets.long_sheet_state` | job | any | no | Where the signed-in person's long sheet stands, with its report once it is finished |
| `cetech_pim.services.media.add_product_document` | product_model, file, media_role | any | no | Place one uploaded PDF on a product as a manual, datasheet or other kind, in a single step |
| `cetech_pim.services.media.add_product_picture` | product_model, file, media_role | any | no | Place one uploaded picture on a product in a single step |
| `cetech_pim.services.media.add_product_video` | product_model, web_address | any | no | Place a video on a product by its web address, in a single step |
| `cetech_pim.services.media.describe_picture` | product_media, text | POST | no | Say in words what one picture shows |
| `cetech_pim.services.media.product_documents` | product_model | any | no | The documents and videos on a product and what can be added, for the product page |
| `cetech_pim.services.media.product_pictures` | product_model | any | no | The pictures on a product, main picture first, for the strip on the product page |
| `cetech_pim.services.media.remove_product_document` | product_media | any | no | Take one document or video off its product |
| `cetech_pim.services.media.remove_product_picture` | product_media | any | no | Take one picture off its product |
| `cetech_pim.services.media.replace_main_picture` | product_model, file | any | no | Put a new main picture in the place of the current one, in one step |
| `cetech_pim.services.media.use_product_document` | product_model, media_asset, media_role | any | no | Place a document the PIM already holds on one more product, in a single step |
| `cetech_pim.services.pack_sizes.read` | product | any | no | Each way each version is sold, with the size and weight of its pack |
| `cetech_pim.services.pack_sizes.save` | product, offer, values, every_version, seen | POST | no | Keep the size and weight of one pack, or of the same pack of every version |
| `cetech_pim.services.picture_copies.choose_white_background` | copy, decision | POST | no |  |
| `cetech_pim.services.picture_copies.decide_picture_copy` | copy, decision | any | no | Accept or refuse one cleaned copy |
| `cetech_pim.services.picture_copies.make_picture_copies` | product | any | no | Make a cleaned copy of each picture on the product that has none waiting |
| `cetech_pim.services.picture_copies.make_white_backgrounds` | product | POST | no | The button on the simple page |
| `cetech_pim.services.picture_copies.picture_copies` | product | any | no | The copies waiting beside their originals, for the window on the product page |
| `cetech_pim.services.product_export.export_sheet` | product_family | any | no | The products of one family as an Excel file, with how much is in it |
| `cetech_pim.services.product_import.check_sheet` | product_family, file_url, change | any | no | What an import of this sheet would do |
| `cetech_pim.services.product_import.import_sheet` | product_family, file_url, change | any | no | Save every product of the sheet whose lines are all in order |
| `cetech_pim.services.product_import.import_template` | product_family | any | no | The empty sheet for one family: its column headings, and how to fill them |
| `cetech_pim.services.product_import.template_file` | product_family, example | any | no | The sheet for one family as an Excel file: empty, or with its made-up lines |
| `cetech_pim.services.product_kinds.add_kind` | kind, used | POST | no | Make the family with its specifications and choices |
| `cetech_pim.services.product_kinds.compare_with_newest` | family | any | no | What the newest list asks for this family's kind, beside what the family asks now |
| `cetech_pim.services.product_kinds.preview_kind` | kind, used | any | no | What adding this kind would make |
| `cetech_pim.services.product_kinds.search_kinds` | text | any | no | Ready-made kinds that fit the words typed, best first |
| `cetech_pim.services.quality_findings.get_open_product_findings` | product_model | any | no |  |
| `cetech_pim.services.review.note_change_reason` | doctype, name, reason | any | no | Keep what has to change, for the Request Changes step the person takes next |
| `cetech_pim.services.search_phrases.add_many` | lines, language, source, read_on, country | POST | no | Keep pasted phrases |
| `cetech_pim.services.shop_media.choose` | name, surface, pictures, videos_and_documents, chosen | POST | no | Change what one shop shows of one product, and give the page back as it now stands |
| `cetech_pim.services.shop_media.choose_for_products` | products, surface, pictures, videos_and_documents | POST | no | The same choice for one shop on many products |
| `cetech_pim.services.shop_media.set_shared` | product_media, shared | POST | no | Put a picture, video or document in the shared set, or keep it for the shops that choose it |
| `cetech_pim.services.shop_media.shops_to_choose` |  | any | no | The shops, for the product list's Actions menu |
| `cetech_pim.services.simple.add_pack` | name, label, quantity, pack_unit | POST | no | Also sell every version of the product in a pack, such as a Box of 12 |
| `cetech_pim.services.simple.add_product` | product_name, product_family | POST | no | Start a product from the two things that cannot be guessed |
| `cetech_pim.services.simple.add_versions` | name, versions, sold_as, item_unit | POST | no | Add the versions of a product, each sold by the one, and offer them where the product already is |
| `cetech_pim.services.simple.change_item` | name, sku, erp_item | POST | no | Put another stock item behind a version that was linked to the wrong one (D62) |
| `cetech_pim.services.simple.choices` | kind, search, attribute | any | no | What a pick box offers, as ``[{"value", "label", "hint"}]`` |
| `cetech_pim.services.simple.give_to` | name, user, note | POST | no | Give a product to someone |
| `cetech_pim.services.simple.home` |  | any | no | The person's own work, in the order to do it, and what they may start |
| `cetech_pim.services.simple.kind_change` | name, product_family | any | no | What another kind of product would cost: the filled-in details it does not ask for (D62) |
| `cetech_pim.services.simple.make_changes` | name | POST | no | Open an approved product for changes |
| `cetech_pim.services.simple.make_main_picture` | product_media | POST | no | Make another picture of the product its main one |
| `cetech_pim.services.simple.make_ready_for_shops` | name | POST | no | Seal the approved listings, which is what the store app takes |
| `cetech_pim.services.simple.pass_product` | name | POST | no | One press by the person who checks or approves: every step forward they may take, product first |
| `cetech_pim.services.simple.people` |  | any | no | Who a product can be given to: everyone who may enter products |
| `cetech_pim.services.simple.product` | name | any | no | Everything the product page shows, from every record the product is kept in |
| `cetech_pim.services.simple.products` | search, stage, start | any | no | The product list: found by name, brand, maker's model or an item's code |
| `cetech_pim.services.simple.remove_version` | name, sku | POST | no | Take a version off a product that is still a draft (D62) |
| `cetech_pim.services.simple.save` | name, changes, seen | POST | no | Save the boxes the person changed, and give the whole page back as it now stands |
| `cetech_pim.services.simple.send_back` | name, reason | POST | no | Send the product and its listings back, saying once what has to change |
| `cetech_pim.services.simple.send_for_check` | name | POST | no | One press: the product and its listings go to the person who checks them |
| `cetech_pim.services.simple.set_place` | name, surface, on | POST | no | Offer the product in a place, or stop offering it there while it is still a draft there |
| `cetech_pim.services.size_drawings.make` | product | POST | no | Draw what is missing, take off what is out of date, and give the page's product back |
| `cetech_pim.services.sku.item_link_query` | doctype, txt, searchfield, start, page_len, filters | any | no | Items for the SKU form's ERPNext Item box: the code and the name, nothing else |
| `cetech_pim.services.sku.read_item_snapshot` | erp_item | any | no | Code, name, and stock unit of one Item, shown on the SKU form before it is saved |
| `cetech_pim.services.stop_selling.sell_again` | name, reason | POST | no | Take the stop away |
| `cetech_pim.services.stop_selling.shops_now` | name | any | no | Where the product stands at each shop now: the page asks again after a press |
| `cetech_pim.services.stop_selling.stop_selling` | name, reason | POST | no | Take the product off sale in every online shop |
| `cetech_pim.services.use_counts.add` | used | POST | no | A minute of use from one browser: `[[kind, what, detail, times], ...]` |
| `cetech_pim.services.variants.read_variant_dimensions` | product_model | any | no | The variant dimensions a SKU of this product should fill, for the SKU form |
| `cetech_pim.services.variants.variant_dimension_query` | doctype, txt, searchfield, start, page_len, filters | any | no | Link query for a new variant row: only the family's enabled variant dimensions |
| `cetech_pim.services.version_pictures.arrange` | name, order | POST | no | Put the product's pictures in this order, for every shop that shows the shared ones |
| `cetech_pim.services.version_pictures.mark` | product_media, versions | POST | no | Say which versions a picture shows: ``[{"attribute", "key"}]`` |
| `cetech_pim.services.voice_notes.add` | check_in, file, seconds | POST | no | Keep a recording |
| `cetech_pim.services.voice_notes.remove` | check_in | POST | no |  |
| `cetech_pim.services.voice_notes.save_words` | check_in, words | POST | no | The words as a person typed or corrected them |
| `cetech_pim.services.voice_notes.write_down` | check_in | POST | no | Have the words written down, in the background |

## Commerce Bridge: 82 web methods

| Method | Takes | HTTP | Without signing in | What it does |
|---|---|---|---|---|
| `cetech_commerce_bridge.commerce_bridge.doctype.accesslobby_settings.accesslobby_settings.addresses` |  | any | no | The three addresses AccessLobby is given for this site |
| `cetech_commerce_bridge.commerce_bridge.doctype.accesslobby_settings.accesslobby_settings.test_connection` |  | POST | no | Do both of AccessLobby's services answer this site? Uses the saved settings; signs nobody in |
| `cetech_commerce_bridge.commerce_bridge.doctype.bridge_map_line.bridge_map_line.send_products_here` | line | POST | no | A PIM Manager chooses this store category for its PIM category's products |
| `cetech_commerce_bridge.delivery_hq.preview.preview_masters` | kind | any | no | The set of ``kind`` as it would be sent, with products cut to the first 20 |
| `cetech_commerce_bridge.dispatch.board.make_run` | delivery_notes, driver | POST | no | A draft Delivery Trip for these Delivery Notes and this rider, with its link |
| `cetech_commerce_bridge.dispatch.board.new_link` | delivery_trip | POST | no | A new link for a run; the old one stops working |
| `cetech_commerce_bridge.dispatch.board.ready` |  | any | no | Packed orders that are on no open run yet, and the couriers the board offers |
| `cetech_commerce_bridge.dispatch.board.send_by_courier` | delivery_notes, courier | POST | no | A draft Shipment for each of these Delivery Notes with this courier |
| `cetech_commerce_bridge.dispatch.board.stop_link` | delivery_trip | POST | no | The run's link stops working now, such as when a phone is lost |
| `cetech_commerce_bridge.dispatch.cash.hand_in` | delivery_trip | POST | no | Make the run's draft Journal Entry for the cash handed in |
| `cetech_commerce_bridge.dispatch.rider.delivered` | run, delivery_note, code, cash | POST | **yes** |  |
| `cetech_commerce_bridge.dispatch.rider.view` | run | POST | **yes** |  |
| `cetech_commerce_bridge.erasing.erase` | doctype, name, seen, typed | POST | no | Blank this customer's details in the store app |
| `cetech_commerce_bridge.erasing.look` | doctype, name | any | no | What the store app holds about this customer, and what would be left |
| `cetech_commerce_bridge.google_feed.feed.make_feed_file` | feed | POST | no | The screen's button: make the file of one feed now |
| `cetech_commerce_bridge.medusa.comparison.compare_now` | store | POST | no | Start the comparison of one Medusa store in the background |
| `cetech_commerce_bridge.medusa.connection.test_connection` | name | POST | no | Try the connection now |
| `cetech_commerce_bridge.medusa.orders.bring_in_orders` | store | POST | no | Read the store's orders in the background |
| `cetech_commerce_bridge.medusa.orders.make_sales_orders` | names, store | POST | no | Make draft Sales Orders for these waiting parts, or for all of one store's |
| `cetech_commerce_bridge.medusa.products.send_products_now` | store, product, again | POST | no | Work out the products of one Medusa store now, or only ``product`` (a PIM Product Model) |
| `cetech_commerce_bridge.medusa.sale_prices.send_sale_prices_now` | store | POST | no | The button: work the sale prices out now |
| `cetech_commerce_bridge.medusa.stock.send_stock_now` | store | POST | no | Work out the stock figures of one Medusa store now |
| `cetech_commerce_bridge.medusa.tax_lines.send_tax_lines_now` | store | POST | no | Work out the tax lines of one Medusa store now |
| `cetech_commerce_bridge.medusa.trade_prices.preview_trade_prices` | store, client | any | no | What each trade group would get, worked out now and sent nowhere: for the staging trial |
| `cetech_commerce_bridge.medusa.trade_prices.send_trade_prices_now` | store | any | no | The button: work the trade prices out now |
| `cetech_commerce_bridge.paystack.check.check_order` | name | POST | no | Ask Paystack about one order now, on a person's press |
| `cetech_commerce_bridge.picture_store.cleaning.clean_up_now` |  | POST | no | The button on Picture Store: a round now, also of the stray files, however many there are |
| `cetech_commerce_bridge.picture_store.cleaning.delete_now` | name, also_ordered | POST | no | The button on a copy: delete it now, without the waiting days, when nothing uses it |
| `cetech_commerce_bridge.picture_store.cleaning.own_the_store` |  | POST | no | The button on Picture Store, after the site's address changed |
| `cetech_commerce_bridge.picture_store.copies.copy_linked_pictures` |  | POST | no | Ask for a copy of every picture that is only a link to a named website: the PIM's pictures and the ones ERPNext Items show |
| `cetech_commerce_bridge.picture_store.copies.show_copies_on_items` |  | POST | no | Make each ERPNext Item whose picture is a link show the copy instead, once it is there |
| `cetech_commerce_bridge.picture_store.copies.test_picture_store` |  | POST | no | Store a small text file and read it back from the public address |
| `cetech_commerce_bridge.picture_store.copies.try_again` | name | POST | no | Put a picture that failed back on the list, for the button on its record |
| `cetech_commerce_bridge.picture_store.take_down.allow_again` | name | POST | no | The way back, for a wrong press: the file is copied again and gets the same addresses |
| `cetech_commerce_bridge.picture_store.take_down.take_down` | name | POST | no | The button on a copy |
| `cetech_commerce_bridge.receiving.door.receive` | store | POST | **yes** | Take one request from a store |
| `cetech_commerce_bridge.receiving.inbox.set_aside` | name, note | POST | no | Leave a message alone for good, with the reason |
| `cetech_commerce_bridge.receiving.inbox.try_again` | name, note | POST | no | Give a message that stopped another round of attempts, starting now |
| `cetech_commerce_bridge.sending.outbox.cancel_change` | name, note | POST | no | Stop a change that has not gone out |
| `cetech_commerce_bridge.sending.outbox.confirm_arrival` | name, arrived, note, external_reference | POST | no | Settle a change nobody is sure about, after a person has looked at the store |
| `cetech_commerce_bridge.sending.outbox.try_again` | name, note | POST | no | Give a change that stopped another round of attempts, starting now |
| `cetech_commerce_bridge.sending.outbox.try_again_many` | names, note | POST | no | Try again now for many ticked changes at once, with one note |
| `cetech_commerce_bridge.sending.store_ids.settle_reference` | name, note | POST | no | A PIM Manager has looked into a reference that did not agree, and put it right or left it |
| `cetech_commerce_bridge.simple.home` |  | any | no | What needs this person, most urgent first |
| `cetech_commerce_bridge.simple.order` | name | any | no | One order on one page: where it stands, what to do now, who bought what |
| `cetech_commerce_bridge.simple.orders` | group, search, start | any | no | Orders, newest first: one group of the first page, or the ones whose number, customer or phone holds the words searched for |
| `cetech_commerce_bridge.simple.products` | search | any | no | Products by name or code, each with where it stands at every shop |
| `cetech_commerce_bridge.trade_requests.receive` |  | POST | no | The shop's request |
| `cetech_commerce_bridge.woocommerce.b2bking.read_groups_now` | store | POST | no | Read the store's B2BKing groups onto its connection |
| `cetech_commerce_bridge.woocommerce.b2bking.send_group_prices_now` | store | POST | no | Work out the group prices of one store now |
| `cetech_commerce_bridge.woocommerce.catalogue_import.check_again` | store | POST | no | Match every kept product of a store again, and list again what to tidy |
| `cetech_commerce_bridge.woocommerce.catalogue_import.start_import` | store | POST | no | Start reading one store's products in the background |
| `cetech_commerce_bridge.woocommerce.catalogue_import.stop_import` | run | POST | no | Ask a running import to stop after the page it is on |
| `cetech_commerce_bridge.woocommerce.comparison.compare_now` | store | POST | no | Start the comparison of one store now |
| `cetech_commerce_bridge.woocommerce.comparison.mark` | names, state, note | POST | no | Mark differences Seen or Resolved, with a note |
| `cetech_commerce_bridge.woocommerce.connection.test_connection` | name | POST | no | Try the connection now |
| `cetech_commerce_bridge.woocommerce.delivery.make_delivery_note` | name | POST | no | The draft Delivery Note of one store order's submitted Sales Order |
| `cetech_commerce_bridge.woocommerce.intake.confirm_map_lines` | names | POST | no | Confirm the suggestions on these map lines as they stand |
| `cetech_commerce_bridge.woocommerce.intake.confirm_matches` | names, pim_product | POST | no | Confirm the suggested PIM product for each of these store products, as one batch |
| `cetech_commerce_bridge.woocommerce.intake.leave_for_later` | names | POST | no | Set these store products aside, as one batch |
| `cetech_commerce_bridge.woocommerce.intake.suggest_matches` | store | POST | no | Suggest a PIM product for every main product waiting in the holding list |
| `cetech_commerce_bridge.woocommerce.intake.undo_batch` | batch | POST | no | Put every store product of the batch back as it was, and remove the store numbers it kept |
| `cetech_commerce_bridge.woocommerce.intake.update_map` | store | POST | no | Fill the map from the products brought in |
| `cetech_commerce_bridge.woocommerce.orders.accept_payment` | name, note | POST | no | A Sales Manager has checked this order's payment |
| `cetech_commerce_bridge.woocommerce.orders.bring_in_orders` | store | POST | no | Read the store's orders in the background |
| `cetech_commerce_bridge.woocommerce.orders.deal_with` | name, note | POST | no | A Sales Manager has dealt with an order that waited for a person |
| `cetech_commerce_bridge.woocommerce.orders.deal_with_many` | names, note | POST | no | Dealt With by Hand for many ticked orders at once, with one note |
| `cetech_commerce_bridge.woocommerce.orders.make_sales_orders` | names, store | POST | no | Make draft Sales Orders for these waiting orders, or for all of one store's |
| `cetech_commerce_bridge.woocommerce.plan_snapshots.capture_woocommerce_plan` | profile_name | any | no | Create or reuse the sealed capture for this profile's current inputs |
| `cetech_commerce_bridge.woocommerce.plan_snapshots.evaluate_woocommerce_plan_currentness` | capture_name | any | no | Return current or not-current with reason codes |
| `cetech_commerce_bridge.woocommerce.price_lines.read_price_rules` | store | POST | no | Read what the store holds about wholesale and quantity prices, and list it |
| `cetech_commerce_bridge.woocommerce.prices.send_prices_now` | store | POST | no | Work out the prices of one store now |
| `cetech_commerce_bridge.woocommerce.publishing.send_missing_categories` | profile_name | POST | no | Put the categories this product needs and the store lacks on the send list, parents first |
| `cetech_commerce_bridge.woocommerce.publishing.send_to_store` | profile_name | POST | no | Put this profile's product on the send list |
| `cetech_commerce_bridge.woocommerce.stock.send_stock_now` | store | POST | no | Work out the stock figures of one store now |
| `cetech_commerce_bridge.woocommerce.stops.stop_now` | store | POST | no | The button: take every stopped product off sale, however many |
| `cetech_commerce_bridge.woocommerce.take_in.take_in_as_new` | names | POST | no | Make each of these store products in the PIM as a new product, as one batch |
| `cetech_commerce_bridge.woocommerce.take_in.undo_take_in` | batch | POST | no | Remove what a Take In As New batch made, newest first, while none of it is in use |
| `cetech_commerce_bridge.woocommerce.take_in_imported.go_on` | run | POST | no | Take a stopped or failed run further, from the product after the last one it looked at |
| `cetech_commerce_bridge.woocommerce.take_in_imported.mark_dealt_with` | names, note | POST | no | A PIM Manager has dealt with these exceptions |
| `cetech_commerce_bridge.woocommerce.take_in_imported.start_take_in` | store, with_pictures | POST | no | Start taking every product of a store's holding list in as imported |
| `cetech_commerce_bridge.woocommerce.take_in_imported.stop_take_in` | run | POST | no | Ask a run to stop after the batch it is on |
