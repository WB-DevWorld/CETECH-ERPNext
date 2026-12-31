<?php
/**
 * Products that show "Add to cart" at a WooCommerce shop and cannot be bought, because their stock is
 * counted and the count is 0 while they still stand as in stock. README.md says when to use which word.
 *
 *   wp eval-file zero_counts.php look
 *   wp eval-file zero_counts.php first [how many] [file with the most visited products]
 *   wp eval-file zero_counts.php soldout <file for the way back> [how many at most]
 *   wp eval-file zero_counts.php uncount <file for the way back> [how many at most]
 *   wp eval-file zero_counts.php reopen  <file for the way back> [how many at most]
 *   wp eval-file zero_counts.php free    <file for the way back> [how many at most]
 *   wp eval-file zero_counts.php undo    <the same file>
 *
 * "look" and "first" change nothing. The others write each product's old values into the file before they change it.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_zero_counts' ) ) {

	/** The products and choices a visitor sees as in stock, counted, with nothing left and no back orders. */
	function cetech_zero_counts() {
		global $wpdb;
		$ids = array_map(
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
				GROUP BY p.ID ORDER BY p.post_type = 'product_variation', p.ID"
			)
		);
		// A product whose choices count for themselves and have goods is in stock, whatever its own count says.
		return array_values(
			array_filter(
				$ids,
				function ( $id ) {
					$product = wc_get_product( $id );
					return $product && ! ( cetech_counts_for_its_choices( $product ) && cetech_a_choice_can_be_bought( $product ) && ! cetech_choices_that_follow( $product ) );
				}
			)
		);
	}

	/** Whether a product counts the stock of its choices. It comes before its choices in every list here. */
	function cetech_counts_for_its_choices( $product ) {
		return $product->is_type( 'variable' ) && $product->get_manage_stock( 'edit' );
	}

	/** Whether one of its choices has a count of its own and can be bought, whatever the product itself counts. */
	function cetech_a_choice_can_be_bought( $product ) {
		foreach ( $product->get_children() as $id ) {
			$choice = wc_get_product( $id );
			if ( $choice && 'publish' === $choice->get_status() && $choice->get_manage_stock( 'edit' ) && $choice->is_in_stock() && $choice->has_enough_stock( 1 ) ) {
				return true;
			}
		}
		return false;
	}

	/** The choices without a count of their own that stand as in stock: they go out of stock with the product. */
	function cetech_choices_that_follow( $product ) {
		return array_values(
			array_filter(
				$product->get_children(),
				function ( $id ) {
					$choice = wc_get_product( $id );
					return $choice && ! $choice->get_manage_stock( 'edit' ) && 'instock' === $choice->get_stock_status( 'edit' );
				}
			)
		);
	}

	/**
	 * Products that count 0 for themselves while every choice has a count of its own and one can be bought.
	 * WooCommerce goes by the product's own count: it says out of stock over all of them as soon as anything is
	 * saved, a sale too. "outofstock" gives those where that has happened, "instock" those where it will.
	 * With $mixed: those where some choice has no count of its own, so that a person has to give it one first.
	 */
	function cetech_own_count_in_the_way( $status, $mixed = false ) {
		global $wpdb;
		$ids = $wpdb->get_col(
			$wpdb->prepare(
				"SELECT p.ID FROM {$wpdb->posts} p
				JOIN {$wpdb->postmeta} counted ON counted.post_id = p.ID AND counted.meta_key = '_manage_stock' AND counted.meta_value = 'yes'
				JOIN {$wpdb->postmeta} status ON status.post_id = p.ID AND status.meta_key = '_stock_status' AND status.meta_value = %s
				LEFT JOIN {$wpdb->postmeta} stock ON stock.post_id = p.ID AND stock.meta_key = '_stock'
				WHERE p.post_status = 'publish' AND p.post_type = 'product'
					AND CAST( COALESCE( NULLIF( stock.meta_value, '' ), '0' ) AS DECIMAL(18,4) ) <= 0
					AND EXISTS ( SELECT 1 FROM {$wpdb->posts} choice WHERE choice.post_parent = p.ID AND choice.post_type = 'product_variation' AND choice.post_status = 'publish' )
				GROUP BY p.ID ORDER BY p.ID",
				$status
			)
		);
		return array_values(
			array_filter(
				array_map( 'intval', $ids ),
				function ( $id ) use ( $mixed ) {
					$product = wc_get_product( $id );
					if ( ! $product || ! cetech_counts_for_its_choices( $product ) || ! cetech_a_choice_can_be_bought( $product ) ) {
						return false;
					}
					foreach ( $product->get_children() as $choice ) {
						$choice = wc_get_product( $choice );
						if ( $choice && ! $choice->get_manage_stock( 'edit' ) ) {
							return $mixed;
						}
					}
					return ! $mixed;
				}
			)
		);
	}

	/** Whether "uncount" leaves this one alone: without a count of its own, a choice would follow its product's. */
	function cetech_not_without_a_count( $product ) {
		$main = $product->is_type( 'variation' ) ? wc_get_product( $product->get_parent_id() ) : null;
		return cetech_counts_for_its_choices( $product ) || ( $main && cetech_counts_for_its_choices( $main ) );
	}

	/** The stock status alone, without WooCommerce's saving, which would work it out again from the counts. */
	function cetech_only_say( $id, $status ) {
		global $wpdb;
		update_post_meta( $id, '_stock_status', $status );
		$wpdb->update( $wpdb->prefix . 'wc_product_meta_lookup', array( 'stock_status' => $status ), array( 'product_id' => $id ) );
		if ( 'instock' === $status ) {
			wp_remove_object_terms( $id, 'outofstock', 'product_visibility' );
		} elseif ( 'product' === get_post_type( $id ) ) {
			wp_set_object_terms( $id, 'outofstock', 'product_visibility', true );
		}
		clean_post_cache( $id );
	}

	/** A product as in stock again although its count is 0. WooCommerce's own saving never leaves it so. */
	function cetech_call_it_in_stock( $id ) {
		cetech_only_say( $id, 'instock' );
		wc_delete_product_transients( $id );
		$main = 'product_variation' === get_post_type( $id ) ? wc_get_product( wp_get_post_parent_id( $id ) ) : null;
		if ( $main ) {
			// Saving a product that counts for itself would put it, and what follows it, out of stock again.
			if ( ! cetech_counts_for_its_choices( $main ) ) {
				WC_Product_Variable::sync_stock_status( $main );
			}
			wc_delete_product_transients( $main->get_id() );
		}
	}

	/** After a choice was saved, WooCommerce saves its product too, when the run ends. */
	function cetech_leave_its_product_alone( $main ) {
		global $wc_deferred_product_sync;
		$wc_deferred_product_sync = array_values( array_diff( array_map( 'intval', (array) $wc_deferred_product_sync ), array( $main ) ) );
	}

	/** What of a product a customer finds sold out: "all of it", or the names of those choices. Empty: nothing. */
	function cetech_sold_out_of( $product ) {
		if ( ! $product->is_in_stock() && ! $product->is_type( 'variable' ) ) {
			return 'all of it';
		}
		$out = array();
		foreach ( $product->is_type( 'variable' ) ? $product->get_children() : array() as $id ) {
			$choice = wc_get_product( $id );
			if ( $choice && 'publish' === $choice->get_status() && ! ( $choice->is_in_stock() && $choice->has_enough_stock( 1 ) ) ) {
				$out[] = $choice->get_sku( 'edit' ) . ' ' . wp_strip_all_tags( wc_get_formatted_variation( $choice, true, false ) );
			}
		}
		return implode( ', ', $out );
	}

	/** Numbers of the published products sold out in whole or in part, the ones that sold most first. */
	function cetech_sold_out_by_sales() {
		global $wpdb;
		return array_map(
			'intval',
			$wpdb->get_col(
				"SELECT p.ID FROM {$wpdb->posts} p
				JOIN {$wpdb->prefix}wc_product_meta_lookup seen ON seen.product_id = p.ID
				WHERE p.post_type = 'product' AND p.post_status = 'publish' AND seen.total_sales > 0
					AND ( seen.stock_status = 'outofstock' OR EXISTS (
						SELECT 1 FROM {$wpdb->posts} choice
						JOIN {$wpdb->prefix}wc_product_meta_lookup its ON its.product_id = choice.ID AND its.stock_status = 'outofstock'
						WHERE choice.post_parent = p.ID AND choice.post_type = 'product_variation' AND choice.post_status = 'publish'
					) )
				ORDER BY seen.total_sales DESC, p.ID"
			)
		);
	}

	/** A line of a list made elsewhere, a product's number, SKU or address, as the number of its product here. */
	function cetech_product_of( $line ) {
		$line = trim( $line, " \t\r\n\"',;" );
		if ( str_contains( $line, '://' ) ) {
			$id = url_to_postid( home_url( (string) preg_replace( '#^' . preg_quote( (string) wp_parse_url( home_url(), PHP_URL_PATH ), '#' ) . '(?=/)#', '', (string) wp_parse_url( $line, PHP_URL_PATH ) ) ) );
		} else {
			$id = wc_get_product_id_by_sku( $line );
			$id = $id ? $id : absint( $line );
		}
		$product = $id ? wc_get_product( $id ) : null;
		return $product ? ( $product->is_type( 'variation' ) ? $product->get_parent_id() : $product->get_id() ) : 0;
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
		$ids     = 'reopen' === $what ? cetech_own_count_in_the_way( 'outofstock' ) : ( 'free' === $what ? cetech_own_count_in_the_way( 'instock' ) : cetech_zero_counts() );
		foreach ( $ids as $id ) {
			if ( $most && $changed >= $most ) {
				break;
			}
			$product = wc_get_product( $id );
			if ( ! $product || ( 'uncount' === $what && cetech_not_without_a_count( $product ) ) ) {
				continue;
			}
			$counts = cetech_counts_for_its_choices( $product );
			// One of its choices has goods of its own: the product stays, only the choices that follow it are sold out.
			$stays  = 'soldout' === $what && $counts && cetech_a_choice_can_be_bought( $product );
			$before = array(
				'id'      => $id,
				'what'    => $what,
				'stock'   => $product->get_stock_quantity( 'edit' ),
				'low'     => $product->get_low_stock_amount( 'edit' ),
				'status'  => $product->get_stock_status( 'edit' ),
				'choices' => $counts ? cetech_choices_that_follow( $product ) : array(),
				'stays'   => $stays,
			);
			// Written first: a run that is cut off can be taken back as far as it came.
			if ( ! fwrite( $out, wp_json_encode( $before ) . "\n" ) || ! fflush( $out ) ) {
				WP_CLI::error( "$file cannot be written any more. $changed products were changed; stopped here." );
			}
			if ( $stays ) {
				foreach ( $before['choices'] as $choice ) {
					cetech_only_say( $choice, 'outofstock' );
				}
				wc_delete_product_transients( $id );
			} else {
				if ( 'soldout' === $what ) {
					$product->set_stock_status( 'outofstock' );
				} else {
					$product->set_manage_stock( false );
					$product->set_stock_status( 'instock' );
				}
				$product->save();
			}
			$main = $product->is_type( 'variation' ) ? wc_get_product( $product->get_parent_id() ) : null;
			if ( $main && cetech_counts_for_its_choices( $main ) && cetech_a_choice_can_be_bought( $main ) ) {
				cetech_leave_its_product_alone( $main->get_id() );
			}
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
				? $product->get_manage_stock( 'edit' ) && $product->get_stock_quantity( 'edit' ) <= 0 && ( empty( $was['stays'] ) ? 'outofstock' : 'instock' ) === $product->get_stock_status( 'edit' )
				: ! $product->get_manage_stock( 'edit' ) && 'instock' === $product->get_stock_status( 'edit' );
			if ( ! $as_we_left_it ) {
				++$left;
				continue;
			}
			if ( 'soldout' !== $was['what'] ) {
				$product->set_manage_stock( true );
				$product->set_stock_quantity( $was['stock'] ?? 0 );
				$product->set_low_stock_amount( $was['low'] ?? '' );
				$product->save();
			}
			// Saving it with its count shut it again, which is how "reopen" had found it.
			if ( 'instock' === ( $was['status'] ?? 'instock' ) ) {
				cetech_call_it_in_stock( $was['id'] );
			}
			foreach ( $was['choices'] ?? array() as $choice ) {
				$follows = wc_get_product( $choice );
				if ( $follows && ! $follows->get_manage_stock( 'edit' ) && 'outofstock' === $follows->get_stock_status( 'edit' ) ) {
					cetech_call_it_in_stock( $choice );
				}
			}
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
	$shut  = cetech_own_count_in_the_way( 'outofstock' );
	$next  = cetech_own_count_in_the_way( 'instock' );
	$hand  = array_merge( cetech_own_count_in_the_way( 'outofstock', true ), cetech_own_count_in_the_way( 'instock', true ) );
	$list  = function ( $ids, $said ) {
		foreach ( $ids as $id ) {
			$product = wc_get_product( $id );
			$why     = $said;
			if ( ! $why && cetech_counts_for_its_choices( $product ) ) {
				$why = cetech_a_choice_can_be_bought( $product ) ? 'only its choices without a count of their own' : 'with the choices that go by its count';
			}
			WP_CLI::log( sprintf( '%d;%s;%s;%s', $id, $product->get_sku( 'edit' ), str_replace( ';', ',', $product->get_name() ), $why ) );
		}
	};
	WP_CLI::log( 'number;SKU;name;note' );
	$list( $found, '' );
	$list( $shut, 'reopen: says out of stock, and a choice can be bought' );
	$list( $next, 'free: will say out of stock at the next sale of any choice' );
	$list( $hand, 'by hand: give every choice a count of its own, then take the tick Manage stock off the product' );
	WP_CLI::success( sprintf( '%d products and choices show Add to cart and cannot be bought (soldout). %d products say out of stock although one of their choices can be bought (reopen), %d will say so at their next sale (free), and %d of that kind need a person. Nothing was changed.', count( $found ), count( $shut ), count( $next ), count( $hand ) ) );
} elseif ( 'first' === $what ) {
	$most  = absint( $file ) ? absint( $file ) : 30;
	$named = array();
	$lost  = 0;
	if ( ! empty( $words[2] ) ) {
		if ( ! is_readable( $words[2] ) ) {
			WP_CLI::error( $words[2] . ' cannot be read.' );
		}
		foreach ( file( $words[2], FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) as $line ) {
			$id = cetech_product_of( $line );
			$id ? $named[] = $id : ++$lost;
		}
	}
	WP_CLI::log( 'number;SKU;sold so far;on the list;name;sold out now' );
	$shown = 0;
	foreach ( array_unique( array_merge( $named, cetech_sold_out_by_sales() ) ) as $id ) {
		$product = wc_get_product( $id );
		$out     = $product ? cetech_sold_out_of( $product ) : '';
		if ( ! $out ) {
			continue;
		}
		WP_CLI::log( sprintf( '%d;%s;%d;%s;%s;%s', $id, $product->get_sku( 'edit' ), $product->get_total_sales( 'edit' ), in_array( $id, $named, true ) ? 'yes' : '', str_replace( ';', ',', $product->get_name() ), str_replace( ';', ',', $out ) ) );
		if ( ++$shown >= $most ) {
			break;
		}
	}
	WP_CLI::success( "$shown products to count first." . ( $lost ? " $lost lines of the list name no product here." : '' ) . ' Nothing was changed.' );
} elseif ( in_array( $what, array( 'soldout', 'uncount', 'reopen', 'free' ), true ) && $file ) {
	$changed = cetech_change_zero_counts( $what, $file, absint( $words[2] ?? 0 ) );
	$said    = array(
		'soldout' => 'sold out until somebody counts them',
		'uncount' => 'sold without a count',
		'reopen'  => 'open again, each choice by its own count',
		'free'    => 'open by the counts of their choices alone',
	);
	WP_CLI::success( sprintf( '%d changed (%s). The way back is in %s. Empty the shop\'s page cache now.', $changed, $said[ $what ], $file ) );
} elseif ( 'undo' === $what && $file ) {
	list( $back, $left ) = cetech_undo_zero_counts( $file );
	WP_CLI::success( "$back are as they were. $left were changed by somebody since and were left alone." );
} else {
	WP_CLI::error( 'Say look or first, or soldout, uncount, reopen, free or undo with a file name.' );
}
