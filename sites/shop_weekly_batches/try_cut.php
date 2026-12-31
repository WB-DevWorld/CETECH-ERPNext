<?php
/**
 * Cuts the steps on a product off at every single write to the database, on a PRACTICE shop, says them again and
 * compares with a run that was left alone. As a server does it that is switched off half way.
 */
defined( 'ABSPATH' ) || exit;
if ( 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only on a practice shop.' );
}
require_once __DIR__ . '/batches.php';

class Cetech_Cut extends Error {}
$cut = 0;
$n   = 0;
add_filter(
	'query',
	function ( $query ) use ( &$cut, &$n ) {
		// Notes to itself (transients, the queue) are not what is tried here.
		if ( $cut && preg_match( '/^\s*(INSERT|UPDATE|DELETE|REPLACE)\b/i', $query ) && ! preg_match( '/_options|actionscheduler/', $query ) && ++$n >= $cut ) {
			$cut = 0;
			if ( getenv( 'WRITTEN' ) ) {
				// The database has it, and nobody told the memory that the shop keeps between requests.
				mysqli_query( $GLOBALS['wpdb']->dbh, $query );
			}
			throw new Cetech_Cut( 'cut' );
		}
		return $query;
	}
);
// $counts: a number is a count of its own; "in" and "out" are without one.
$make = function ( $own, $counts ) {
	$p = $counts ? new WC_Product_Variable() : new WC_Product_Simple();
	if ( $counts ) {
		$a = new WC_Product_Attribute();
		$a->set_name( 'Size' );
		$a->set_options( array_map( 'strval', array_keys( $counts ) ) );
		$a->set_variation( true );
		$p->set_attributes( array( $a ) );
	} else {
		$p->set_regular_price( '5' );
	}
	$p->set_name( 'Try cut' );
	$p->set_manage_stock( null !== $own );
	$p->set_stock_quantity( 'out' === $own ? 30 : $own );
	$p->set_backorders( null === $own ? 'no' : 'notify' );
	$id  = $p->save();
	$ids = array();
	foreach ( $counts as $size => $stock ) {
		$v = new WC_Product_Variation();
		$v->set_parent_id( $id );
		$v->set_attributes( array( 'size' => (string) $size ) );
		$v->set_regular_price( 'Z' === $size ? '0' : '5' );
		$v->set_manage_stock( is_int( $stock ) );
		$v->set_stock_quantity( is_int( $stock ) ? $stock : null );
		$v->set_stock_status( 0 === $stock || 'out' === $stock ? 'outofstock' : 'instock' );
		$ids[ $v->save() ] = $stock;
	}
	WC_Product_Variable::sync( $id );
	// A size beside the product's own count that is sold out all the same: only the database can say so.
	foreach ( $ids as $one => $stock ) {
		if ( 'out' === $stock ) {
			update_post_meta( $one, '_stock_status', 'outofstock' );
		}
		cetech_batches_lists( $one );
	}
	if ( 'out' === $own ) {
		update_post_meta( $id, '_stock_status', 'outofstock' );
		cetech_batches_lists( $id );
	}
	wp_cache_flush_runtime();
	return $id;
};
// Everything the steps may touch, without numbers and hours that differ from product to product.
$read = function ( $id ) {
	global $wpdb;
	wp_cache_flush_runtime();
	$s = array();
	foreach ( array_merge( array( $id ), wc_get_product( $id )->get_children() ) as $i => $one ) {
		foreach ( array( '_manage_stock', '_stock', '_stock_status', '_backorders', '_low_stock_amount' ) as $key ) {
			$s[ "$i$key" ] = get_post_meta( $one, $key, true );
			$there         = (string) $wpdb->get_var( $wpdb->prepare( "SELECT meta_value FROM {$wpdb->postmeta} WHERE post_id = %d AND meta_key = %s", $one, $key ) );
			if ( $there !== (string) $s[ "$i$key" ] ) {
				$s[ "$i$key" ] .= " in the memory, $there in the database";
			}
		}
		$s[ "$i lookup" ] = $wpdb->get_row( $wpdb->prepare( "SELECT stock_quantity, stock_status FROM {$wpdb->prefix}wc_product_meta_lookup WHERE product_id = %d", $one ), ARRAY_A );
		$s[ "$i listed as sold out" ] = has_term( 'outofstock', 'product_visibility', $one );
		if ( 'yes' !== $s[ "{$i}_manage_stock" ] && '0' === $s[ "{$i}_stock" ] ) {
			$s[ "{$i}_stock" ] = ''; // Without counting, WooCommerce writes one or the other.
		}
		$s[ "$i open" ]   = array_diff_key( cetech_batches_note( $one, CETECH_BATCH_OPENED ), array( 'at' => 1 ) );
		$s[ "$i held" ]   = cetech_batches_note( $one, CETECH_BATCH_HELD );
	}
	return $s;
};
$file = fn() => tempnam( sys_get_temp_dir(), 'way' );
$step = function ( $word, $id, $way ) {
	if ( 'undo' === $word ) {
		return cetech_batches_undo( $way );
	}
	$out  = fopen( $way, 'a' );
	$said = 'hold' === $word ? cetech_batches_hold( $id, $out ) : cetech_batches_open( $id, 1, 20, $out );
	fclose( $out );
	return $said;
};
$kinds = array(
	'one with a count'                         => array( 7, array() ),
	'called sold out beside a count'           => array( 'out', array() ),
	'one without a count'                      => array( null, array() ),
	'sizes by the count of the product'        => array( 9, array( 'S' => 'in', 'M' => 'out' ) ),
	'sizes by both'                            => array( 9, array( 'S' => 12, 'M' => 'in', 'L' => 0 ) ),
	'sizes by their own counts'                => array( null, array( 'S' => 12, 'M' => 0, 'L' => 'in', 'X' => 'out' ) ),
	'one of the sizes at a price of 0'         => array( 9, array( 'S' => 'in', 'Z' => 'in', 'M' => 3 ) ),
	'the product at 0, a size with a count'    => array( 0, array( 'S' => 12, 'M' => 'out' ) ),
);
$bad   = 0;
// With a number behind the file's name only that kind, so that several can run side by side.
$kinds = isset( $args[0] ) ? array_slice( $kinds, (int) $args[0], 1 ) : $kinds;
foreach ( $kinds as $name => list( $own, $counts ) ) {
	foreach ( array( 'hold', 'open', 'undo hold', 'undo open' ) as $what ) {
		$first = str_replace( 'undo ', '', $what );
		$goal  = null;
		$wrong = array();
		for ( $at = 0; $at < 400; $at++ ) {
			$id    = $make( $own, $counts );
			$start = $read( $id );
			$way   = array( $file(), $file() );
			if ( $first !== $what ) {
				$step( $first, $id, $way[0] );
				wp_cache_flush_runtime();
			}
			$n   = 0;
			$cut = $at;
			$off = false;
			try {
				$step( $first !== $what ? 'undo' : $what, $id, $way[0] );
			} catch ( Cetech_Cut $e ) {
				$off = true;
			}
			$cut                             = 0;
			$GLOBALS['wc_deferred_product_sync'] = array();
			wp_cache_flush_runtime();
			if ( $off ) {
				$first !== $what ? $step( 'undo', $id, $way[0] ) : $step( $what, $id, $way[1] );
			}
			$end = $read( $id );
			$goal ??= $first !== $what ? $start : $end;
			if ( $end != $goal ) {
				$wrong[ $at ] = $end;
			}
			if ( $off && $first === $what ) {
				// Both files at once give everything back, whichever is named first.
				$step( 'undo', $id, $at % 2 ? $way : array_reverse( $way ) );
				if ( $read( $id ) != $start ) {
					$wrong[ "$at, taken back" ] = $read( $id );
				}
			}
			array_map( 'unlink', $way );
			foreach ( wc_get_product( $id )->get_children() as $one ) {
				wp_delete_post( $one, true );
			}
			wp_delete_post( $id, true );
			if ( $at && ! $off ) {
				break;
			}
		}
		$bad += count( $wrong );
		WP_CLI::log( ( $wrong ? 'BAD  ' : 'ok   ' ) . "$name, $what: cut off at each of " . ( $at - 1 ) . ' writes' );
		foreach ( array_slice( $wrong, 0, 2, true ) as $where => $end ) {
			$aim = str_contains( (string) $where, 'back' ) ? $start : $goal;
			foreach ( $end as $key => $value ) {
				if ( $value != $aim[ $key ] ) {
					WP_CLI::log( "     at $where: $key is " . wp_json_encode( $value ) . ' and not ' . wp_json_encode( $aim[ $key ] ) );
				}
			}
		}
	}
}
$bad ? WP_CLI::error( "$bad times it was not as it should be." ) : WP_CLI::success( 'All as it should be.' );
