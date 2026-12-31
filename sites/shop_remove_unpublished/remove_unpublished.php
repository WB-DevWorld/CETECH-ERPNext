<?php
/**
 * Moves drafts and products pending review of a WooCommerce shop to the shop's trash, by a written list, with a way
 * back. README.md says how.
 *
 *   wp eval-file remove_unpublished.php look <list>
 *   wp eval-file remove_unpublished.php do   <list> <file for the way back> [how many] [pause]
 *   wp eval-file remove_unpublished.php undo <the same file> [pause]
 *
 * "look" changes nothing. Nothing here deletes for good, and nothing touches a picture.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_remove_unpublished' ) ) {

	/** The list: a CSV with the columns product_id and state, and a first line "# as of 2026-12-22 22:14:00" in UTC. */
	function cetech_remove_list( $file ) {
		$lines = $file && is_readable( $file ) ? file( $file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) : array();
		if ( ! preg_match( '/^# as of (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)$/', trim( $lines[0] ?? '' ), $as_of ) || 'product_id,state' !== trim( $lines[1] ?? '' ) ) {
			WP_CLI::error( "\"$file\" is not a list as README.md describes it. Nothing was changed." );
		}
		$list = array();
		foreach ( array_slice( $lines, 2 ) as $line ) {
			if ( ! preg_match( '/^([1-9]\d*),(draft|pending)$/', trim( $line ), $said ) ) {
				WP_CLI::error( "The list has a line that cannot be read: \"$line\". Nothing was changed." );
			}
			$list[ (int) $said[1] ] = $said[2];
		}
		return array( $as_of[1], $list );
	}

	/** Reads one product's row from the database itself: many shops keep an older copy in memory. */
	function cetech_remove_row( $id ) {
		global $wpdb;
		clean_post_cache( $id );
		return $wpdb->get_row( $wpdb->prepare( "SELECT * FROM $wpdb->posts WHERE ID = %d", $id ), ARRAY_A );
	}

	function cetech_remove_choices( $id ) {
		global $wpdb;
		return $wpdb->get_results( $wpdb->prepare( "SELECT * FROM $wpdb->posts WHERE post_parent = %d AND post_type = 'product_variation' ORDER BY ID", $id ), ARRAY_A );
	}

	/** Every number that an order, of the shop or its till, names as a product. */
	function cetech_remove_ordered() {
		global $wpdb;
		$ids = $wpdb->get_col( "SELECT DISTINCT meta_value FROM {$wpdb->prefix}woocommerce_order_itemmeta WHERE meta_key IN ('_product_id', '_variation_id')" );
		if ( $wpdb->last_error ) {
			WP_CLI::error( 'The orders cannot be read. Nothing was changed.' );
		}
		return array_flip( array_map( 'intval', $ids ) );
	}

	function cetech_remove_in_menus() {
		global $wpdb;
		return array_flip( array_map( 'intval', $wpdb->get_col(
			"SELECT o.meta_value FROM $wpdb->postmeta o JOIN $wpdb->postmeta t ON t.post_id = o.post_id AND t.meta_key = '_menu_item_type' AND t.meta_value = 'post_type'
			WHERE o.meta_key = '_menu_item_object_id'"
		) ) );
	}

	/** Products of WPML that are on sale in another language: number of the unpublished one => the published one. */
	function cetech_remove_translated() {
		global $wpdb;
		$table = $wpdb->prefix . 'icl_translations';
		if ( $table !== $wpdb->get_var( $wpdb->prepare( 'SHOW TABLES LIKE %s', $wpdb->esc_like( $table ) ) ) ) {
			return array();
		}
		$pairs = $wpdb->get_results(
			"SELECT a.element_id AS one, b.element_id AS other FROM $table a JOIN $table b ON b.trid = a.trid AND b.element_id <> a.element_id
			JOIN $wpdb->posts p ON p.ID = b.element_id AND p.post_status IN ('publish', 'private')
			WHERE a.element_type = 'post_product' AND b.element_type = 'post_product'"
		);
		return array_column( $pairs, 'other', 'one' );
	}

	/** Why a product stays, or '' when it may go. */
	function cetech_remove_why_not( $id, $state, $as_of, $known ) {
		$row = cetech_remove_row( $id );
		if ( ! $row ) {
			return 'not at this shop any more';
		}
		if ( 'product' !== $row['post_type'] ) {
			return 'not a product but a ' . $row['post_type'];
		}
		if ( 'trash' === $row['post_status'] ) {
			return 'in the trash already';
		}
		if ( $state !== $row['post_status'] ) {
			return "was $state, is {$row['post_status']} now";
		}
		if ( metadata_exists( 'post', $id, '_cetech_new_arrival' ) ) {
			return 'a new arrival from ERPNext';
		}
		if ( max( $row['post_modified_gmt'], $row['post_date_gmt'] ) > $as_of ) {
			return 'changed since the list was made';
		}
		$family = array( $id );
		foreach ( cetech_remove_choices( $id ) as $choice ) {
			$family[] = (int) $choice['ID'];
			// One in the trash went there in a run that was cut off.
			if ( 'trash' !== $choice['post_status'] && $choice['post_modified_gmt'] > $as_of ) {
				return "its choice {$choice['ID']} changed since the list was made";
			}
		}
		foreach ( $family as $one ) {
			if ( isset( $known['ordered'][ $one ] ) ) {
				return 'an order names it';
			}
			if ( isset( $known['menus'][ $one ] ) ) {
				return 'a menu leads to it';
			}
		}
		return isset( $known['translated'][ $id ] ) ? "a language of product {$known['translated'][ $id ]}, which is on sale" : '';
	}

	/** Published products that name one of these as goes-well-with, better choice or part of a group. They keep working. */
	function cetech_remove_named_by( $ids ) {
		global $wpdb;
		$rows = $wpdb->get_results(
			"SELECT m.post_id, m.meta_value FROM $wpdb->postmeta m JOIN $wpdb->posts p ON p.ID = m.post_id AND p.post_type = 'product' AND p.post_status = 'publish'
			WHERE m.meta_key IN ('_upsell_ids', '_crosssell_ids', '_children') AND m.meta_value LIKE '%i:%'"
		);
		foreach ( $rows as $row ) {
			$named = array_intersect( array_map( 'intval', (array) maybe_unserialize( $row->meta_value ) ), $ids );
			if ( $named ) {
				WP_CLI::log( "Product {$row->post_id}, on sale, names " . implode( ', ', $named ) . '. Shoppers never saw that, and nothing breaks.' );
			}
		}
	}

	/** All that the shop holds of one product or choice, as it stands in the database. */
	function cetech_remove_kept( $row ) {
		global $wpdb;
		$id = (int) $row['ID'];
		return array(
			'post'     => $row,
			'meta'     => $wpdb->get_results( $wpdb->prepare( "SELECT meta_key, meta_value FROM $wpdb->postmeta WHERE post_id = %d ORDER BY meta_id", $id ), ARRAY_N ),
			'terms'    => $wpdb->get_results( $wpdb->prepare(
				"SELECT x.taxonomy, t.term_id, t.slug, t.name FROM $wpdb->term_relationships r JOIN $wpdb->term_taxonomy x ON x.term_taxonomy_id = r.term_taxonomy_id
				JOIN $wpdb->terms t ON t.term_id = x.term_id WHERE r.object_id = %d ORDER BY x.taxonomy, t.term_id",
				$id
			), ARRAY_N ),
			'pictures' => array_values( array_filter( array_map( 'wp_get_attachment_url', array_unique( array_filter( array_map(
				'intval',
				array_merge( array( get_post_meta( $id, '_thumbnail_id', true ) ), explode( ',', (string) get_post_meta( $id, '_product_image_gallery', true ) ) )
			) ) ) ) ) ),
		);
	}

	/** One thing after the other, stopping when the shop gets slow. Returns how many were done. */
	function cetech_remove_each( $ids, $pause, $do ) {
		$done = 0;
		foreach ( $ids as $id ) {
			$start = microtime( true );
			$do( $id );
			++$done;
			if ( microtime( true ) - $start > 20 ) {
				WP_CLI::warning( "The shop took more than 20 seconds for product $id. Stopped after $done. Say the same again when it is quicker, with a new file." );
				break;
			}
			if ( 0 === $done % 50 ) {
				WP_CLI::log( "$done of " . count( $ids ) );
			}
			usleep( 1000 * $pause );
		}
		return $done;
	}

	function cetech_remove_undo( $file, $pause ) {
		$lines = $file && is_readable( $file ) ? file( $file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) : array();
		if ( home_url() !== ( json_decode( $lines[0] ?? '', true )['shop'] ?? '' ) ) {
			WP_CLI::error( "\"$file\" is not a way back of this shop. Nothing was changed." );
		}
		$kept = array();
		foreach ( array_slice( $lines, 1 ) as $line ) {
			$one = json_decode( $line, true );
			$one ? $kept[ (int) $one['product']['post']['ID'] ] = $one : WP_CLI::warning( 'The last line was cut off before its product was touched. Passed over.' );
		}
		$state = array();
		foreach ( $kept as $one ) {
			foreach ( array_merge( array( $one['product'] ), $one['choices'] ) as $each ) {
				$state[ (int) $each['post']['ID'] ] = $each['post']['post_status'];
			}
		}
		// WordPress brings everything back as a draft unless told otherwise.
		add_filter( 'wp_untrash_post_status', fn( $new, $id ) => $state[ $id ] ?? $new, 999, 2 );
		$back = 0;
		cetech_remove_each( array_keys( $kept ), $pause, function ( $id ) use ( $kept, &$back ) {
			global $wpdb;
			$family = array_merge( array( $kept[ $id ]['product'] ), $kept[ $id ]['choices'] );
			$now    = cetech_remove_row( $id );
			if ( ! $now ) {
				WP_CLI::warning( "Product $id is gone from the trash for good. It is in the backup and in the file." );
				return;
			}
			if ( ! in_array( $now['post_status'], array( 'trash', $kept[ $id ]['product']['post']['post_status'] ), true ) ) {
				WP_CLI::warning( "Product $id is {$now['post_status']} now: somebody took it out of the trash. Left alone." );
				return;
			}
			// WooCommerce brings the choices back with their product, so what is in the trash is asked first.
			$trash = array_filter( array_column( array_column( $family, 'post' ), 'ID' ), fn( $one ) => 'trash' === ( cetech_remove_row( $one )['post_status'] ?? '' ) );
			foreach ( $family as $each ) {
				$one = (int) $each['post']['ID'];
				if ( in_array( $each['post']['ID'], $trash, true ) && 'trash' !== $each['post']['post_status'] ) {
					'trash' === cetech_remove_row( $one )['post_status'] && wp_untrash_post( $one );
					// The trash changes the address and the days, and WordPress cleans a text that nobody signed in saves.
					$wpdb->update( $wpdb->posts, array_diff_key( $each['post'], array_flip( array( 'ID', 'comment_count' ) ) ), array( 'ID' => $one ) );
				}
				$is = cetech_remove_row( $one );
				if ( ! $is || $is['post_status'] !== $each['post']['post_status'] ) {
					WP_CLI::warning( "$one did not come back as {$each['post']['post_status']}." );
					return;
				}
			}
			wc_delete_product_transients( $id );
			++$back;
		} );
		WP_CLI::success( "$back of " . count( $kept ) . ' products are back as they were.' );
	}

	function cetech_remove_unpublished( $args ) {
		$word = $args[0] ?? '';
		if ( 'undo' === $word ) {
			cetech_remove_undo( $args[1] ?? '', (int) ( $args[2] ?? 0 ) );
			return;
		}
		if ( ! in_array( $word, array( 'look', 'do' ), true ) ) {
			WP_CLI::error( 'Say look, do or undo.' );
		}
		list( $as_of, $list ) = cetech_remove_list( $args[1] ?? '' );
		$known = array( 'ordered' => cetech_remove_ordered(), 'menus' => cetech_remove_in_menus(), 'translated' => cetech_remove_translated() );
		$go    = array();
		$stay  = array();
		foreach ( $list as $id => $state ) {
			$why = cetech_remove_why_not( $id, $state, $as_of, $known );
			$why ? $stay[ $why ][] = $id : $go[] = $id;
		}
		foreach ( $stay as $why => $ids ) {
			WP_CLI::log( count( $ids ) . " left alone, $why: " . implode( ', ', $ids ) );
		}
		cetech_remove_named_by( $go );
		$choices = array_sum( array_map( fn( $id ) => count( cetech_remove_choices( $id ) ), $go ) );
		WP_CLI::log( count( $list ) . ' on the list, ' . count( $go ) . " may go, with $choices sizes and colours." );
		if ( 'look' === $word ) {
			return;
		}
		if ( ! EMPTY_TRASH_DAYS ) {
			WP_CLI::error( 'This shop has no trash: WordPress would delete for good at once. Nothing was changed.' );
		}
		$file = $args[2] ?? '';
		$out  = $file ? @fopen( $file, 'x' ) : false; // phpcs:ignore
		if ( ! $out ) {
			WP_CLI::error( 'Say a file for the way back that is not there yet, in a folder that can be written. Nothing was changed.' );
		}
		chmod( $file, 0600 );
		$write = function ( $what ) use ( $out ) {
			$line = wp_json_encode( $what, JSON_UNESCAPED_UNICODE );
			if ( false === $line || strlen( $line ) + 1 !== fwrite( $out, "$line\n" ) || ! fflush( $out ) ) {
				WP_CLI::error( 'The way back cannot be written. Stopped; what went before is in the file.' );
			}
		};
		$write( array( 'shop' => home_url(), 'at' => gmdate( 'c' ) ) );
		$go   = array_slice( $go, 0, (int) ( $args[3] ?? 0 ) ?: null );
		$gone = 0;
		cetech_remove_each( $go, (int) ( $args[4] ?? 0 ), function ( $id ) use ( $list, $as_of, $known, $write, &$gone ) {
			// Somebody may have worked on it since the round began.
			$why = cetech_remove_why_not( $id, $list[ $id ], $as_of, $known );
			if ( $why ) {
				WP_CLI::log( "$id left alone, $why." );
				return;
			}
			$choices = cetech_remove_choices( $id );
			$write( array( 'product' => cetech_remove_kept( cetech_remove_row( $id ) ), 'choices' => array_map( 'cetech_remove_kept', $choices ) ) );
			// Choices first: a run cut off here leaves a product that is still on the list, and is said again.
			foreach ( array_merge( array_map( 'intval', array_column( $choices, 'ID' ) ), array( $id ) ) as $one ) {
				'trash' === get_post_status( $one ) || wp_trash_post( $one );
				if ( 'trash' !== ( cetech_remove_row( $one )['post_status'] ?? '' ) ) {
					WP_CLI::error( "$one did not go to the trash. Stopped after $gone products." );
				}
			}
			++$gone;
		} );
		fclose( $out );
		WP_CLI::success( "$gone products are in the trash. WordPress empties it by itself after " . EMPTY_TRASH_DAYS . " days. Way back until then: undo $file" );
	}
}

cetech_remove_unpublished( $args ?? array() );
