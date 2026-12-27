<?php
/**
 * Asks a WooCommerce shop what its basket really charges for the products of a sheet, for a guest and for a
 * buyer of each wholesale group, one piece below each step and at the step, and holds it against the sheet.
 *
 *   wp eval-file charged_at_the_shop.php <shop.json> [guest]
 *
 * Nothing is kept: no order, no account, no basket. The program calls itself once for each quantity,
 * because WoodMart gives a product its discount only the first time a page counts the basket. For a group
 * that call has as_a_buyer.php, where an administrator counts as a member of the group for its length.
 * With "guest" the groups are left out. README.md says when to use it.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_charged_run' ) ) {

	/** A basket that leaves nothing behind. */
	function cetech_charged_basket() {
		add_filter( 'woocommerce_persistent_cart_enabled', '__return_false' );
		// The basket is held for a visitor, who reads the front of the shop and not its admin pages.
		WC()->frontend_includes();
		wc_load_cart();
		remove_action( 'shutdown', array( WC()->session, 'save_data' ), 20 );
	}

	/** What the basket charges for one piece when so many are in it, or the words of the refusal. */
	function cetech_charged_each( $id, $pieces ) {
		$cart = WC()->cart;
		$cart->empty_cart();
		wc_clear_notices();
		$cart->add_to_cart( $id, $pieces );
		$cart->calculate_totals();
		// The basket holds this one line. Its key is not asked for: WoodMart gives the line another one.
		$lines = $cart->get_cart();
		$line  = reset( $lines );
		if ( ! $line ) {
			$said = wc_get_notices( 'error' );
			return 'refused: ' . ( $said ? wp_strip_all_tags( $said[0]['notice'] ) : 'no reason given' );
		}
		$total = (float) $line['line_total'] + ( wc_prices_include_tax() ? (float) $line['line_tax'] : 0 );
		return $total / $pieces;
	}

	/** One, one below each step, each step, and twice the last. */
	function cetech_charged_pieces( $steps ) {
		$pieces = array( 1 );
		foreach ( array_slice( $steps, 1 ) as $step ) {
			$pieces[] = (int) $step[0] - 1;
			$pieces[] = (int) $step[0];
		}
		$pieces[] = 2 * end( $pieces );
		$pieces   = array_values( array_unique( array_filter( $pieces ) ) );
		sort( $pieces );
		return $pieces;
	}

	function cetech_charged_should_be( $steps, $pieces ) {
		$price = 0;
		foreach ( $steps as $step ) {
			$price = $pieces >= $step[0] ? (float) $step[1] : $price;
		}
		return $price;
	}

	/** The steps of a product for one kind of buyer: '' is a guest. */
	function cetech_charged_steps( $product, $buyer ) {
		return '' === $buyer ? $product['everyone'] : ( $product['groups'][ $buyer ] ?? array() );
	}

	/** One quantity of each product of the sheet, the first, second and so on: how many are right, how many wrong. */
	function cetech_charged_to( $sheet, $buyer, $turn ) {
		cetech_charged_basket();
		$right = 0;
		$wrong = 0;
		foreach ( $sheet['products'] as $product ) {
			$steps  = cetech_charged_steps( $product, $buyer );
			$pieces = $steps ? ( cetech_charged_pieces( $steps )[ $turn ] ?? 0 ) : 0;
			if ( ! $pieces ) {
				continue;
			}
			$id = wc_get_product_id_by_sku( $product['sku'] );
			if ( ! $id ) {
				WP_CLI::log( 'WRONG ' . $product['sku'] . ' is not at this shop' );
				++$wrong;
				continue;
			}
			$should = cetech_charged_should_be( $steps, $pieces );
			$each   = cetech_charged_each( $id, $pieces );
			// A price in pesewas or cents may be rounded for the piece or for the line.
			$fits = is_float( $each ) && abs( $each - $should ) <= 0.005 + 0.01 / $pieces;
			WP_CLI::log( sprintf( '%s %s, %s, %d: %s%s', $fits ? 'ok   ' : 'WRONG', $product['sku'], '' === $buyer ? 'a guest' : $buyer, $pieces, is_float( $each ) ? number_format( $each, 2, '.', '' ) : $each, $fits ? '' : ' and not ' . number_format( $should, 2, '.', '' ) ) );
			$fits ? ++$right : ++$wrong;
		}
		WC()->cart->empty_cart();
		return array( $right, $wrong );
	}

	/** Every price of the sheet for one kind of buyer, each quantity in a start of its own. */
	function cetech_charged_buyer( $file, $sheet, $buyer, $group ) {
		// B2BKing settles whose prices it gives while WordPress starts, so the buyer is known before that.
		$somebody = $group ? get_users( array( 'role' => 'administrator', 'number' => 1, 'fields' => 'ID' ) ) : array();
		putenv( 'CETECH_BUYER=' . ( $group ? $somebody[0] . ':' . $group : '' ) );
		$turns = max( array_map( fn( $product ) => cetech_charged_steps( $product, $buyer ) ? count( cetech_charged_pieces( cetech_charged_steps( $product, $buyer ) ) ) : 0, $sheet['products'] ) );
		$sums  = array( 0, 0 );
		for ( $turn = 0; $turn < $turns; $turn++ ) {
			$said = WP_CLI::runcommand(
				sprintf( 'eval-file %s %s as %s %d --require=%s', escapeshellarg( __DIR__ . '/charged_at_the_shop.php' ), escapeshellarg( $file ), escapeshellarg( '' === $buyer ? 'a guest' : $buyer ), $turn, escapeshellarg( __DIR__ . '/as_a_buyer.php' ) ),
				array( 'return' => 'all', 'launch' => true, 'exit_error' => false )
			);
			$lines = explode( "\n", trim( $said->stdout ) );
			$count = explode( ' ', (string) array_pop( $lines ) );
			if ( 'counts' !== $count[0] ) {
				WP_CLI::error( 'The basket of ' . ( '' === $buyer ? 'a guest' : $buyer ) . ' could not be asked: ' . trim( $said->stderr ) );
			}
			if ( $lines ) {
				WP_CLI::log( implode( "\n", $lines ) );
			}
			$sums[0] += (int) $count[1];
			$sums[1] += (int) $count[2];
		}
		return $sums;
	}

	function cetech_charged_run( $words ) {
		$file  = realpath( $words[0] ?? '' );
		$sheet = $file && is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null;
		if ( empty( $sheet['products'] ) ) {
			WP_CLI::error( 'Say the shop file that price_sheet.py made.' );
		}
		if ( get_woocommerce_currency() !== $sheet['currency'] ) {
			WP_CLI::error( 'The sheet is in ' . $sheet['currency'] . ', this shop answers in ' . get_woocommerce_currency() . '.' );
		}
		if ( 'as' === ( $words[1] ?? '' ) ) {
			WP_CLI::log( 'counts ' . implode( ' ', cetech_charged_to( $sheet, 'a guest' === $words[2] ? '' : $words[2], (int) $words[3] ) ) );
			return;
		}
		// The calls start in a folder that the shop's own user may read, wherever this one was started.
		chdir( ABSPATH );
		list( $right, $wrong ) = cetech_charged_buyer( $file, $sheet, '', 0 );
		$groups = array();
		foreach ( get_posts( array( 'post_type' => 'b2bking_group', 'post_status' => 'publish', 'numberposts' => -1 ) ) as $post ) {
			$groups[ $post->post_title ] = $post->ID;
		}
		$names = 'guest' === ( $words[1] ?? '' ) ? array() : array_unique( array_merge( ...array_map( fn( $product ) => array_keys( $product['groups'] ), $sheet['products'] ) ) );
		foreach ( $names as $name ) {
			if ( empty( $groups[ $name ] ) ) {
				WP_CLI::log( "WRONG B2BKing has no group named $name" );
				++$wrong;
				continue;
			}
			$sums   = cetech_charged_buyer( $file, $sheet, $name, $groups[ $name ] );
			$right += $sums[0];
			$wrong += $sums[1];
		}
		$wrong ? WP_CLI::error( "$wrong wrong, $right right." ) : WP_CLI::success( "All $right prices are the sheet's." );
	}
}

cetech_charged_run( $args ?? array() );
