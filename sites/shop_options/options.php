<?php
/**
 * Adds missing options to products with choices, and joins a product page that is there twice to the page that stays,
 * by a written list, with a way back. README.md says how.
 *
 *   wp eval-file options.php look <list>
 *   wp eval-file options.php do   <list> <file for the way back> [how many] [pause]
 *   wp eval-file options.php undo <the same file> [pause]
 *
 * "look" changes nothing. No product is ever deleted; "undo" deletes only options that this program made and nobody bought.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_options' ) ) {

	class Cetech_Options_Stop extends Exception {}

	function cetech_options_list( $file ) {
		$list = $file && is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null; // phpcs:ignore
		if ( ! is_array( $list ) || ! $list ) {
			WP_CLI::error( "\"$file\" is not a list as README.md describes it. Nothing was changed." );
		}
		$seen = array();
		foreach ( $list as $n => $row ) {
			$from = (int) ( $row['from'] ?? 0 );
			if ( empty( $row['keep'] ) || ( empty( $row['choice'] ) ? ! $from : ! is_array( $row['choice'] ) ) || $from === (int) $row['keep'] || ( $from && isset( $seen[ $from ] ) ) ) {
				WP_CLI::error( 'Line ' . ( $n + 1 ) . ' of the list cannot be read, or its page is there twice. Nothing was changed.' );
			}
			$from && $seen[ $from ] = 1;
		}
		return $list;
	}

	function cetech_options_same( $a, $b ) {
		$plain = fn( $s ) => trim( strtolower( str_replace( array( "\u{2013}", "\u{2014}" ), '-', html_entity_decode( (string) $s, ENT_QUOTES | ENT_HTML5, 'UTF-8' ) ) ) );
		return $plain( $a ) === $plain( $b );
	}

	/** The choice named in the list, in the shop's own words: key of the list => slug; null where the value is not there. */
	function cetech_options_choice( $keep, $names ) {
		$wanted = array();
		$used   = array_filter( $keep->get_attributes(), fn( $a ) => $a->get_variation() );
		if ( count( $used ) !== count( $names ) ) {
			throw new Cetech_Options_Stop( 'the page that stays has other choices than the list says' );
		}
		foreach ( $names as $label => $value ) {
			$found = null;
			foreach ( $used as $attribute ) {
				if ( cetech_options_same( wc_attribute_label( $attribute->get_name() ), $label ) ) {
					$found = $attribute;
				}
			}
			if ( ! $found ) {
				throw new Cetech_Options_Stop( "the page that stays has no list \"$label\"" );
			}
			$slug = null;
			if ( ! $found->is_taxonomy() ) {
				// A choice typed into this one product: the option carries the text itself.
				foreach ( $found->get_options() as $text ) {
					cetech_options_same( $text, $value ) && $slug = $text;
				}
				$wanted[ sanitize_title( $found->get_name() ) ] = $slug;
				continue;
			}
			$tax = $found->get_name();
			foreach ( $found->get_options() as $id ) {
				$term = get_term( $id, $tax );
				if ( $term && ! is_wp_error( $term ) && cetech_options_same( $term->name, $value ) ) {
					$slug = $term->slug;
				}
			}
			$wanted[ $tax ] = $slug;
		}
		return $wanted;
	}

	function cetech_options_find( $keep, $wanted ) {
		$hits = array();
		foreach ( $keep->get_children() as $id ) {
			$option = wc_get_product( $id );
			if ( $option && $option->get_attributes() == $wanted ) { // phpcs:ignore
				$hits[] = $option;
			}
		}
		if ( count( $hits ) > 1 ) {
			throw new Cetech_Options_Stop( 'the page that stays has this option twice' );
		}
		return $hits[0] ?? null;
	}

	/** Two pages whose prices are far apart are not the same goods, whatever the list says. */
	function cetech_options_near( $from, $to ) {
		$a = (float) $from->get_price();
		$b = (float) $to->get_price();
		if ( $a <= 0 || $b <= 0 || abs( $a - $b ) > 0.25 * $b + 0.005 ) {
			throw new Cetech_Options_Stop( "the prices are too far apart now: $a on the page that goes, $b on the page that stays" );
		}
	}

	/** What a line of the list means at this moment. Throws the reason when it is not to be done. */
	function cetech_options_plan( $row ) {
		$keep = wc_get_product( $row['keep'] );
		if ( ! $keep || ! $keep->is_type( empty( $row['choice'] ) ? 'simple' : 'variable' ) || 'publish' !== $keep->get_status() ) {
			throw new Cetech_Options_Stop( 'the page that stays is not on sale, or is of another kind than the list says' );
		}
		$from = null;
		if ( ! empty( $row['from'] ) ) {
			$from = wc_get_product( $row['from'] );
			if ( ! $from || ! $from->is_type( 'simple' ) ) {
				throw new Cetech_Options_Stop( 'the page that goes is not there, or is no single product' );
			}
			if ( 'publish' !== $from->get_status() ) {
				throw new Cetech_Options_Stop( 'the page that goes is not on sale (' . $from->get_status() . ')' );
			}
		}
		if ( empty( $row['choice'] ) ) {
			// Two single pages of the same thing: the page that stays is itself what is bought.
			cetech_options_near( $from, $keep );
			return array( 'keep' => $keep, 'from' => $from, 'wanted' => array(), 'option' => $keep, 'new' => array() );
		}
		$wanted = cetech_options_choice( $keep, $row['choice'] );
		$option = in_array( null, $wanted, true ) ? null : cetech_options_find( $keep, $wanted );
		$new    = array_keys( $wanted, null, true );
		if ( $option && empty( $row['from'] ) ) {
			throw new Cetech_Options_Stop( 'there already' );
		}
		if ( ! $option ) {
			if ( ! isset( $row['price'] ) || (float) $row['price'] <= 0 ) {
				throw new Cetech_Options_Stop( 'the page that stays has no such option, and the list gives no price for a new one' );
			}
			if ( $new && ( empty( $row['new_value'] ) || ! taxonomy_exists( $new[0] ) ) ) {
				throw new Cetech_Options_Stop( 'the page that stays does not know this ' . wc_attribute_label( $new[0] ) );
			}
			// Where the list says so, the price is the one of all options that share this value (the same size).
			if ( ! empty( $row['price_as'] ) ) {
				$prices = array_values( array_unique( array_map( fn( $o ) => (float) $o->get_regular_price(), cetech_options_siblings( $keep, $row, $wanted ) ) ) );
				// A page that goes brings its own price, which has to be one of this size; without one, all have to be alike.
				$fits   = $from ? ! $prices || in_array( (float) $row['price'], $prices, true ) : array( (float) $row['price'] ) === $prices;
				if ( ! $fits ) {
					throw new Cetech_Options_Stop( "price {$row['price']} in the list, but this size costs " . ( implode( ' or ', $prices ) ?: 'nothing yet' ) . ' now' );
				}
			}
			if ( $from && abs( (float) $from->get_price() - (float) $row['price'] ) > 0.25 * (float) $row['price'] + 0.005 ) {
				throw new Cetech_Options_Stop( 'the page that goes costs ' . $from->get_price() . " now, the list says {$row['price']}" );
			}
			$sku = $from ? $from->get_sku( 'edit' ) : ( $row['sku'] ?? '' );
			if ( ! $sku ) {
				throw new Cetech_Options_Stop( 'no SKU for the new option' );
			}
			if ( ! $from && wc_get_product_id_by_sku( $sku ) ) {
				throw new Cetech_Options_Stop( "the SKU $sku is taken" );
			}
		} elseif ( 'publish' !== $option->get_status() || (float) $option->get_price() <= 0 ) {
			throw new Cetech_Options_Stop( 'this option is switched off or has no price on the page that stays' );
		} else {
			cetech_options_near( $from, $option );
		}
		return compact( 'keep', 'from', 'wanted', 'option', 'new' );
	}

	/** The options that share the value the list names under price_as. */
	function cetech_options_siblings( $keep, $row, $wanted ) {
		$tax = '';
		foreach ( array_keys( $wanted ) as $one ) {
			if ( cetech_options_same( wc_attribute_label( $one ), $row['price_as'] ?? '' ) ) {
				$tax = $one;
			}
		}
		$options = array_filter( array_map( 'wc_get_product', $keep->get_children() ) );
		return $tax ? array_values( array_filter( $options, fn( $o ) => ( $o->get_attributes()[ $tax ] ?? '' ) === $wanted[ $tax ] ) ) : array();
	}

	/** Puts a value on the product's list; makes it where the shop has none. Returns slug and what was made. */
	function cetech_options_value( $keep, $tax, $value ) {
		$made = 0;
		$term = null;
		foreach ( get_terms( array( 'taxonomy' => $tax, 'hide_empty' => false ) ) as $one ) {
			if ( cetech_options_same( $one->name, $value ) ) {
				$term = $one;
			}
		}
		if ( ! $term ) {
			$new = wp_insert_term( $value, $tax );
			if ( is_wp_error( $new ) ) {
				throw new Cetech_Options_Stop( $new->get_error_message() );
			}
			$made = (int) $new['term_id'];
			$term = get_term( $made, $tax );
		}
		$attributes = $keep->get_attributes();
		$changed    = clone $attributes[ $tax ];
		$changed->set_options( array_merge( $changed->get_options(), array( $term->term_id ) ) );
		$attributes[ $tax ] = $changed;
		$keep->set_attributes( $attributes );
		$keep->save();
		return array( $term->slug, $made, $term->term_id );
	}

	/** What other plugins keep beside an option (trade prices and the like) is taken from the same size. */
	function cetech_options_copy_from( $option, $model ) {
		$own = '/^(_sku|_stock|_stock_status|_price|_regular_price|_sale_price.*|_thumbnail_id|_global_unique_id|_variation_description|total_sales|attribute_.*|_wc_.*|_cetech.*|cetech.*|_edit.*|_wp_.*|.*mpn.*|.*gtin.*|_product_version|_manage_stock|_backorders|_sold_individually|_virtual|_downloadable|_download_.*|_weight|_length|_width|_height|_tax_.*)$/i';
		foreach ( get_post_meta( $model->get_id() ) as $key => $values ) {
			if ( ! preg_match( $own, $key ) ) {
				foreach ( $values as $value ) {
					add_post_meta( $option->get_id(), $key, wp_slash( maybe_unserialize( $value ) ) );
				}
			}
		}
	}

	/** Every other product that names the page that goes: goes well with, better choice, part of a group. */
	function cetech_options_named( $from, $to ) {
		global $wpdb;
		$was  = array();
		$rows = $wpdb->get_results( $wpdb->prepare(
			"SELECT meta_id, post_id, meta_key, meta_value FROM $wpdb->postmeta WHERE meta_key IN ('_upsell_ids', '_crosssell_ids', '_children') AND meta_value LIKE %s",
			'%i:' . $from . ';%'
		) );
		foreach ( $rows as $row ) {
			$ids = maybe_unserialize( $row->meta_value );
			if ( ! is_array( $ids ) || ! in_array( $from, array_map( 'intval', $ids ), true ) ) {
				continue;
			}
			$was[] = array( (int) $row->post_id, $row->meta_key, $ids );
			$ids   = array_values( array_unique( array_map( fn( $id ) => $from === (int) $id ? $to : (int) $id, $ids ) ) );
			update_post_meta( $row->post_id, $row->meta_key, array_values( array_diff( $ids, array( (int) $row->post_id ) ) ) );
			clean_post_cache( $row->post_id );
		}
		return $was;
	}

	function cetech_options_reviews( $ids, $to ) {
		global $wpdb;
		$from = array();
		foreach ( $ids as $id ) {
			$from[ (int) get_comment( $id )->comment_post_ID ] = 1;
			$wpdb->update( $wpdb->comments, array( 'comment_post_ID' => $to ), array( 'comment_ID' => $id ) );
			clean_comment_cache( $id );
		}
		foreach ( array_merge( array_keys( $from ), array( $to ) ) as $product ) {
			wp_update_comment_count_now( $product );
			WC_Comments::clear_transients( $product );
		}
	}

	function cetech_options_note( $file, $what ) {
		if ( false === file_put_contents( $file, wp_json_encode( $what ) . "\n", FILE_APPEND | LOCK_EX ) ) { // phpcs:ignore
			WP_CLI::error( "\"$file\" cannot be written. Stopped before the next change." );
		}
	}

	function cetech_options_fresh( $ids ) {
		foreach ( array_filter( $ids ) as $id ) {
			wc_delete_product_transients( $id );
			clean_post_cache( $id );
			function_exists( 'rocket_clean_post' ) && rocket_clean_post( $id );
		}
	}

	function cetech_options_do_one( $row, $file ) {
		$plan   = cetech_options_plan( $row );
		$keep   = $plan['keep'];
		$from   = $plan['from'];
		$option = $plan['option'];
		$wanted = $plan['wanted'];
		$path   = $from ? cetech_joined_path( get_permalink( $from->get_id() ) ) : '';
		// Said before anything is changed; what was made is said right after it was made.
		cetech_options_note( $file, array(
			'line'   => $row,
			'keep'   => $keep->get_id(),
			'values' => array_map( fn( $a ) => $a->get_options(), array_filter( $keep->get_attributes(), fn( $a ) => $a->is_taxonomy() ) ),
			'from'   => $from ? array( 'id' => $from->get_id(), 'state' => $from->get_status(), 'sku' => $from->get_sku( 'edit' ), 'unique' => $from->get_global_unique_id( 'edit' ) ) : null,
		) );
		$made = array( 'terms' => array(), 'values' => array(), 'option' => 0, 'named' => array(), 'reviews' => array(), 'stock' => null );
		if ( ! $option ) {
			$names = array();
			foreach ( $row['choice'] as $label => $value ) {
				foreach ( array_keys( $wanted ) as $tax ) {
					cetech_options_same( wc_attribute_label( $tax ), $label ) && $names[ $tax ] = $value;
				}
			}
			foreach ( $plan['new'] as $tax ) {
				list( $wanted[ $tax ], $term, $value ) = cetech_options_value( $keep, $tax, $names[ $tax ] );
				$made['values'][] = array( $tax, $value );
				$term && $made['terms'][] = array( $tax, $term );
				cetech_options_note( $file, array( 'made' => $made ) );
			}
			$siblings = cetech_options_siblings( $keep, $row, $wanted );
			$model    = $siblings[0] ?? wc_get_product( current( $keep->get_children() ) ?: 0 );
			$sku      = $from ? $from->get_sku( 'edit' ) : $row['sku'];
			if ( $from ) {
				$from->set_sku( '' );
				$from->set_global_unique_id( '' );
				$from->save();
			}
			$option = new WC_Product_Variation();
			$option->set_parent_id( $keep->get_id() );
			$option->set_attributes( $wanted );
			$option->set_status( 'publish' );
			$option->set_sku( $sku );
			$option->set_regular_price( (string) $row['price'] );
			$option->set_manage_stock( true );
			$option->set_stock_quantity( (int) ( $row['stock'] ?? 0 ) );
			$option->set_menu_order( count( $keep->get_children() ) + 1 );
			$body = $from ?: $model;
			if ( $body ) {
				foreach ( array( 'weight', 'length', 'width', 'height' ) as $one ) {
					$option->{"set_$one"}( $body->{"get_$one"}( 'edit' ) );
				}
			}
			$siblings && $option->set_tax_class( $model->get_tax_class( 'edit' ) );
			$picture = $from ? $from->get_image_id( 'edit' ) : 0;
			if ( ! $picture ) {
				// The same colour in another size: every choice but the one the price goes by is the same.
				foreach ( array_filter( array_map( 'wc_get_product', $keep->get_children() ) ) as $other ) {
					$differs = array_keys( array_diff_assoc( $wanted, $other->get_attributes() ) );
					if ( 1 === count( $differs ) && count( $wanted ) > 1 && cetech_options_same( wc_attribute_label( $differs[0] ), $row['price_as'] ?? '' ) && $other->get_image_id( 'edit' ) ) {
						$picture = $other->get_image_id( 'edit' );
						break;
					}
				}
			}
			$picture && $option->set_image_id( $picture );
			$made['option'] = $option->save();
			cetech_options_note( $file, array( 'made' => $made ) );
			$siblings && cetech_options_copy_from( $option, $model );
			WC_Product_Variable::sync( $keep->get_id() );
		}
		if ( $from ) {
			$made['reviews'] = array_map( 'intval', get_comments( array( 'post_id' => $from->get_id(), 'type' => 'review', 'status' => 'all', 'fields' => 'ids' ) ) );
			cetech_options_note( $file, array( 'made' => $made ) );
			$made['reviews'] && cetech_options_reviews( $made['reviews'], $keep->get_id() );
			$made['named'] = cetech_options_named( $from->get_id(), $keep->get_id() );
			cetech_options_note( $file, array( 'made' => $made ) );
			// What customers could buy on the page that goes, they can still buy on the page that stays.
			if ( ! $made['option'] && $from->is_in_stock() && ! $option->is_in_stock() ) {
				$made['stock'] = array( $option->get_id(), $option->get_manage_stock( 'edit' ), $option->get_stock_quantity( 'edit' ), $option->get_stock_status( 'edit' ) );
				cetech_options_note( $file, array( 'made' => $made ) );
				$option->set_manage_stock( $from->get_manage_stock( 'edit' ) );
				$option->set_stock_quantity( $from->get_stock_quantity( 'edit' ) );
				$option->set_stock_status( $from->get_stock_status( 'edit' ) );
				$option->save();
				$option->is_type( 'variation' ) && WC_Product_Variable::sync( $keep->get_id() );
			}
			$joined                    = (array) get_option( 'cetech_joined_pages', array() );
			$joined[ $from->get_id() ] = array( 'path' => $path, 'keep' => $keep->get_id(), 'choice' => $option->get_id() === $keep->get_id() ? 0 : $option->get_id() );
			update_option( 'cetech_joined_pages', $joined, false );
			$from = wc_get_product( $from->get_id() );
			$from->set_status( 'private' );
			$from->save();
		}
		cetech_options_fresh( array( $keep->get_id(), $from ? $from->get_id() : 0 ) );
		cetech_options_note( $file, array( 'done' => true ) );
		return $option->get_id();
	}

	function cetech_options_undo_one( $one ) {
		global $wpdb;
		$made = $one['made'] ?? array( 'terms' => array(), 'values' => array(), 'option' => 0, 'named' => array(), 'reviews' => array() );
		$keep = (int) $one['keep'];
		$said = '';
		if ( $made['option'] && wc_get_product( $made['option'] ) ) {
			$option = wc_get_product( $made['option'] );
			$bought = $wpdb->get_var( $wpdb->prepare(
				"SELECT order_item_id FROM {$wpdb->prefix}woocommerce_order_itemmeta WHERE meta_key = '_variation_id' AND meta_value = %d LIMIT 1",
				$made['option']
			) );
			if ( $bought ) {
				$option->set_sku( '' );
				$option->set_status( 'private' );
				$option->save();
				$said = "option {$made['option']} was bought already: switched off, not deleted";
			} else {
				$option->delete( true );
				$product = wc_get_product( $keep );
				if ( $made['values'] ) {
					$attributes = $product->get_attributes();
					foreach ( $made['values'] as list( $tax, $term ) ) {
						$used = $wpdb->get_var( $wpdb->prepare(
							"SELECT m.post_id FROM $wpdb->postmeta m JOIN $wpdb->posts p ON p.ID = m.post_id AND p.post_parent = %d WHERE m.meta_key = %s AND m.meta_value = %s LIMIT 1",
							$keep, "attribute_$tax", get_term( $term, $tax )->slug ?? ''
						) );
						if ( isset( $attributes[ $tax ] ) && ! $used ) {
							$changed = clone $attributes[ $tax ];
							$changed->set_options( array_values( array_diff( $changed->get_options(), array( $term ) ) ) );
							$attributes[ $tax ] = $changed;
						}
					}
					$product->set_attributes( $attributes );
					$product->save();
				}
				foreach ( $made['terms'] as list( $tax, $term ) ) {
					$left = get_term( $term, $tax );
					$left && ! is_wp_error( $left ) && ! get_objects_in_term( $term, $tax ) && wp_delete_term( $term, $tax );
				}
				WC_Product_Variable::sync( $keep );
			}
		}
		if ( $one['from'] ) {
			$id     = (int) $one['from']['id'];
			$joined = (array) get_option( 'cetech_joined_pages', array() );
			unset( $joined[ $id ] );
			update_option( 'cetech_joined_pages', $joined, false );
			foreach ( $made['named'] as list( $post, $key, $ids ) ) {
				update_post_meta( $post, $key, $ids );
				clean_post_cache( $post );
			}
			if ( ! empty( $made['stock'] ) && ( $option = wc_get_product( $made['stock'][0] ) ) ) {
				$option->set_manage_stock( $made['stock'][1] );
				$option->set_stock_quantity( $made['stock'][2] );
				$option->set_stock_status( $made['stock'][3] );
				$option->save();
				$option->is_type( 'variation' ) && WC_Product_Variable::sync( $keep );
			}
			$made['reviews'] && cetech_options_reviews( $made['reviews'], $id );
			$from = wc_get_product( $id );
			$from->set_sku( $one['from']['sku'] );
			$from->set_global_unique_id( $one['from']['unique'] );
			$from->set_status( $one['from']['state'] );
			$from->save();
		}
		cetech_options_fresh( array( $keep, $one['from']['id'] ?? 0 ) );
		return $said;
	}

	function cetech_options( $args ) {
		list( $word, $file ) = array_pad( $args, 2, '' );
		if ( ! function_exists( 'cetech_joined_path' ) ) {
			WP_CLI::error( 'cetech-product-options.php is not in wp-content/mu-plugins. Without it the old addresses lead nowhere. Nothing was changed.' );
		}
		if ( 'undo' === $word ) {
			$lines = is_readable( $file ) ? file( $file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) : array();
			if ( home_url() !== ( json_decode( $lines[0] ?? '', true )['shop'] ?? '' ) ) {
				WP_CLI::error( "\"$file\" is not a way back of this shop. Nothing was changed." );
			}
			$all = array();
			foreach ( array_slice( $lines, 1 ) as $line ) {
				$one = json_decode( $line, true );
				if ( isset( $one['line'] ) ) {
					$all[] = $one;
				} elseif ( isset( $one['made'] ) ) {
					$all[ count( $all ) - 1 ]['made'] = $one['made'];
				}
			}
			foreach ( array_reverse( $all ) as $one ) {
				$said = cetech_options_undo_one( $one );
				$said && WP_CLI::warning( $said );
				usleep( 1000 * (int) ( $args[2] ?? 100 ) );
			}
			WP_CLI::success( count( $all ) . ' taken back.' );
			return;
		}
		if ( ! in_array( $word, array( 'look', 'do' ), true ) ) {
			WP_CLI::error( 'Say look, do or undo. README.md says how.' );
		}
		$list = cetech_options_list( $file );
		$note = $args[2] ?? '';
		if ( 'do' === $word ) {
			if ( ! $note || file_exists( $note ) ) {
				WP_CLI::error( 'Name a new file for the way back. Nothing was changed.' );
			}
			cetech_options_note( $note, array( 'shop' => home_url(), 'at' => gmdate( 'c' ) ) );
		}
		$most  = 'do' === $word ? (int) ( $args[3] ?? 0 ) : 0;
		$count = array( 'new options' => 0, 'pages joined' => 0, 'left alone' => 0 );
		$ends  = array(); // Pages of this list that go: nothing may lead to them.
		foreach ( $list as $row ) {
			$ends[ (int) ( $row['from'] ?? 0 ) ] = 1;
		}
		foreach ( $list as $row ) {
			$name = "{$row['keep']} " . implode( ', ', $row['choice'] ?? array( 'one page' ) ) . ( empty( $row['from'] ) ? '' : " (page {$row['from']})" );
			try {
				if ( isset( $ends[ (int) $row['keep'] ] ) ) {
					throw new Cetech_Options_Stop( 'the page that stays goes away itself in this list' );
				}
				$plan  = cetech_options_plan( $row );
				$start = microtime( true );
				if ( 'do' === $word ) {
					cetech_options_do_one( $row, $note );
				}
				$plan['option'] || ++$count['new options'];
				$plan['from'] && ++$count['pages joined'];
				$slow = microtime( true ) - $start > 20;
			} catch ( Cetech_Options_Stop $why ) {
				++$count['left alone'];
				WP_CLI::log( "$name: left alone, " . $why->getMessage() );
				continue;
			}
			if ( 'do' === $word ) {
				if ( $slow ) {
					WP_CLI::warning( "The shop took more than 20 seconds for $name. Stopped. Say the same again when it is quicker, with a new file." );
					break;
				}
				if ( $most && $count['new options'] + $count['pages joined'] >= $most ) {
					break;
				}
				usleep( 1000 * (int) ( $args[4] ?? 100 ) );
			}
		}
		WP_CLI::success( ( 'do' === $word ? '' : 'Would be: ' ) . implode( ', ', array_map( fn( $k, $n ) => "$n $k", array_keys( $count ), $count ) ) . '.' );
	}
}

cetech_options( $args );
