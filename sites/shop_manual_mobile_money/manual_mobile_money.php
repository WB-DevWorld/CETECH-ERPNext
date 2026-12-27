<?php
/**
 * Mobile Money by hand at a WooCommerce shop, with WooCommerce's own manual method (Direct bank transfer)
 * and no other plugin: the customer orders, sends the money, and the order waits "On hold" until a person
 * has seen it. The way out when no other way to pay is on. README.md says when.
 *
 *   wp eval-file manual_mobile_money.php look
 *   wp eval-file manual_mobile_money.php on   <file for the way back> <number> <name customers see when they send>
 *   wp eval-file manual_mobile_money.php undo <the same file>
 *
 * "look" changes nothing. "on" writes the old settings into the file before it changes them.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_manual_momo' ) ) {

	/** The way of paying this uses: WooCommerce's own, for money that a person sees arrive. */
	function cetech_manual_method() {
		$methods = WC()->payment_gateways()->payment_gateways();
		if ( empty( $methods['bacs'] ) ) {
			throw new RuntimeException( "This shop has no manual method of WooCommerce's (bacs). Nothing was changed." );
		}
		return $methods['bacs'];
	}

	/** The options that make up the method, as they stand. An option that is not there is null. */
	function cetech_manual_options() {
		$kept = array();
		foreach ( array( 'woocommerce_bacs_settings', 'woocommerce_bacs_accounts' ) as $name ) {
			$kept[ $name ] = get_option( $name, null );
		}
		return $kept;
	}

	/** Each way of paying that is switched on: what it is called in code, and what the customer reads. */
	function cetech_ways_to_pay() {
		$on = array();
		foreach ( WC()->payment_gateways()->payment_gateways() as $method ) {
			if ( 'yes' === $method->enabled ) {
				$on[ $method->id ] = wp_strip_all_tags( $method->get_title() );
			}
		}
		return $on;
	}

	function cetech_say_ways_to_pay() {
		$on = cetech_ways_to_pay();
		WP_CLI::log( $on ? 'Switched on now:' : 'No way to pay is switched on.' );
		foreach ( $on as $id => $title ) {
			WP_CLI::log( "  $title ($id)" );
		}
	}

	/** The settings with the words a customer reads: at the checkout, and after the order and in the e-mail. */
	function cetech_words_for_the_customer( $settings, $number, $name ) {
		return array_merge(
			is_array( $settings ) ? $settings : array(),
			array(
				'enabled'      => 'yes',
				'title'        => 'Mobile Money',
				'description'  => 'Place the order, then send the money with Mobile Money. Our number is on the next page and in your e-mail. We send your goods once we have seen the money.',
				'instructions' => "Please send the total of this order with Mobile Money now.\n\nNumber: $number\nName: $name\nReference: your order number\n\nWe look for your payment, then we prepare your order.",
			)
		);
	}

	function cetech_manual_momo( $args ) {
		$word = $args[0] ?? 'look';
		$file = $args[1] ?? '';
		if ( 'look' === $word ) {
			cetech_say_ways_to_pay();
			$held = cetech_manual_method();
			WP_CLI::log( "WooCommerce's manual method: " . ( 'yes' === $held->enabled ? 'on' : 'off' ) . ', called "' . wp_strip_all_tags( $held->get_title() ) . '", bank accounts written down: ' . count( (array) get_option( 'woocommerce_bacs_accounts', array() ) ) . '.' );
			return;
		}
		if ( 'on' === $word ) {
			$number = preg_replace( '/[\s-]+/', '', $args[2] ?? '' );
			$name   = trim( $args[3] ?? '' );
			if ( ! $file || ! preg_match( '/^(0\d{9}|\+233\d{9})$/', $number ) || '' === $name ) {
				WP_CLI::error( 'Say a file for the way back, the number (0 and nine digits, or +233 and nine digits) and the name customers see when they send. Nothing was changed.' );
			}
			if ( file_exists( $file ) ) {
				WP_CLI::error( "$file is there already: it may hold the way back of an earlier run. Nothing was changed." );
			}
			$method = cetech_manual_method();
			if ( 'yes' === $method->enabled ) {
				WP_CLI::error( "WooCommerce's manual method is on already, called \"" . wp_strip_all_tags( $method->get_title() ) . '": somebody uses it. Nothing was changed.' );
			}
			foreach ( cetech_ways_to_pay() as $id => $title ) {
				if ( false !== stripos( $title, 'mobile money' ) || false !== stripos( $title, 'momo' ) ) {
					WP_CLI::error( "$title ($id) is on already. Two ways with one name would confuse customers and staff. Nothing was changed." );
				}
			}
			$before = cetech_manual_options();
			$after  = $before;
			$after['woocommerce_bacs_settings'] = cetech_words_for_the_customer( $before['woocommerce_bacs_settings'], $number, $name );
			// Bank accounts somebody wrote down once would stand below the number, and nobody has checked them.
			$after['woocommerce_bacs_accounts'] = array();
			$kept = wp_json_encode( array( 'shop' => home_url(), 'before' => $before, 'after' => $after ), JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE );
			if ( false === file_put_contents( $file, $kept ) || file_get_contents( $file ) !== $kept ) {
				WP_CLI::error( "The way back could not be written to $file. Nothing was changed." );
			}
			foreach ( $after as $option => $value ) {
				update_option( $option, $value );
			}
			WC()->payment_gateways()->init();
			cetech_say_ways_to_pay();
			WP_CLI::success( "Mobile Money by hand is on, with $number, $name. Look at the checkout as a guest now. Way back: undo $file" );
			return;
		}
		if ( 'undo' === $word ) {
			$kept = $file && is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null;
			if ( ! is_array( $kept ) || ! isset( $kept['before'], $kept['after'] ) ) {
				WP_CLI::error( 'Say the file that "on" wrote. Nothing was changed.' );
			}
			if ( home_url() !== $kept['shop'] ) {
				WP_CLI::error( "$file belongs to {$kept['shop']}. Nothing was changed." );
			}
			// phpcs:ignore Universal.Operators.StrictComparisons.LooseNotEqual -- the order of the keys says nothing.
			if ( cetech_manual_options() != $kept['after'] ) {
				WP_CLI::error( 'Somebody changed the method since. Nothing was changed: switch it off in WooCommerce, Settings, Payments.' );
			}
			foreach ( $kept['before'] as $option => $value ) {
				null === $value ? delete_option( $option ) : update_option( $option, $value );
			}
			WC()->payment_gateways()->init();
			cetech_say_ways_to_pay();
			WP_CLI::success( 'Back to what it was. Orders that wait for their money stay as they are.' );
			return;
		}
		WP_CLI::error( 'Say look, on or undo.' );
	}
}

try {
	cetech_manual_momo( $args ?? array() );
} catch ( RuntimeException $e ) {
	WP_CLI::error( $e->getMessage() );
}
