<?php
/**
 * Puts the sample products (load_samples.py) on sale at a STAGING or practice shop, or hides them again.
 *
 * The store app sends a product as a hidden draft, and each of its choices too: a person looks and publishes.
 * This does that for the samples alone, all of them at once.
 *
 *   wp eval-file publish_samples.php look <the shop's address>
 *   wp eval-file publish_samples.php on   <the shop's address>
 *   wp eval-file publish_samples.php off  <the shop's address>
 *
 * The address is typed so that nobody runs it at the wrong shop: it must be the one this shop calls its own.
 * A product is a sample when its name starts with "SAMPLE ". Nothing else is touched. One without a price or
 * a picture stays hidden, and is named.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

$word    = isset( $args[0] ) ? $args[0] : '';
$address = isset( $args[1] ) ? untrailingslashit( $args[1] ) : '';
if ( ! in_array( $word, array( 'look', 'on', 'off' ), true ) || '' === $address ) {
	WP_CLI::error( 'Say look, on or off, and the address of the shop.' );
}
if ( untrailingslashit( home_url() ) !== $address ) {
	WP_CLI::error( 'This shop has another address: ' . home_url() . '. Nothing done.' );
}

global $wpdb;
$ids = $wpdb->get_col( "SELECT ID FROM {$wpdb->posts} WHERE post_type = 'product' AND post_title LIKE 'SAMPLE %' AND post_status IN ( 'draft', 'pending', 'private', 'publish' ) ORDER BY ID" );

// WooCommerce's own list leaves out the choices that are still drafts, which is how they arrive.
$all_choices = static function ( $id ) {
	return get_posts( array( 'post_type' => 'product_variation', 'post_parent' => $id, 'post_status' => array( 'publish', 'private', 'draft' ), 'numberposts' => -1, 'fields' => 'ids', 'orderby' => 'menu_order ID', 'order' => 'ASC' ) );
};

$changed = 0;
$public  = 0;
$lacking = array();
foreach ( $ids as $id ) {
	$product = wc_get_product( $id );
	$choices = array_filter( array_map( 'wc_get_product', $product->is_type( 'variable' ) ? $all_choices( $id ) : array() ) );
	$lacks   = array();
	if ( ! $product->get_image_id() ) {
		$lacks[] = 'a picture';
	}
	foreach ( $choices ? $choices : array( $product ) as $sold ) {
		if ( '' === (string) $sold->get_regular_price() ) {
			$lacks[] = 'a price' . ( $choices ? ' for ' . wc_get_formatted_variation( $sold, true, false ) : '' );
		}
	}
	if ( $product->is_type( 'variable' ) && ! $choices ) {
		$lacks[] = 'its choices';
	}
	if ( $lacks ) {
		$lacking[] = $product->get_name() . ': ' . implode( ', ', $lacks );
	}
	$wanted = 'off' === $word || $lacks ? 'draft' : 'publish';
	if ( 'look' !== $word ) {
		foreach ( $choices as $choice ) {
			$as = 'publish' === $wanted ? 'publish' : 'private';
			if ( $choice->get_status() !== $as ) {
				$choice->set_status( $as );
				$choice->save();
				++$changed;
			}
		}
		if ( $product->get_status() !== $wanted ) {
			$product->set_status( $wanted );
			$product->save();
			++$changed;
		}
	}
	$public += 'publish' === $product->get_status() ? 1 : 0;
}

foreach ( $lacking as $line ) {
	WP_CLI::log( "Stays hidden, it lacks $line" );
}
WP_CLI::success( sprintf( '%d samples, %d on sale, %d that lack something. %d changes made.', count( $ids ), $public, count( $lacking ), $changed ) );
