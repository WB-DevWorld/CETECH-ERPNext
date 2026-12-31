<?php
/**
 * Plugin Name: CETECH Product Options
 * Description: Leads the address of a product page that was joined to another one to the page that stays, lets staff make up to 300 options in one go, and tells them which options of a product are missing.
 * Version: 1.0.0
 * Author: CETECH Ghana
 * License: MIT
 *
 * Goes into wp-content/mu-plugins. Taking the file away takes all of it back; it stores nothing itself.
 * The list of joined pages is the option "cetech_joined_pages", written by options.php beside this file.
 */

defined( 'ABSPATH' ) || exit;

// WooCommerce makes at most 99 options (50 on the older screen) each time "Generate variations" is pressed, and does
// not say that some are missing. Its colour picker offers at most 50 values. A paint has more of both.
if ( ! defined( 'WC_MAX_LINKED_VARIATIONS' ) ) {
	define( 'WC_MAX_LINKED_VARIATIONS', 300 );
}
add_filter( 'woocommerce_admin_terms_metabox_datalimit', fn( $limit ) => max( (int) $limit, 300 ) );

/** An address as it is compared: the path alone, without the slash at its end. */
function cetech_joined_path( $address ) {
	return untrailingslashit( strtolower( rawurldecode( (string) wp_parse_url( $address, PHP_URL_PATH ) ) ) );
}

/** Where a joined page leads: the page that stays with the option chosen, or '' while that page is not on sale. */
function cetech_joined_target( $one ) {
	if ( 'publish' !== get_post_status( $one['keep'] ) ) {
		return '';
	}
	$choice = empty( $one['choice'] ) ? null : wc_get_product( $one['choice'] );
	return $choice && (int) $one['keep'] === $choice->get_parent_id() ? $choice->get_permalink() : get_permalink( $one['keep'] );
}

add_action(
	'template_redirect',
	function () {
		$joined = function_exists( 'WC' ) && ! is_preview() ? get_option( 'cetech_joined_pages' ) : array();
		if ( ! $joined || ! is_array( $joined ) ) {
			return;
		}
		$path  = cetech_joined_path( $_SERVER['REQUEST_URI'] ?? '' ); // phpcs:ignore WordPress.Security
		$asked = absint( $_GET['p'] ?? 0 ); // phpcs:ignore WordPress.Security
		foreach ( $joined as $id => $one ) {
			if ( $one['path'] !== $path && (int) $id !== $asked ) {
				continue;
			}
			// A page that somebody put back on sale is shown again.
			$to = 'publish' === get_post_status( $id ) ? '' : cetech_joined_target( $one );
			if ( $to ) {
				$more = array_diff_key( wp_unslash( $_GET ), array_flip( array( 'p', 'post_type', 'product' ) ) ); // phpcs:ignore WordPress.Security
				$more = array_filter( $more, fn( $v, $k ) => is_string( $v ) && ! str_starts_with( $k, 'attribute_' ), ARRAY_FILTER_USE_BOTH );
				// Moved for good, but a browser asks again after an hour, so that it can be taken back.
				header( 'Cache-Control: public, max-age=3600' );
				wp_safe_redirect( $more ? add_query_arg( array_map( 'rawurlencode', $more ), $to ) : $to, 301, 'CETECH' );
				exit;
			}
			return;
		}
	},
	0
);

/** The combinations of a product's choices that no option stands for, each as a list of names. */
function cetech_missing_options( $product ) {
	$lists = array();
	foreach ( $product->get_variation_attributes() as $name => $values ) {
		$lists[ sanitize_title( $name ) ] = array_combine(
			$values,
			array_map(
				function ( $value ) use ( $name ) {
					$term = taxonomy_exists( $name ) ? get_term_by( 'slug', $value, $name ) : null;
					return $term ? $term->name : $value;
				},
				$values
			)
		);
	}
	if ( ! $lists || array_product( array_map( 'count', $lists ) ) > 2000 ) {
		return array( array(), 0 );
	}
	$there = array();
	foreach ( $product->get_children() as $id ) {
		$option = wc_get_product( $id );
		if ( $option ) {
			$there[] = $option->get_attributes();
		}
	}
	$all     = wc_array_cartesian( array_map( 'array_keys', $lists ) );
	$missing = array();
	foreach ( $all as $want ) {
		foreach ( $there as $have ) {
			// An option that stands for "any" colour or size stands for all of them.
			$fits = true;
			foreach ( $want as $key => $value ) {
				if ( '' !== (string) ( $have[ $key ] ?? '' ) && (string) $have[ $key ] !== (string) $value ) {
					$fits = false;
					break;
				}
			}
			if ( $fits ) {
				continue 2;
			}
		}
		$missing[] = implode( ', ', array_map( fn( $key ) => $lists[ $key ][ $want[ $key ] ], array_keys( $want ) ) );
	}
	return array( $missing, count( $all ) );
}

add_action(
	'admin_notices',
	function () {
		$screen = get_current_screen();
		$id     = absint( $_GET['post'] ?? 0 ); // phpcs:ignore WordPress.Security
		if ( ! $screen || 'product' !== $screen->id || ! $id || ! function_exists( 'wc_get_product' ) ) {
			return;
		}
		$product = wc_get_product( $id );
		if ( ! $product || ! $product->is_type( 'variable' ) ) {
			return;
		}
		list( $missing, $all ) = cetech_missing_options( $product );
		if ( ! $missing ) {
			return;
		}
		$shown = implode( '; ', array_slice( $missing, 0, 12 ) ) . ( count( $missing ) > 12 ? sprintf( '; and %d more', count( $missing ) - 12 ) : '' );
		printf(
			'<div class="notice notice-warning"><p><strong>%s</strong> %s</p><p>%s</p></div>',
			esc_html( sprintf( 'Customers cannot buy %d of the %d combinations of this product.', count( $missing ), $all ) ),
			esc_html( $shown . '.' ),
			esc_html( 'If you sell them: open Variations, press Generate variations, then give each new one its price and stock. If you do not sell them, leave it as it is.' )
		);
	}
);
