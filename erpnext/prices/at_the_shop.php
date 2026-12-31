<?php
/**
 * Puts the samples of price_sheet.py on a WooCommerce shop, so that staff see what a customer sees.
 *
 *   wp eval-file at_the_shop.php look shop.json
 *   wp eval-file at_the_shop.php put  shop.json way_back.json [visible] [percent]
 *   wp eval-file at_the_shop.php undo way_back.json
 *
 * shop.json is what `price_sheet.py --for-shop` wrote. Only products whose SKU begins with SAMPLE- are touched.
 * They are private: signed-in shop staff see them, a visitor never does. With `visible` anybody who has the
 * link sees them, though no list, search or menu of the shop does: for a staging shop only.
 *
 * Which plugin gives the quantity prices, so that no product gets two discounts:
 *   - a product without a price for a wholesale group: one WoodMart Dynamic Discount, on this product only.
 *     WoodMart knows an amount or (`percent`) a percentage off each piece, no final price;
 *   - a product with one: B2BKing, for everybody and for the group. No WoodMart rule, because WoodMart gives
 *     its discount to everybody, and would take it off the wholesale price again.
 *
 * Nothing is sent to anybody, and no order is made.
 */

defined( 'ABSPATH' ) || exit;

$cetech_word = $args[0] ?? '';

if ( ! function_exists( 'cetech_samples_run' ) ) {

	function cetech_samples_run( $args ) {
		$word = $args[0] ?? '';
		if ( 'undo' === $word && ! empty( $args[1] ) ) {
			return cetech_samples_undo( cetech_samples_read( $args[1] ) );
		}
		if ( ! in_array( $word, array( 'look', 'put' ), true ) || empty( $args[1] ) || ( 'put' === $word && empty( $args[2] ) ) ) {
			WP_CLI::error( 'Say: look shop.json, or put shop.json way_back.json [visible] [percent], or undo way_back.json' );
		}
		$sheet = cetech_samples_read( $args[1] );
		$plan  = cetech_samples_plan( $sheet );
		if ( 'look' === $word ) {
			return $plan;
		}
		if ( file_exists( $args[2] ) ) {
			WP_CLI::error( $args[2] . ' is there already: it is the way back of an earlier run. Nothing done.' );
		}
		$more = array_slice( $args, 3 );
		return cetech_samples_put( $plan, $args[2], in_array( 'visible', $more, true ), in_array( 'percent', $more, true ) );
	}

	function cetech_samples_read( $file ) {
		$read = is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null;
		if ( ! is_array( $read ) ) {
			WP_CLI::error( "$file cannot be read. Nothing done." );
		}
		return $read;
	}

	/** B2BKing's groups at this shop: name => number. */
	function cetech_samples_groups() {
		$groups = array();
		foreach ( get_posts( array( 'post_type' => 'b2bking_group', 'post_status' => 'publish', 'numberposts' => -1 ) ) as $post ) {
			$groups[ $post->post_title ] = $post->ID;
		}
		return $groups;
	}

	function cetech_samples_plan( $sheet ) {
		if ( ( $sheet['currency'] ?? '' ) !== get_option( 'woocommerce_currency' ) ) {
			WP_CLI::error( 'The sheet is in ' . ( $sheet['currency'] ?? 'no currency' ) . ', this shop sells in ' . get_option( 'woocommerce_currency' ) . '. Nothing done.' );
		}
		// B2BKing names its groups to WordPress only in the admin pages, so its own class is asked for.
		$b2bking  = class_exists( 'B2bking' ) || class_exists( 'B2bkingcore' ) || post_type_exists( 'b2bking_group' );
		$woodmart = post_type_exists( 'wd_woo_discounts' );
		$groups   = $b2bking ? cetech_samples_groups() : array();
		$plan     = array();
		foreach ( $sheet['products'] as $product ) {
			if ( 0 !== strpos( $product['sku'], 'SAMPLE-' ) ) {
				WP_CLI::error( $product['sku'] . ' is not a sample. Nothing done.' );
			}
			$with     = $product['groups'] ? 'B2BKing' : ( count( $product['everyone'] ) > 1 ? 'WoodMart' : 'neither' );
			$problems = array();
			if ( 'WoodMart' === $with && ! $woodmart ) {
				$problems[] = "WoodMart's Dynamic Discounts are not switched on at this shop";
			}
			if ( 'B2BKing' === $with && ! $b2bking ) {
				$problems[] = 'B2BKing is not on this shop';
			}
			foreach ( $b2bking ? array_keys( $product['groups'] ) : array() as $name ) {
				if ( empty( $groups[ $name ] ) ) {
					$problems[] = "B2BKing has no group named $name";
				}
			}
			$id = wc_get_product_id_by_sku( $product['sku'] );
			if ( $id && ! get_post_meta( $id, '_cetech_sample', true ) ) {
				$problems[] = "product $id has this SKU and is not ours";
			}
			WP_CLI::log( sprintf( '%s  %s  quantity prices by %s%s', $product['sku'], $id ? "is product $id" : 'is new', $with, $problems ? '  ! left out: ' . implode( '; ', $problems ) : '' ) );
			$plan[] = array( 'product' => $product, 'id' => $id, 'with' => $with, 'groups' => $groups, 'problems' => $problems );
		}
		return $plan;
	}

	/** "5:310.00;20:300.00;" as B2BKing keeps the steps from ... pieces. */
	function cetech_samples_tiers( $steps ) {
		return implode( '', array_map( function ( $step ) { return $step[0] . ':' . $step[1] . ';'; }, $steps ) );
	}

	/** The steps above one piece as WoodMart keeps them: an amount or a percentage off each piece. */
	function cetech_samples_woodmart_rules( $steps, $percent ) {
		$one   = (float) $steps[0][1];
		$above = array_slice( $steps, 1 );
		$rules = array();
		foreach ( $above as $at => $step ) {
			$off     = round( $one - (float) $step[1], 2 );
			$rules[] = array(
				'_woodmart_discount_rules_from'       => (string) $step[0],
				'_woodmart_discount_rules_to'         => isset( $above[ $at + 1 ] ) ? (string) ( $above[ $at + 1 ][0] - 1 ) : '',
				'_woodmart_discount_type'             => $percent ? 'percentage' : 'amount',
				'_woodmart_discount_amount_value'     => $percent ? '' : (string) $off,
				'_woodmart_discount_percentage_value' => $percent ? (string) round( $off / $one * 100, 4 ) : '',
			);
		}
		return $rules;
	}

	/** WoodMart keeps its rules aside, and looks again only when they are gone from there. */
	function cetech_samples_woodmart_looks_again( $rule ) {
		delete_transient( 'wd_all_discounts_post_ids' );
		delete_transient( 'wd_transient_discounts_rule_' . $rule );
	}

	function cetech_samples_put( $plan, $file, $visible, $percent ) {
		$made = array();
		$keep = function ( $id ) use ( &$made, $file ) {
			// Written after each new record, so that a run that stops half way can be taken back too.
			$made[] = $id;
			if ( false === file_put_contents( $file, wp_json_encode( array( 'made' => $made ) ) ) ) {
				wp_delete_post( $id, true );
				WP_CLI::error( "$file cannot be written. Stopped." );
			}
		};
		foreach ( $plan as $line ) {
			if ( $line['problems'] ) {
				continue;
			}
			$sheet   = $line['product'];
			$product = $line['id'] ? wc_get_product( $line['id'] ) : new WC_Product_Simple();
			$product->set_sku( $sheet['sku'] );
			$product->set_name( $sheet['name'] );
			$product->set_short_description( 'A sample for staff. It cannot be delivered.' );
			$product->set_regular_price( $sheet['everyone'][0][1] );
			$product->set_status( $visible ? 'publish' : 'private' );
			$product->set_catalog_visibility( 'hidden' );
			$product->set_reviews_allowed( false );
			$product->update_meta_data( '_cetech_sample', 1 );
			if ( 'B2BKing' === $line['with'] ) {
				$product->update_meta_data( 'b2bking_product_pricetiers_group_b2c', cetech_samples_tiers( array_slice( $sheet['everyone'], 1 ) ) );
				foreach ( $sheet['groups'] as $name => $steps ) {
					$number = $line['groups'][ $name ];
					$product->update_meta_data( "b2bking_regular_product_price_group_$number", $steps[0][1] );
					$product->update_meta_data( "b2bking_product_pricetiers_group_$number", cetech_samples_tiers( array_slice( $steps, 1 ) ) );
				}
			}
			$id = $product->save();
			if ( ! $line['id'] ) {
				$keep( $id );
			}
			if ( 'WoodMart' === $line['with'] ) {
				$rule = (int) get_post_meta( $id, '_cetech_sample_rule', true );
				if ( ! $rule || ! get_post( $rule ) ) {
					$rule = wp_insert_post( array( 'post_type' => 'wd_woo_discounts', 'post_status' => 'draft', 'post_title' => $sheet['sku'] . ' (sample for staff)' ), true );
					if ( is_wp_error( $rule ) ) {
						WP_CLI::error( 'WoodMart rule for ' . $sheet['sku'] . ': ' . $rule->get_error_message() );
					}
					$keep( $rule );
					update_post_meta( $id, '_cetech_sample_rule', $rule );
				}
				update_post_meta( $rule, '_cetech_sample', 1 );
				update_post_meta( $rule, '_woodmart_rule_type', 'bulk' );
				update_post_meta( $rule, 'discount_rules', cetech_samples_woodmart_rules( $sheet['everyone'], $percent ) );
				update_post_meta( $rule, 'discount_condition', array( array( 'comparison' => 'include', 'type' => 'product', 'query' => (string) $id, 'product-type-query' => 'simple' ) ) );
				update_post_meta( $rule, 'woodmart_discount_priority', '1' );
				update_post_meta( $rule, 'discount_quantities', 'individual_product' );
				// Published last: a rule without its condition must never be in use, not even for a moment.
				wp_update_post( array( 'ID' => $rule, 'post_status' => 'publish' ) );
				cetech_samples_woodmart_looks_again( $rule );
			}
			WP_CLI::log( $sheet['sku'] . ': ' . get_permalink( $id ) );
		}
		WP_CLI::success( count( $made ) . ' records made. The way back is in ' . $file . '. Empty the page cache.' );
		return $made;
	}

	function cetech_samples_undo( $back ) {
		$gone = 0;
		foreach ( array_reverse( $back['made'] ?? array() ) as $id ) {
			if ( ! get_post_meta( $id, '_cetech_sample', true ) ) {
				WP_CLI::warning( "$id is not a sample any more, or gone. Left." );
				continue;
			}
			wp_delete_post( $id, true );
			cetech_samples_woodmart_looks_again( $id );
			++$gone;
		}
		WP_CLI::success( "$gone records of the samples are gone." );
		return $gone;
	}
}

if ( '' !== $cetech_word ) {
	cetech_samples_run( $args );
}
