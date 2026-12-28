<?php
/**
 * Opens a list of products at a WooCommerce shop batch by batch: each product of a batch, or each of its
 * sizes and colours, gets the same count and is in stock; products whose batch has not come are out of stock.
 * README.md says when to use which word. The list stays private: a file "batch,product_id".
 *
 *   wp eval-file weekly_batches.php look  <plan.csv>
 *   wp eval-file weekly_batches.php open  <plan.csv> <batch> <count> <file for the way back> [how many at most] [pause]
 *   wp eval-file weekly_batches.php hold  <plan.csv> <plan|everything> <file for the way back> [how many at most] [pause]
 *   wp eval-file weekly_batches.php check <plan.csv> <batch, or "waiting"> <count> <report.csv>
 *   wp eval-file weekly_batches.php undo  <a file for the way back>
 *
 * "hold ... plan" closes the products of the later batches, "everything" also what is published outside the plan.
 * Product numbers in the environment variable LEAVE_OPEN (with commas between) are passed over by "hold".
 * "pause" is in thousandths of a second after each product, for a shop that gets slow.
 *
 * "look" and "check" change nothing at the shop. Only stock fields are written, and two hidden notes on the product.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_batches_plan' ) ) {

	/** Says when a product, size or colour was opened, by which batch and with which count. Never opened twice. */
	define( 'CETECH_BATCH_OPENED', '_cetech_batch_opened' );
	/** What it was before its product was put out of stock until its batch comes. */
	define( 'CETECH_BATCH_HELD', '_cetech_batch_held' );

	/** Seconds one product may take before a run stops by itself. */
	define( 'CETECH_BATCH_SLOW', 20 );

	/** The plan as batch => product numbers, or a sentence that says what is wrong with it. */
	function cetech_batches_plan( $file ) {
		$lines = is_readable( $file ) ? file( $file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) : array();
		$plan  = array();
		$seen  = array();
		foreach ( $lines as $n => $line ) {
			if ( 0 === $n && ! ctype_digit( $line[0] ) ) {
				continue;
			}
			$cells = array_map( 'trim', str_getcsv( $line, ',', '"', '' ) );
			if ( count( $cells ) < 2 || ! ctype_digit( $cells[0] ) || ! ctype_digit( $cells[1] ) || ! (int) $cells[0] || ! (int) $cells[1] ) {
				return 'Line ' . ( $n + 1 ) . ' is not "batch,product number".';
			}
			if ( isset( $seen[ $cells[1] ] ) ) {
				return "Product {$cells[1]} is in the plan twice.";
			}
			$seen[ $cells[1] ]          = true;
			$plan[ (int) $cells[0] ][] = (int) $cells[1];
		}
		ksort( $plan );
		return $plan ? $plan : 'The plan cannot be read or is empty.';
	}

	/** Why a product of the plan cannot be opened, or nothing. */
	function cetech_batches_problem( $id, $product ) {
		if ( ! $product || $product->is_type( 'variation' ) || $product->get_id() !== $id ) {
			return 'no such product at the shop';
		}
		if ( 'publish' !== $product->get_status() ) {
			return 'not published (' . $product->get_status() . ')';
		}
		if ( ! $product->is_type( array( 'simple', 'variable' ) ) ) {
			return 'a kind of product without stock of its own (' . $product->get_type() . ')';
		}
		return $product->is_type( 'variable' ) && ! cetech_batches_sold_as( $product ) ? 'none of its sizes or colours is enabled' : '';
	}

	/** What a customer puts in the basket: the product itself, or its enabled sizes and colours. */
	function cetech_batches_sold_as( $product ) {
		if ( ! $product->is_type( 'variable' ) ) {
			return array( $product );
		}
		$choices = array_filter( array_map( 'wc_get_product', $product->get_children() ) );
		return array_values( array_filter( $choices, fn( $choice ) => 'publish' === $choice->get_status() ) );
	}

	function cetech_batches_state( $product ) {
		$count = $product->get_stock_quantity( 'edit' );
		return array(
			'counted'    => (bool) $product->get_manage_stock( 'edit' ),
			'stock'      => null === $count ? null : (float) $count,
			'status'     => $product->get_stock_status( 'edit' ),
			'low'        => $product->get_low_stock_amount( 'edit' ),
			'backorders' => $product->get_backorders( 'edit' ),
		);
	}

	/** Keeps the old values, first in the file and then on the product itself. Stops the run when the file fails. */
	function cetech_batches_keep( $out, $product, $did ) {
		$before = cetech_batches_state( $product );
		$line   = array( 'id' => $product->get_id(), 'did' => $did, 'before' => $before );
		if ( $before['counted'] && $product->is_type( 'variable' ) ) {
			// Giving the product its count back gives these its stock status, so each one's own is kept too.
			foreach ( array_filter( array_map( 'wc_get_product', $product->get_children() ) ) as $choice ) {
				if ( ! $choice->get_manage_stock( 'edit' ) ) {
					$line['choices'][ $choice->get_id() ] = $choice->get_stock_status( 'edit' );
				}
			}
		}
		$line = wp_json_encode( $line ) . "\n";
		if ( strlen( $line ) !== fwrite( $out, $line ) || ! fflush( $out ) ) {
			WP_CLI::error( 'The file for the way back cannot be written any more. Stopped before the next change.' );
		}
		return $before;
	}

	/** A person typed a count since the product was put on hold, or the shop has goods of it: that count stays. */
	function cetech_batches_counted_by_staff( $product ) {
		return $product->get_manage_stock( 'edit' ) && $product->get_stock_quantity( 'edit' ) > 0;
	}

	/** Works out a product with choices from them once, now, and not again when the run ends. */
	function cetech_batches_sync( $id ) {
		WC_Product_Variable::sync( $id );
		cetech_batches_no_later_sync( $id );
	}

	function cetech_batches_no_later_sync( $id ) {
		global $wc_deferred_product_sync;
		$wc_deferred_product_sync = array_values( array_diff( array_map( 'intval', (array) $wc_deferred_product_sync ), array( $id ) ) );
	}

	/**
	 * Opens one product. Batch 1 sets every count, as its owner decided; a later batch leaves a count above 0,
	 * because somebody typed it after the product was put on hold. Gives back a sentence for the log.
	 */
	function cetech_batches_open( $id, $batch, $count, $out ) {
		$product = wc_get_product( $id );
		$problem = cetech_batches_problem( $id, $product );
		if ( $problem ) {
			return array( 'failed', $problem );
		}
		if ( $product->get_meta( CETECH_BATCH_OPENED, true, 'edit' ) ) {
			return array( 'already', 'opened before' );
		}
		$note = array( 'batch' => $batch, 'count' => $count, 'at' => gmdate( 'c' ) );
		$kept = 0;
		foreach ( cetech_batches_sold_as( $product ) as $sold ) {
			// A run that was cut off goes on where it stopped: what was opened may have been sold since.
			if ( $sold->get_meta( CETECH_BATCH_OPENED, true, 'edit' ) ) {
				continue;
			}
			$stays = $batch > 1 && cetech_batches_counted_by_staff( $sold );
			cetech_batches_keep( $out, $sold, 'open' );
			if ( $stays ) {
				++$kept;
			} else {
				$sold->set_manage_stock( true );
				$sold->set_stock_quantity( $count );
				$sold->set_stock_status( 'instock' );
			}
			$sold->update_meta_data( CETECH_BATCH_OPENED, $note + array( 'kept' => $stays ) );
			$sold->save();
		}
		if ( $product->is_type( 'variable' ) ) {
			// It goes by its choices alone: a count of its own would close all of them at the next sale.
			$product = wc_get_product( $id );
			cetech_batches_keep( $out, $product, 'open' );
			$product->set_manage_stock( false );
			$product->update_meta_data( CETECH_BATCH_OPENED, $note + array( 'kept' => (bool) $kept ) );
			$product->save();
			cetech_batches_sync( $id );
		}
		// The stored page of an opened product shows its goods at once. After "hold" the whole page cache is emptied once.
		if ( function_exists( 'rocket_clean_post' ) ) {
			rocket_clean_post( $id );
		}
		return array( 'opened', $kept ? "$kept kept the count somebody had typed" : '' );
	}

	/** Out of stock until its batch comes. Counting is switched off, or the count would open it at the next save. */
	function cetech_batches_hold( $id, $out ) {
		$product = wc_get_product( $id );
		if ( ! $product || $product->is_type( 'variation' ) ) {
			return array( 'failed', 'no such product at the shop' );
		}
		$held = $product->get_meta( CETECH_BATCH_HELD, true, 'edit' );
		if ( $product->get_meta( CETECH_BATCH_OPENED, true, 'edit' ) || ( $held && empty( $held['unfinished'] ) ) ) {
			return array( 'already', 'opened or put on hold before' );
		}
		if ( ! $product->is_type( array( 'simple', 'variable' ) ) ) {
			return array( 'failed', 'a kind of product without stock of its own (' . $product->get_type() . ')' );
		}
		$all  = $product->is_type( 'variable' ) ? array_filter( array_map( 'wc_get_product', $product->get_children() ) ) : array( $product );
		$open = array_filter( $all, fn( $sold ) => $sold->is_in_stock() );
		if ( ! $held && ! $open && ! $product->is_in_stock() ) {
			return array( 'already', 'out of stock' );
		}
		// With choices the product goes first: when its own count goes, WooCommerce gives them all its stock status.
		if ( $product->is_type( 'variable' ) && ! $held ) {
			$held = cetech_batches_keep( $out, $product, 'hold' );
			$product->set_manage_stock( false );
			$product->set_stock_status( 'outofstock' );
			$product->update_meta_data( CETECH_BATCH_HELD, $held + array( 'unfinished' => true ) );
			$product->save();
			$all = array_filter( array_map( 'wc_get_product', $product->get_children() ) );
		}
		foreach ( $all as $sold ) {
			// Out of stock by its own word already: left as it is. Beside a count of its product it would follow that count.
			if ( $sold->get_meta( CETECH_BATCH_HELD, true, 'edit' ) || 'outofstock' === $sold->get_stock_status( 'edit' ) ) {
				continue;
			}
			$before = cetech_batches_keep( $out, $sold, 'hold' );
			$sold->set_manage_stock( false );
			$sold->set_stock_status( 'outofstock' );
			$sold->update_meta_data( CETECH_BATCH_HELD, $before );
			$sold->save();
		}
		if ( $product->is_type( 'variable' ) ) {
			unset( $held['unfinished'] );
			$product = wc_get_product( $id );
			$product->update_meta_data( CETECH_BATCH_HELD, $held );
			$product->save();
			cetech_batches_sync( $id );
		}
		return array( 'held', '' );
	}

	/** Whether a product is still as the program left it: nobody sold one, typed a count or opened it since. */
	function cetech_batches_as_left( $product, $was ) {
		$opened = $product->get_meta( CETECH_BATCH_OPENED, true, 'edit' );
		$now    = cetech_batches_state( $product );
		if ( 'hold' === $was['did'] ) {
			return ! $opened && ! $now['counted'] && ( $product->is_type( 'variable' ) || 'outofstock' === $now['status'] );
		}
		if ( $product->is_type( 'variable' ) ) {
			return $opened && ! $now['counted'];
		}
		return $opened && $now['counted'] && (float) $now['stock'] === (float) ( empty( $opened['kept'] ) ? $opened['count'] : $was['before']['stock'] );
	}

	/** Back to the old values, but only what is still as the program left it: a sale or a typed count since stands. */
	function cetech_batches_undo( $file ) {
		$lines = is_readable( $file ) ? file( $file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) : array();
		$left  = array();
		$mains = array();
		$rest  = array();
		// Looked at first, all of them: a product that gets its own count back gives its choices a stock status too.
		foreach ( $lines as $n => $line ) {
			$was     = json_decode( $line, true );
			$product = is_array( $was ) ? wc_get_product( $was['id'] ) : null;
			if ( ! $product || ! cetech_batches_as_left( $product, $was ) ) {
				$left[] = $was['id'] ?? 'line ' . ( $n + 1 );
			} elseif ( $product->is_type( 'variable' ) ) {
				$mains[] = $was;
			} else {
				$rest[] = $was;
			}
			if ( 0 === $n % 200 ) {
				wp_cache_flush_runtime();
			}
		}
		foreach ( array_merge( $mains, $rest ) as $n => $was ) {
			$product = wc_get_product( $was['id'] );
			$before  = $was['before'];
			$product->delete_meta_data( 'hold' === $was['did'] ? CETECH_BATCH_HELD : CETECH_BATCH_OPENED );
			$product->set_manage_stock( $before['counted'] );
			$product->set_stock_quantity( $before['counted'] ? $before['stock'] : null );
			$product->set_low_stock_amount( $before['low'] );
			$product->set_backorders( $before['backorders'] );
			$product->set_stock_status( $before['status'] );
			$product->save();
			if ( 0 === $n % 200 ) {
				wp_cache_flush_runtime();
			}
		}
		// Without a count of its own, a choice had a stock status of its own: one from each kind of line.
		$own = array();
		foreach ( $mains as $was ) {
			$own += $was['choices'] ?? array();
		}
		foreach ( $rest as $was ) {
			if ( ! $was['before']['counted'] ) {
				$own[ $was['id'] ] = $was['before']['status'];
			}
		}
		foreach ( $own as $id => $status ) {
			$sold = wc_get_product( $id );
			if ( $sold && ! $sold->get_manage_stock( 'edit' ) && $status !== $sold->get_stock_status( 'edit' ) ) {
				// Past WooCommerce's saving, which would give a choice the product's stock status again.
				global $wpdb;
				update_post_meta( $id, '_stock_status', $status );
				$wpdb->update( $wpdb->prefix . 'wc_product_meta_lookup', array( 'stock_status' => $status ), array( 'product_id' => $id ) );
				clean_post_cache( $id );
			}
		}
		foreach ( $mains as $was ) {
			$was['before']['counted'] ? cetech_batches_no_later_sync( $was['id'] ) : cetech_batches_sync( $was['id'] );
		}
		return array( count( $mains ) + count( $rest ), $left );
	}

	/** One line for each thing a customer can buy, read afresh from the shop. */
	function cetech_batches_lines( $batch, $id, $count ) {
		$product = wc_get_product( $id );
		$problem = cetech_batches_problem( $id, $product );
		if ( $problem ) {
			return array( array( $batch, $id, '', '', '', '', '', '', '', '', '', '', 'Failed', $problem ) );
		}
		$lines = array();
		foreach ( cetech_batches_sold_as( $product ) as $sold ) {
			$opened = $sold->get_meta( CETECH_BATCH_OPENED, true, 'edit' );
			$held   = $sold->get_meta( CETECH_BATCH_HELD, true, 'edit' );
			$notes  = array();
			$can    = $product->is_in_stock() && $sold->is_purchasable() && $sold->is_in_stock() && $sold->has_enough_stock( 1 );
			if ( '' === (string) $sold->get_price( 'edit' ) || (float) $sold->get_price( 'edit' ) <= 0 ) {
				$notes[] = 'no price';
			}
			if ( '' === (string) $sold->get_sku( 'edit' ) ) {
				$notes[] = 'no SKU of its own';
			}
			if ( 'no' !== $sold->get_backorders( 'edit' ) ) {
				$notes[] = 'may be ordered beyond the count (back orders)';
			}
			if ( ! in_array( $product->get_catalog_visibility( 'edit' ), array( 'visible', 'catalog' ), true ) ) {
				$notes[] = 'not shown in the shop\'s lists';
			}
			if ( $opened && ! empty( $opened['kept'] ) ) {
				$notes[] = 'kept the count somebody had typed';
			} elseif ( $opened && (float) $sold->get_stock_quantity() !== (float) $count ) {
				$notes[] = 'count changed since it was opened (sold or typed)';
			}
			if ( $opened ) {
				$result = $can ? 'Success' : 'Failed';
			} else {
				$result = $can ? 'Pending, can be bought' : 'Pending';
			}
			$lines[] = array(
				$batch,
				$id,
				$sold->get_id(),
				$sold->get_sku( 'edit' ),
				$product->get_name(),
				$sold->is_type( 'variation' ) ? wp_strip_all_tags( wc_get_formatted_variation( $sold, true, false ) ) : '',
				$sold->get_price( 'edit' ),
				$count,
				$sold->get_manage_stock() ? $sold->get_stock_quantity() : '',
				$sold->is_in_stock() ? 'In Stock' : 'Out of Stock',
				$opened['at'] ?? '',
				$held['stock'] ?? '',
				$result,
				implode( '; ', $notes ),
			);
		}
		return $lines;
	}

	/** Published products the plan does not name. */
	function cetech_batches_outside( $plan ) {
		global $wpdb;
		$all = array_map( 'intval', $wpdb->get_col( "SELECT ID FROM {$wpdb->posts} WHERE post_type = 'product' AND post_status = 'publish' ORDER BY ID" ) );
		return array_values( array_diff( $all, array_merge( ...array_values( $plan ) ) ) );
	}

	function cetech_batches_new_file( $file ) {
		$out = $file && ! file_exists( $file ) ? fopen( $file, 'x' ) : false;
		if ( ! $out ) {
			WP_CLI::error( 'Give a new file name that can be written: an earlier file is never written over. Nothing was changed.' );
		}
		return $out;
	}
}

$words = $args ?? array();
$what  = $words[0] ?? '';

if ( 'undo' === $what && ! empty( $words[1] ) ) {
	list( $back, $left ) = cetech_batches_undo( $words[1] );
	WP_CLI::success( "$back are as they were. " . count( $left ) . ' were changed since and were left alone' . ( $left ? ': ' . implode( ', ', $left ) : '' ) . '. Empty the page cache now.' );
	return;
}

$plan = in_array( $what, array( 'look', 'open', 'hold', 'check' ), true ) ? cetech_batches_plan( $words[1] ?? '' ) : 'Say look, open, hold, check or undo.';
if ( is_string( $plan ) ) {
	WP_CLI::error( $plan );
}
if ( 'yes' !== get_option( 'woocommerce_manage_stock' ) ) {
	WP_CLI::error( 'This shop does not count stock at all (WooCommerce, Settings, Products, Inventory).' );
}

// Later batches are what "hold" is about: whatever a run of "open" has not reached yet.
if ( 'look' === $what ) {
	WP_CLI::log( 'Sold-out products are ' . ( 'yes' === get_option( 'woocommerce_hide_out_of_stock_items' ) ? 'HIDDEN from' : 'shown in' ) . ' the lists of this shop.' );
	WP_CLI::log( 'batch;products;opened;on hold;can be bought now;cannot be opened' );
	$bad = array();
	foreach ( $plan as $batch => $ids ) {
		$n = array( 0, 0, 0, 0 );
		foreach ( $ids as $id ) {
			$product = wc_get_product( $id );
			$problem = cetech_batches_problem( $id, $product );
			if ( $problem ) {
				++$n[3];
				$bad[] = "$id;$problem";
			}
			if ( $product ) {
				$n[0] += (int) (bool) $product->get_meta( CETECH_BATCH_OPENED, true, 'edit' );
				$n[1] += (int) ( $product->get_meta( CETECH_BATCH_HELD, true, 'edit' ) && ! $product->get_meta( CETECH_BATCH_OPENED, true, 'edit' ) );
				$n[2] += (int) ( 'publish' === $product->get_status() && $product->is_in_stock() );
			}
		}
		WP_CLI::log( implode( ';', array_merge( array( $batch, count( $ids ) ), $n ) ) );
		wp_cache_flush_runtime();
	}
	$outside = array_filter( cetech_batches_outside( $plan ), fn( $id ) => wc_get_product( $id )->is_in_stock() );
	WP_CLI::log( 'Outside the plan, published and in stock: ' . count( $outside ) );
	array_map( array( 'WP_CLI', 'log' ), $bad );
	WP_CLI::success( 'Nothing was changed.' );
} elseif ( 'open' === $what || 'hold' === $what ) {
	$batch = 'open' === $what ? absint( $words[2] ?? 0 ) : 0;
	$count = 'open' === $what ? absint( $words[3] ?? 0 ) : 0;
	$at    = 'open' === $what ? 4 : 3;
	$pause = absint( $words[ $at + 2 ] ?? 0 );
	$most  = absint( $words[ $at + 1 ] ?? 0 );
	if ( 'open' === $what && ( empty( $plan[ $batch ] ) || $count < 1 ) ) {
		WP_CLI::error( 'Say which batch of the plan, and a count of 1 or more.' );
	}
	if ( 'hold' === $what && ! in_array( $words[2] ?? '', array( 'plan', 'everything' ), true ) ) {
		WP_CLI::error( 'Say "plan" for the later batches, or "everything" for all published products that are not in batch 1.' );
	}
	$ids = 'open' === $what ? $plan[ $batch ] : array_merge( array(), ...array_values( array_diff_key( $plan, array( 1 => true ) ) ) );
	if ( 'everything' === ( $words[2] ?? '' ) ) {
		$ids = array_merge( $ids, cetech_batches_outside( $plan ) );
	}
	if ( 'hold' === $what && getenv( 'LEAVE_OPEN' ) ) {
		$ids = array_values( array_diff( $ids, array_map( 'absint', explode( ',', getenv( 'LEAVE_OPEN' ) ) ) ) );
	}
	$out = cetech_batches_new_file( $words[ $at ] ?? '' );
	$n   = array( 'opened' => 0, 'held' => 0, 'already' => 0, 'failed' => 0 );
	foreach ( $ids as $id ) {
		if ( $most && $n['opened'] + $n['held'] >= $most ) {
			break;
		}
		$began = microtime( true );
		try {
			list( $how, $why ) = 'open' === $what ? cetech_batches_open( $id, $batch, $count, $out ) : cetech_batches_hold( $id, $out );
		} catch ( Exception $e ) {
			list( $how, $why ) = array( 'failed', $e->getMessage() );
		}
		++$n[ $how ];
		if ( $why && 'already' !== $how ) {
			WP_CLI::log( "$id;$how;$why" );
		}
		if ( 0 === array_sum( $n ) % 50 ) {
			WP_CLI::log( array_sum( $n ) . ' of ' . count( $ids ) );
			wp_cache_flush_runtime();
		}
		if ( microtime( true ) - $began > CETECH_BATCH_SLOW ) {
			WP_CLI::warning( "Product $id took longer than " . CETECH_BATCH_SLOW . ' seconds: the shop is slow, so this run stops here. Say the same again with a new file name and it goes on.' );
			break;
		}
		if ( $pause && 'already' !== $how ) {
			usleep( 1000 * $pause );
		}
	}
	fclose( $out );
	WP_CLI::success( sprintf( '%d done, %d needed nothing, %d failed. The way back is in %s. Run "check" now, then empty the page cache.', $n['opened'] + $n['held'], $n['already'], $n['failed'], $words[ $at ] ) );
} else {
	$which = $words[2] ?? '';
	$count = absint( $words[3] ?? 0 );
	$part  = 'waiting' === $which ? array_diff_key( $plan, array( 1 => true ) ) : array_intersect_key( $plan, array( absint( $which ) => true ) );
	if ( ! $part || ! $count ) {
		WP_CLI::error( 'Say which batch of the plan, or "waiting", and the planned count.' );
	}
	$out = cetech_batches_new_file( $words[4] ?? '' );
	fputcsv( $out, array( 'batch', 'product_id', 'sold_as_id', 'sku', 'product', 'size_or_colour', 'price', 'planned_stock', 'actual_stock', 'stock_status', 'opened_at', 'count_before_hold', 'result', 'notes' ), ',', '"', '' );
	$n = array();
	$units = 0;
	foreach ( $part as $batch => $ids ) {
		foreach ( $ids as $id ) {
			foreach ( cetech_batches_lines( $batch, $id, $count ) as $line ) {
				fputcsv( $out, $line, ',', '"', '' );
				$n[ $line[12] ] = ( $n[ $line[12] ] ?? 0 ) + 1;
				$units         += 'Success' === $line[12] ? (float) $line[8] : 0;
			}
			wp_cache_flush_runtime();
		}
	}
	fclose( $out );
	foreach ( $n as $result => $many ) {
		WP_CLI::log( "$result: $many" );
	}
	WP_CLI::success( "$units pieces can be bought. The lines are in {$words[4]}. Nothing was changed at the shop." );
}
