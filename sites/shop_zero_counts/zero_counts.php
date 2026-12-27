<?php
/**
 * Products that show "Add to cart" at a WooCommerce shop and cannot be bought, because their stock is
 * counted and the count is 0 while they still stand as in stock. README.md says when to use which word.
 *
 *   wp eval-file zero_counts.php look
 *   wp eval-file zero_counts.php soldout <file for the way back> [how many at most]
 *   wp eval-file zero_counts.php uncount <file for the way back> [how many at most]
 *   wp eval-file zero_counts.php undo    <the same file>
 *
 * "look" changes nothing. The others write each product's old values into the file before they change it.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_zero_counts' ) ) {

	/** The products and choices a visitor sees as in stock, counted, with nothing left and no back orders. */
	function cetech_zero_counts() {
		global $wpdb;
		return array_map(
			'intval',
			$wpdb->get_col(
				"SELECT p.ID FROM {$wpdb->posts} p
				LEFT JOIN {$wpdb->posts} main ON main.ID = p.post_parent AND p.post_type = 'product_variation'
				JOIN {$wpdb->postmeta} counted ON counted.post_id = p.ID AND counted.meta_key = '_manage_stock' AND counted.meta_value = 'yes'
				JOIN {$wpdb->postmeta} status ON status.post_id = p.ID AND status.meta_key = '_stock_status' AND status.meta_value = 'instock'
				LEFT JOIN {$wpdb->postmeta} stock ON stock.post_id = p.ID AND stock.meta_key = '_stock'
				LEFT JOIN {$wpdb->postmeta} later ON later.post_id = p.ID AND later.meta_key = '_backorders'
				WHERE p.post_status = 'publish'
					AND ( p.post_type = 'product' OR ( p.post_type = 'product_variation' AND main.post_status = 'publish' ) )
					AND CAST( COALESCE( NULLIF( stock.meta_value, '' ), '0' ) AS DECIMAL(18,4) ) <= 0
					AND COALESCE( later.meta_value, 'no' ) = 'no'
				GROUP BY p.ID ORDER BY p.ID"
			)
		);
	}

	/** Whether a product counts the stock of its choices. Such a one is listed and never changed here. */
	function cetech_counts_for_its_choices( $product ) {
		return $product->is_type( 'variable' );
	}

	/** A product as in stock again although its count is 0. WooCommerce's own saving never leaves it so. */
	function cetech_call_it_in_stock( $id ) {
		global $wpdb;
		update_post_meta( $id, '_stock_status', 'instock' );
		$wpdb->update( $wpdb->prefix . 'wc_product_meta_lookup', array( 'stock_status' => 'instock' ), array( 'product_id' => $id ) );
		wp_remove_object_terms( $id, 'outofstock', 'product_visibility' );
		clean_post_cache( $id );
		wc_delete_product_transients( $id );
		$main = wp_get_post_parent_id( $id );
		if ( $main && 'product_variation' === get_post_type( $id ) ) {
			WC_Product_Variable::sync_stock_status( $main );
			wc_delete_product_transients( $main );
		}
	}

	function cetech_change_zero_counts( $what, $file, $most ) {
		if ( file_exists( $file ) ) {
			WP_CLI::error( "$file is there already. Give a new name, so that an earlier way back is not lost." );
		}
		$out = fopen( $file, 'x' );
		if ( ! $out ) {
			WP_CLI::error( "$file cannot be written, so nothing was changed." );
		}
		$changed = 0;
		foreach ( cetech_zero_counts() as $id ) {
			if ( $most && $changed >= $most ) {
				break;
			}
			$product = wc_get_product( $id );
			if ( ! $product || cetech_counts_for_its_choices( $product ) ) {
				continue;
			}
			$before = array(
				'id'     => $id,
				'what'   => $what,
				'stock'  => $product->get_stock_quantity( 'edit' ),
				'low'    => $product->get_low_stock_amount( 'edit' ),
			);
			// Written first: a run that is cut off can be taken back as far as it came.
			if ( ! fwrite( $out, wp_json_encode( $before ) . "\n" ) || ! fflush( $out ) ) {
				WP_CLI::error( "$file cannot be written any more. $changed products were changed; stopped here." );
			}
			if ( 'soldout' === $what ) {
				$product->set_stock_status( 'outofstock' );
			} else {
				$product->set_manage_stock( false );
				$product->set_stock_status( 'instock' );
			}
			$product->save();
			++$changed;
			if ( 0 === $changed % 100 ) {
				WP_CLI::log( "$changed done" );
				wp_cache_flush_runtime();
			}
		}
		fclose( $out );
		return $changed;
	}

	function cetech_undo_zero_counts( $file ) {
		$lines = file_exists( $file ) ? file( $file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) : false;
		if ( ! $lines ) {
			WP_CLI::error( "$file is not there or holds nothing." );
		}
		$back = 0;
		$left = 0;
		foreach ( $lines as $line ) {
			$was     = json_decode( $line, true );
			$product = is_array( $was ) ? wc_get_product( $was['id'] ) : null;
			if ( ! $product ) {
				++$left;
				continue;
			}
			// Somebody counted it, or changed it otherwise, since: their word stands.
			$as_we_left_it = 'soldout' === $was['what']
				? $product->get_manage_stock( 'edit' ) && $product->get_stock_quantity( 'edit' ) <= 0 && 'outofstock' === $product->get_stock_status( 'edit' )
				: ! $product->get_manage_stock( 'edit' ) && 'instock' === $product->get_stock_status( 'edit' );
			if ( ! $as_we_left_it ) {
				++$left;
				continue;
			}
			if ( 'uncount' === $was['what'] ) {
				$product->set_manage_stock( true );
				$product->set_stock_quantity( $was['stock'] ?? 0 );
				$product->set_low_stock_amount( $was['low'] ?? '' );
				$product->save();
			}
			cetech_call_it_in_stock( $was['id'] );
			++$back;
		}
		return array( $back, $left );
	}
}

$words = $args ?? array();
$what  = $words[0] ?? 'look';
$file  = $words[1] ?? '';

if ( 'look' === $what ) {
	$found = cetech_zero_counts();
	$mains = 0;
	WP_CLI::log( 'number;SKU;name' );
	foreach ( $found as $id ) {
		$product = wc_get_product( $id );
		if ( ! $product ) {
			continue;
		}
		$main   = cetech_counts_for_its_choices( $product );
		$mains += $main ? 1 : 0;
		WP_CLI::log( sprintf( '%d;%s;%s%s', $id, $product->get_sku( 'edit' ), str_replace( ';', ',', $product->get_name() ), $main ? ' (counts for its choices: change it by hand)' : '' ) );
	}
	WP_CLI::success( sprintf( '%d products and choices show Add to cart and cannot be bought, %d of them count for their choices. Nothing was changed.', count( $found ), $mains ) );
} elseif ( in_array( $what, array( 'soldout', 'uncount' ), true ) && $file ) {
	$changed = cetech_change_zero_counts( $what, $file, absint( $words[2] ?? 0 ) );
	WP_CLI::success( sprintf( '%d changed (%s). The way back is in %s. Empty the shop\'s page cache now.', $changed, 'soldout' === $what ? 'sold out until somebody counts them' : 'sold without a count', $file ) );
} elseif ( 'undo' === $what && $file ) {
	list( $back, $left ) = cetech_undo_zero_counts( $file );
	WP_CLI::success( "$back are as they were. $left were changed by somebody since and were left alone." );
} else {
	WP_CLI::error( 'Say look, or soldout, uncount or undo with a file name.' );
}
