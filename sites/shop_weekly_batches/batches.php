<?php
/**
 * Opening a shop's products batch by batch: the steps on one product, used by weekly_batches.php.
 * README.md says what they take care of.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_batches_plan' ) ) {

	/** Ends a whole run, where any other fault only fails one product. */
	class Cetech_Batches_Stop extends RuntimeException {}

	/** Says when a product, size or colour was opened, by which batch and with which count. Never opened twice. */
	define( 'CETECH_BATCH_OPENED', '_cetech_batch_opened' );
	/** What it was before its product was put out of stock until its batch comes. */
	define( 'CETECH_BATCH_HELD', '_cetech_batch_held' );

	/** Seconds one product may take before a run stops by itself. */
	define( 'CETECH_BATCH_SLOW', 20 );

	/** Sizes, colours or products whose price is not right yet: the plan names them in batch 0. They stay closed. */
	function cetech_batches_not_yet( $ids = null ) {
		static $not_yet = array();
		if ( null !== $ids ) {
			$not_yet = array_fill_keys( $ids, true );
		}
		return $not_yet;
	}

	/** The plan as batch => product numbers, or a sentence that says what is wrong with it. */
	function cetech_batches_plan( $file ) {
		$lines   = is_readable( $file ) ? file( $file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) : array();
		$plan    = array();
		$seen    = array();
		$not_yet = array();
		foreach ( $lines as $n => $line ) {
			if ( 0 === $n && ! ctype_digit( $line[0] ) ) {
				continue;
			}
			$cells = array_map( 'trim', str_getcsv( $line, ',', '"', '' ) );
			if ( count( $cells ) < 2 || ! ctype_digit( $cells[0] ) || ! ctype_digit( $cells[1] ) || ! (int) $cells[1] ) {
				return 'Line ' . ( $n + 1 ) . ' is not "batch,product number".';
			}
			if ( ! (int) $cells[0] ) {
				$not_yet[] = (int) $cells[1];
				continue;
			}
			if ( isset( $seen[ $cells[1] ] ) ) {
				return "Product {$cells[1]} is in the plan twice.";
			}
			$seen[ $cells[1] ]          = true;
			$plan[ (int) $cells[0] ][] = (int) $cells[1];
		}
		foreach ( $not_yet as $id ) {
			// A mistyped number would leave a wrong price open.
			if ( ! wc_get_product( $id ) ) {
				return "Batch 0 names $id, which is not at the shop.";
			}
		}
		cetech_batches_not_yet( $not_yet );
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

	/**
	 * A shop may keep what it read between requests (Redis). A run that was cut off between a write and the word to
	 * that memory leaves an old copy there, so every step on a product starts from the database.
	 */
	function cetech_batches_fresh( $id ) {
		$ids = array_merge( array( $id ), array_map( 'intval', get_children( array( 'post_parent' => $id, 'post_type' => 'product_variation', 'post_status' => 'any', 'fields' => 'ids' ) ) ) );
		wp_cache_flush_runtime();
		foreach ( array( 'posts', 'post_meta', 'product_visibility_relationships' ) as $group ) {
			wp_cache_delete_multiple( $ids, $group );
		}
	}

	/** A hidden note of ours, read past the product object, which may be an older copy. */
	function cetech_batches_note( $id, $key ) {
		return (array) ( get_post_meta( $id, $key, true ) ?: array() );
	}

	/**
	 * Changes one product, size or colour, so that a run may be cut off at any moment. The old values go into the
	 * file first, then into the note, which says "unfinished" until the stock is saved. The next run finds that
	 * word and does this one again, with the old values of the first time.
	 */
	function cetech_batches_write( $out, $product, $did, $note, $change ) {
		$id     = $product->get_id();
		$key    = 'open' === $did ? CETECH_BATCH_OPENED : CETECH_BATCH_HELD;
		$there  = cetech_batches_note( $id, $key );
		$before = empty( $there['unfinished'] ) ? cetech_batches_state( $product ) : $there['before'];
		// The note of an earlier run comes back with "undo", as the values do.
		$noted = empty( $there['unfinished'] ) ? $there : $there['noted'];
		$line  = array( 'id' => $id, 'did' => $did, 'at' => microtime( true ), 'before' => $before, 'noted' => $noted );
		if ( $before['counted'] && $product->is_type( 'variable' ) ) {
			// Giving the product its count back gives these its stock status, so each one's own is kept too.
			$line['choices'] = $there['choices'] ?? array();
			foreach ( empty( $there['unfinished'] ) ? array_filter( array_map( 'wc_get_product', $product->get_children() ) ) : array() as $choice ) {
				if ( ! $choice->get_manage_stock( 'edit' ) ) {
					$line['choices'][ $choice->get_id() ] = $choice->get_stock_status( 'edit' );
				}
			}
		}
		$text = wp_json_encode( $line ) . "\n";
		if ( strlen( $text ) !== fwrite( $out, $text ) || ! fflush( $out ) ) {
			throw new Cetech_Batches_Stop( 'The file for the way back cannot be written any more. Stopped before the next change.' );
		}
		$note += 'hold' === $did ? ( $noted ?: $before ) : array();
		update_post_meta( $id, $key, $note + array( 'unfinished' => true, 'before' => $before, 'noted' => $noted, 'choices' => $line['choices'] ?? array() ) );
		$change( $product );
		$product->save();
		return $note;
	}

	/**
	 * WooCommerce keeps the stock a second time for its lists, and writes that only after the stock itself. Cut off
	 * between the two, saving again finds nothing changed and leaves it wrong, so it is always written here too.
	 */
	function cetech_batches_lists( $id ) {
		global $wpdb;
		$counted = 'yes' === get_post_meta( $id, '_manage_stock', true );
		$status  = get_post_meta( $id, '_stock_status', true );
		$wpdb->update( $wpdb->prefix . 'wc_product_meta_lookup', array( 'stock_quantity' => $counted ? (float) get_post_meta( $id, '_stock', true ) : null, 'stock_status' => $status ), array( 'product_id' => $id ) );
		// WooCommerce remembers what it last wrote there, and would pass over a change back to that.
		wp_cache_delete( 'lookup_table', 'object_' . $id );
		if ( ( 'outofstock' === $status ) !== has_term( 'outofstock', 'product_visibility', $id ) ) {
			'outofstock' === $status ? wp_set_post_terms( $id, 'outofstock', 'product_visibility', true ) : wp_remove_object_terms( $id, 'outofstock', 'product_visibility' );
		}
	}

	/** The last word on a note: the stock is saved, and with a product also all of its sizes and colours. */
	function cetech_batches_done( $id, $did, $note ) {
		cetech_batches_lists( $id );
		update_post_meta( $id, 'open' === $did ? CETECH_BATCH_OPENED : CETECH_BATCH_HELD, $note );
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
	 * WooCommerce sells at 0.00 when a price of 0 is typed, so nothing is ever opened without a price above 0,
	 * nor what the plan names in batch 0.
	 */
	function cetech_batches_has_price( $sold ) {
		return (float) $sold->get_price( 'edit' ) > 0 && ! isset( cetech_batches_not_yet()[ $sold->get_id() ] );
	}

	function cetech_batches_close( $sold ) {
		$sold->set_manage_stock( false );
		$sold->set_stock_status( 'outofstock' );
	}

	/**
	 * Opens one product. Sizes and colours without a price are closed, and opened by a later run once they have one.
	 * Batch 1 sets every count, as its owner decided; a later batch leaves a count above 0,
	 * because somebody typed it after the product was put on hold. Gives back a sentence for the log.
	 */
	function cetech_batches_open( $id, $batch, $count, $out ) {
		cetech_batches_fresh( $id );
		$product = wc_get_product( $id );
		$problem = cetech_batches_problem( $id, $product );
		if ( $problem ) {
			return array( 'failed', $problem );
		}
		$there = cetech_batches_note( $id, CETECH_BATCH_OPENED );
		$parts = cetech_batches_sold_as( $product );
		$ready = array_filter( $parts, 'cetech_batches_has_price' );
		$later = count( $parts ) - count( $ready );
		$tell  = $later ? "$later without a right price: kept closed" : '';
		if ( $there && empty( $there['unfinished'] ) ) {
			$priced = array_filter( $ready, fn( $sold ) => ! empty( cetech_batches_note( $sold->get_id(), CETECH_BATCH_OPENED )['waits'] ) );
			if ( ! $priced ) {
				return array( 'already', $tell ?: 'opened before', $later );
			}
		} elseif ( ! $ready ) {
			// Nor may it be sold for nothing meanwhile.
			cetech_batches_hold( $id, $out );
			return array( 'failed', 'no right price: kept closed' );
		}
		$note = array( 'batch' => $batch, 'count' => $count, 'at' => gmdate( 'c' ) );
		$kept = 0;
		foreach ( $ready as $sold ) {
			// A run that was cut off goes on where it stopped: what was opened may have been sold since.
			$there = cetech_batches_note( $sold->get_id(), CETECH_BATCH_OPENED );
			if ( $there && empty( $there['unfinished'] ) && empty( $there['waits'] ) ) {
				continue;
			}
			$stays = $there && empty( $there['waits'] ) ? $there['kept'] : $batch > 1 && cetech_batches_counted_by_staff( $sold );
			$kept += (int) $stays;
			$mine  = cetech_batches_write(
				$out,
				$sold,
				'open',
				$note + array( 'kept' => $stays ),
				function ( $sold ) use ( $stays, $count ) {
					if ( ! $stays ) {
						$sold->set_manage_stock( true );
						$sold->set_stock_quantity( $count );
						$sold->set_stock_status( 'instock' );
					}
				}
			);
			cetech_batches_done( $sold->get_id(), 'open', $mine );
		}
		if ( $product->is_type( 'variable' ) ) {
			// It goes by its choices alone: a count of its own would close all of them at the next sale.
			wp_cache_flush_runtime();
			$mine = cetech_batches_write( $out, wc_get_product( $id ), 'open', $note + array( 'kept' => (bool) $kept ), fn( $product ) => $product->set_manage_stock( false ) );
			// After the product, which may just have given its own stock status to these.
			wp_cache_flush_runtime();
			foreach ( cetech_batches_sold_as( wc_get_product( $id ) ) as $sold ) {
				$there = cetech_batches_note( $sold->get_id(), CETECH_BATCH_OPENED );
				if ( ! cetech_batches_has_price( $sold ) && ( ! $there || ! empty( $there['unfinished'] ) || cetech_batches_to_close( $sold ) ) ) {
					cetech_batches_done( $sold->get_id(), 'open', cetech_batches_write( $out, $sold, 'open', $note + array( 'kept' => false, 'waits' => true ), 'cetech_batches_close' ) );
				}
			}
			cetech_batches_sync( $id );
			cetech_batches_done( $id, 'open', $mine );
		}
		// The stored page of an opened product shows its goods at once. After "hold" the whole page cache is emptied once.
		if ( function_exists( 'rocket_clean_post' ) ) {
			rocket_clean_post( $id );
		}
		return array( 'opened', implode( '; ', array_filter( array( $tell, $kept ? "$kept kept the count somebody had typed" : '' ) ) ), $later );
	}

	/** It can be bought, or a count above 0 would open it at its next save. */
	function cetech_batches_to_close( $sold ) {
		return $sold->is_in_stock() || cetech_batches_counted_by_staff( $sold );
	}

	/** Out of stock until its batch comes. Counting is switched off, or the count would open it at the next save. */
	function cetech_batches_hold( $id, $out ) {
		cetech_batches_fresh( $id );
		$product = wc_get_product( $id );
		if ( ! $product || $product->is_type( 'variation' ) ) {
			return array( 'failed', 'no such product at the shop' );
		}
		if ( cetech_batches_note( $id, CETECH_BATCH_OPENED ) ) {
			return array( 'already', 'opened before' );
		}
		if ( ! $product->is_type( array( 'simple', 'variable' ) ) ) {
			return array( 'failed', 'a kind of product without stock of its own (' . $product->get_type() . ')' );
		}
		$held = cetech_batches_note( $id, CETECH_BATCH_HELD );
		$main = $product->is_type( 'variable' );
		$all  = $main ? array_filter( array_map( 'wc_get_product', $product->get_children() ) ) : array();
		if ( array_filter( $all, fn( $sold ) => cetech_batches_note( $sold->get_id(), CETECH_BATCH_OPENED ) ) ) {
			return array( 'failed', 'its opening was cut off half way: say "open" for its batch again' );
		}
		$open = array_filter( array_merge( array( $product ), $all ), 'cetech_batches_to_close' );
		if ( ! $open && empty( $held['unfinished'] ) ) {
			return array( 'already', 'out of stock' );
		}
		// A count that staff typed after the product was closed is theirs. It is named, not taken away.
		foreach ( $held && empty( $held['unfinished'] ) ? $open : array() as $sold ) {
			if ( cetech_batches_counted_by_staff( $sold ) ) {
				return array( 'failed', 'somebody typed a count since it was closed, so it can be bought before its week' );
			}
		}
		// With choices the product goes first: when its own count goes, WooCommerce gives them all its stock status.
		$mine = cetech_batches_write( $out, $product, 'hold', array(), 'cetech_batches_close' );
		if ( $main ) {
			// The choices are read again: they still carry the count their product had.
			wp_cache_flush_runtime();
			foreach ( array_filter( array_map( 'wc_get_product', $product->get_children() ) ) as $sold ) {
				$there = cetech_batches_note( $sold->get_id(), CETECH_BATCH_HELD );
				// Out of stock by its own word already: left as it is.
				if ( ! empty( $there['unfinished'] ) || cetech_batches_to_close( $sold ) ) {
					cetech_batches_done( $sold->get_id(), 'hold', cetech_batches_write( $out, $sold, 'hold', array(), 'cetech_batches_close' ) );
				}
			}
			cetech_batches_sync( $id );
		}
		cetech_batches_done( $id, 'hold', $mine );
		return array( 'held', '' );
	}

	/**
	 * Whether a product is still as the program left it: nobody sold one, typed a count or opened it since.
	 * Without our note nothing is ours, whatever it looks like: somebody may have closed it by hand.
	 */
	function cetech_batches_as_left( $product, $was ) {
		$opened = cetech_batches_note( $product->get_id(), CETECH_BATCH_OPENED );
		$note   = 'hold' === $was['did'] ? cetech_batches_note( $product->get_id(), CETECH_BATCH_HELD ) : $opened;
		if ( ! $note || ( 'hold' === $was['did'] && $opened ) ) {
			return false;
		}
		if ( ! empty( $note['unfinished'] ) || ! empty( $note['undoing'] ) ) {
			return true;
		}
		$now = cetech_batches_state( $product );
		if ( $product->is_type( 'variable' ) ) {
			return ! $now['counted'];
		}
		if ( 'hold' === $was['did'] || ! empty( $note['waits'] ) ) {
			return ! $now['counted'] && 'outofstock' === $now['status'];
		}
		return $now['counted'] && (float) $now['stock'] === (float) ( empty( $note['kept'] ) ? $note['count'] : $was['stock'] );
	}

	/**
	 * What one or several files for the way back say, product by product with its sizes and colours. Where two files
	 * name the same one, the oldest values count: they are from before the first change.
	 */
	function cetech_batches_way_back( $files ) {
		$lines = array();
		foreach ( (array) $files as $file ) {
			foreach ( is_readable( $file ) ? file( $file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES ) : array() as $line ) {
				$line = json_decode( $line, true );
				if ( isset( $line['id'], $line['did'], $line['at'], $line['before'] ) ) {
					$lines[] = $line;
				}
			}
		}
		usort( $lines, fn( $a, $b ) => $a['at'] <=> $b['at'] );
		$ways = array();
		foreach ( $lines as $line ) {
			$id     = (int) $line['id'];
			$family = wp_get_post_parent_id( $id ) ?: $id;
			$ways  += array( $family => array( 'lines' => array(), 'own' => array() ) );
			$first  = $ways[ $family ]['lines'][ $id ] ?? $line;
			// Without a count of its own, a choice had a stock status of its own.
			$ways[ $family ]['own'] += ( $line['choices'] ?? array() ) + ( $id !== $family && ! $line['before']['counted'] ? array( $id => $line['before']['status'] ) : array() );
			// Of each kind of note, the first line says what stood there before.
			$noted = ( $first['notes'] ?? array() ) + array( $line['did'] => $line['noted'] ?? array() );
			$ways[ $family ]['lines'][ $id ] = array( 'did' => $line['did'], 'stock' => $line['before']['stock'], 'before' => $first['before'], 'notes' => $noted );
		}
		return $ways;
	}

	/**
	 * Back to the old values, but only what is still as the program left it: a sale or a typed count since stands.
	 * One product with all its sizes and colours at a time; cut off half way, the same words finish it.
	 */
	function cetech_batches_undo( $files ) {
		$back = 0;
		$left = array();
		foreach ( cetech_batches_way_back( $files ) as $id => $way ) {
			list( $done, $not ) = cetech_batches_undo_one( $id, $way );
			$back += $done;
			$left  = array_merge( $left, $not );
			wp_cache_flush_runtime();
		}
		return array( $back, $left );
	}

	function cetech_batches_undo_one( $id, $way ) {
		cetech_batches_fresh( $id );
		$lines   = $way['lines'];
		$product = wc_get_product( $id );
		if ( ! $product ) {
			return array( 0, array_keys( $lines ) );
		}
		$family = array( $id => $product );
		foreach ( $product->is_type( 'variable' ) ? $product->get_children() : array() as $choice ) {
			$family[ $choice ] = wc_get_product( $choice );
		}
		$family = array_filter( $family );
		$keys   = array( 'open' => CETECH_BATCH_OPENED, 'hold' => CETECH_BATCH_HELD );
		foreach ( array_unique( array_column( $lines, 'did' ) ) as $did ) {
			foreach ( array_diff_key( $family, $lines ) as $other => $sold ) {
				if ( cetech_batches_note( $other, $keys[ $did ] ) ) {
					// A later run finished this product. One file alone would give its sizes the wrong stock.
					return array( 0, array( "$id (part of it is in another file: name all the files at once)" ) );
				}
			}
		}
		$again = ! empty( cetech_batches_note( $id, CETECH_BATCH_HELD )['undoing'] ) || ! empty( cetech_batches_note( $id, CETECH_BATCH_OPENED )['undoing'] );
		$ours  = array();
		$left  = array();
		$same  = 0;
		foreach ( $lines as $one => $was ) {
			$sold = $family[ $one ] ?? null;
			$note = cetech_batches_note( $one, $keys[ $was['did'] ] );
			if ( $sold && cetech_batches_as_left( $sold, $was ) && ( ! $again || ! empty( $note['undoing'] ) ) ) {
				$ours[ $one ] = $was;
			} elseif ( $sold && ! $note && $was['before'] == cetech_batches_state( $sold ) ) {
				++$same;
			} else {
				$left[] = $one;
			}
		}
		if ( ! $ours ) {
			return array( $same, $left );
		}
		$own = $way['own'];
		// What somebody changed since keeps its stock status, also when the product gets its own count back.
		foreach ( $left as $one ) {
			if ( ! $again && isset( $own[ $one ], $family[ $one ] ) ) {
				$own[ $one ] = $family[ $one ]->get_stock_status( 'edit' );
			}
		}
		// The product first: with its own count it gives its choices a stock status, and they are read after that.
		uksort( $ours, fn( $a, $b ) => ( $b === $id ) <=> ( $a === $id ) );
		// It gets its mark last: where it has one, all the others of this product that are ours have theirs.
		foreach ( array_reverse( $ours, true ) as $one => $was ) {
			$key = $keys[ $was['did'] ];
			update_post_meta( $one, $key, array( 'undoing' => true ) + cetech_batches_note( $one, $key ) );
		}
		foreach ( $ours as $one => $was ) {
			$sold   = wc_get_product( $one );
			$before = $was['before'];
			$sold->set_manage_stock( $before['counted'] );
			$sold->set_stock_quantity( $before['counted'] ? $before['stock'] : null );
			$sold->set_low_stock_amount( $before['low'] );
			$sold->set_backorders( $before['backorders'] );
			$sold->set_stock_status( $before['status'] );
			$sold->save();
			if ( $one === $id ) {
				wp_cache_flush_runtime();
			}
		}
		// "Out of stock" beside a count above 0 was so before, and WooCommerce's saving has just called it in stock.
		$counted = array_map( fn( $was ) => $was['before']['status'], array_filter( $ours, fn( $was ) => $was['before']['counted'] ) );
		foreach ( $counted + $own as $one => $status ) {
			$sold = wc_get_product( $one );
			if ( $sold && ( isset( $counted[ $one ] ) || true !== $sold->get_manage_stock( 'edit' ) ) && $status !== $sold->get_stock_status( 'edit' ) ) {
				// Past WooCommerce's saving, which would give a choice the product's stock status again.
				update_post_meta( $one, '_stock_status', $status );
				cetech_batches_lists( $one );
				clean_post_cache( $one );
			}
		}
		if ( $product->is_type( 'variable' ) ) {
			wp_cache_flush_runtime();
			wc_get_product( $id )->get_manage_stock( 'edit' ) ? cetech_batches_no_later_sync( $id ) : cetech_batches_sync( $id );
		}
		array_map( 'cetech_batches_lists', array_keys( $family ) );
		// Only now is it done: until here the same words would do all of it again.
		foreach ( $ours as $one => $was ) {
			// The kind that says "undoing" goes last.
			foreach ( array_diff_key( $was['notes'], array( $was['did'] => 1 ) ) + array( $was['did'] => $was['notes'][ $was['did'] ] ) as $did => $noted ) {
				$noted ? update_post_meta( $one, $keys[ $did ], $noted ) : delete_post_meta( $one, $keys[ $did ] );
			}
		}
		return array( count( $ours ) + $same, $left );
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
			if ( ! cetech_batches_has_price( $sold ) ) {
				$notes[] = ( isset( cetech_batches_not_yet()[ $sold->get_id() ] ) ? 'price not right yet (batch 0)' : 'no price' ) . ( $can ? ': CAN BE BOUGHT' : '' );
				$can     = $can && ! $opened;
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
			} elseif ( $opened && empty( $opened['waits'] ) && (float) $sold->get_stock_quantity() !== (float) $count ) {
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
}
