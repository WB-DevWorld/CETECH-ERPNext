<?php
/**
 * Gives the values of a shop's paint colour lists their colour, so that WoodMart shows squares instead of a long list.
 *
 *   wp eval-file colours.php look <colours.json>
 *   wp eval-file colours.php do   <colours.json> <file for the way back>
 *   wp eval-file colours.php undo <the same file>
 *
 * A value that has a colour or a picture already is left as it is. A name the list does not know becomes a small
 * button with its name. colours.json says which lists are left alone. README.md says the rest.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_colours' ) ) {

	/** "Blue - 147", "913 BLUE" and "blue" are one colour; a value that is only a number keeps it. */
	function cetech_colours_key( $name ) {
		$name  = trim( html_entity_decode( $name, ENT_QUOTES | ENT_HTML5, 'UTF-8' ) );
		$plain = preg_replace( array( '/^\d+\s+/', '/\s*-?\s*\d+$/' ), '', $name );
		return preg_replace( '/[^a-z0-9]/', '', strtolower( preg_match( '/[a-z]/i', $plain ) ? $plain : $name ) );
	}

	/** Every value that would change: [ term, list, name, key of the meta, value ]. */
	function cetech_colours_plan( $list ) {
		$plan = array();
		foreach ( wc_get_attribute_taxonomies() as $one ) {
			if ( ! preg_match( '/colou?r|paint/i', $one->attribute_label ) || in_array( $one->attribute_label, $list['leave_lists'], true ) ) {
				continue;
			}
			$terms = get_terms( array( 'taxonomy' => 'pa_' . $one->attribute_name, 'hide_empty' => false ) );
			foreach ( is_wp_error( $terms ) ? array() : $terms as $term ) {
				$image = get_term_meta( $term->term_id, 'image', true );
				if ( get_term_meta( $term->term_id, 'color', true ) || ( is_array( $image ) ? ! empty( $image['id'] ) || ! empty( $image['url'] ) : $image ) || get_term_meta( $term->term_id, 'not_dropdown', true ) ) {
					continue;
				}
				$colour = $list['colours'][ cetech_colours_key( $term->name ) ] ?? '';
				$plan[] = array( $term->term_id, $one->attribute_label, $term->name, $colour ? 'color' : 'not_dropdown', $colour ?: 'on' );
			}
		}
		return $plan;
	}

	function cetech_colours_fresh() {
		global $wpdb;
		// WoodMart keeps the squares of each product in a transient of its own.
		$wpdb->query( "DELETE FROM $wpdb->options WHERE option_name LIKE '\_transient\_%woodmart\_swatches%' OR option_name LIKE '\_transient\_timeout\_%woodmart\_swatches%'" );
		wp_cache_flush();
	}

	function cetech_colours( $args ) {
		list( $word, $file, $note ) = array_pad( $args, 3, '' );
		$theme = 'xts-woodmart-options';
		if ( 'undo' === $word ) {
			$was = is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null; // phpcs:ignore
			if ( home_url() !== ( $was['shop'] ?? '' ) ) {
				WP_CLI::error( "\"$file\" is not a way back of this shop. Nothing was changed." );
			}
			$back = 0;
			foreach ( $was['values'] as list( $term, , , $key, $value, $before ) ) {
				// Whatever staff changed since stays.
				if ( get_term_meta( $term, $key, true ) === $value ) {
					null === $before ? delete_term_meta( $term, $key ) : update_term_meta( $term, $key, $before );
					++$back;
				}
			}
			$options = get_option( $theme );
			if ( is_array( $options ) && array_key_exists( 'name', $was ) && '1' === (string) ( $options['swatches_labels_name'] ?? '' ) ) {
				$options['swatches_labels_name'] = $was['name'];
				update_option( $theme, $options );
			}
			cetech_colours_fresh();
			WP_CLI::success( "$back values as they were, " . ( count( $was['values'] ) - $back ) . ' changed by somebody since and left alone.' );
			return;
		}
		$list = is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null; // phpcs:ignore
		if ( ! in_array( $word, array( 'look', 'do' ), true ) || empty( $list['colours'] ) || ! isset( $list['leave_lists'] ) ) {
			WP_CLI::error( 'Say look, do or undo and name colours.json. README.md says how. Nothing was changed.' );
		}
		$plan  = cetech_colours_plan( $list );
		$lists = array();
		foreach ( $plan as list( , $label, $name, $key ) ) {
			$lists[ $label ][ $key ][] = $name;
		}
		foreach ( $lists as $label => $two ) {
			WP_CLI::log( "$label: " . count( $two['color'] ?? array() ) . ' squares' . ( empty( $two['not_dropdown'] ) ? '' : ', by name: ' . implode( ', ', $two['not_dropdown'] ) ) );
		}
		$options = get_option( $theme );
		if ( 'do' === $word ) {
			$was = array( 'shop' => home_url(), 'at' => gmdate( 'c' ), 'values' => array() );
			foreach ( $plan as $one ) {
				$was['values'][] = array_merge( $one, array( metadata_exists( 'term', $one[0], $one[3] ) ? get_term_meta( $one[0], $one[3], true ) : null ) );
			}
			if ( is_array( $options ) ) {
				$was['name'] = $options['swatches_labels_name'] ?? '0';
			}
			if ( ! $note || file_exists( $note ) || ! file_put_contents( $note, wp_json_encode( $was ) ) ) { // phpcs:ignore
				WP_CLI::error( 'Name a new file for the way back that can be written. Nothing was changed.' );
			}
			foreach ( $plan as list( $term, , , $key, $value ) ) {
				update_term_meta( $term, $key, $value );
			}
			if ( is_array( $options ) ) {
				// The name of the chosen colour stands beside the squares: a phone shows no hint.
				$options['swatches_labels_name'] = '1';
				update_option( $theme, $options );
			}
			cetech_colours_fresh();
		}
		WP_CLI::success( ( 'do' === $word ? '' : 'Would be: ' ) . count( $plan ) . ' values in ' . count( $lists ) . ' lists.' );
	}
}

cetech_colours( $args );
