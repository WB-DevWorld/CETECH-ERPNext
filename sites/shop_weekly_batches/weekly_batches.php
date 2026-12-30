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
 *   wp eval-file weekly_batches.php undo  <all files for the way back that are to be undone>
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

require_once __DIR__ . '/batches.php';

if ( ! function_exists( 'cetech_batches_new_file' ) ) {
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
	$files = array_slice( $words, 1 );
	foreach ( $files as $file ) {
		if ( ! is_readable( $file ) ) {
			WP_CLI::error( "$file cannot be read. Nothing was changed." );
		}
	}
	list( $back, $left ) = cetech_batches_undo( $files );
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
		} catch ( Cetech_Batches_Stop $e ) {
			WP_CLI::error( $e->getMessage() );
		} catch ( Throwable $e ) {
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
