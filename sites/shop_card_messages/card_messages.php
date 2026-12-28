<?php
/**
 * Do Paystack's own messages reach this WooCommerce shop, and does the shop believe them? Answered without an
 * order, a card or a test key: Paystack sends its signed "ping" to the shop's address, and Paystack's own plugin
 * for WooCommerce (5.9.0 or later) checks the signature. Works while the card choice is still hidden from
 * customers. README.md says when.
 *
 *   wp eval-file card_messages.php look
 *   wp eval-file card_messages.php ping
 *
 * Neither changes a setting, and no key is ever shown.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_card_messages' ) ) {

	/** What the plugin's settings say, without a single key: only which kind of key is there. */
	function cetech_card_settings() {
		$set  = (array) get_option( 'woocommerce_paystack_settings', array() );
		$mode = 'yes' === ( $set['testmode'] ?? 'yes' ) ? 'test' : 'live';
		$key  = (string) ( $set[ $mode . '_secret_key' ] ?? '' );
		return (object) array(
			'version' => defined( 'WC_PAYSTACK_VERSION' ) ? WC_PAYSTACK_VERSION : '',
			'shown'   => 'yes' === ( $set['enabled'] ?? 'no' ),
			'mode'    => $mode,
			'key'     => $key,
			'kind'    => '' === $key ? 'none' : ( str_starts_with( $key, 'rk_' ) ? 'a restricted key' : 'a secret key' ),
			'signing' => '' !== (string) ( $set[ $mode . '_webhook_signing_secret' ] ?? '' ),
			'address' => WC()->api_request_url( 'Tbz_WC_Paystack_Webhook' ),
		);
	}

	/** When the plugin last believed a signed message of this mode. Read past every cache: another process wrote it. */
	function cetech_card_last_message( $mode ) {
		global $wpdb;
		return (int) $wpdb->get_var( $wpdb->prepare( "SELECT option_value FROM $wpdb->options WHERE option_name = %s", "woo_paystack_webhook_verified_at_$mode" ) );
	}

	/** One question to Paystack with the shop's own key. */
	function cetech_card_ask( $method, $path, $key ) {
		$answer = wp_remote_request( "https://api.paystack.co/$path", array(
			'method'  => $method,
			'timeout' => 45,
			'headers' => array( 'Authorization' => "Bearer $key", 'Content-Type' => 'application/json' ),
		) );
		if ( is_wp_error( $answer ) ) {
			throw new RuntimeException( 'Paystack could not be reached from this server: ' . $answer->get_error_message() );
		}
		$code = (int) wp_remote_retrieve_response_code( $answer );
		$body = json_decode( wp_remote_retrieve_body( $answer ), true );
		if ( 200 !== $code ) {
			$why = array(
				401 => 'Paystack does not know this key. It was typed wrongly, or it belongs to the other mode.',
				403 => "Paystack knows this key, but it may not look at or ping the account's addresses. A restricted key needs the rights webhooks:read and webhooks:write.",
				429 => 'Too many pings in one minute. Wait a minute.',
			);
			throw new RuntimeException( $why[ $code ] ?? "Paystack answered $code: " . sanitize_text_field( (string) ( $body['message'] ?? '' ) ) );
		}
		return $body;
	}

	/** An address as Paystack compares it: capitals in the first part and a slash at the end make no difference. */
	function cetech_card_same_address( $one, $other ) {
		$plain = function ( $address ) {
			$parts = wp_parse_url( trim( (string) $address ) );
			return strtolower( ( $parts['scheme'] ?? '' ) . '://' . ( $parts['host'] ?? '' ) ) . rtrim( $parts['path'] ?? '', '/' );
		};
		return $plain( $one ) === $plain( $other );
	}

	/** This shop's line in Paystack's list of addresses, and how many others stand there. */
	function cetech_card_find( $settings ) {
		$mine   = null;
		$others = 0;
		$next   = '';
		do {
			$page = cetech_card_ask( 'GET', 'integration/webhooks/endpoints?limit=50' . ( $next ? '&next=' . rawurlencode( $next ) : '' ), $settings->key );
			foreach ( (array) ( $page['data'] ?? array() ) as $line ) {
				if ( cetech_card_same_address( $line['webhook_url'] ?? '', $settings->address ) ) {
					$mine = $line;
				} else {
					++$others;
				}
			}
			$next = (string) ( $page['meta']['next'] ?? '' );
		} while ( $next );
		return array( $mine, $others );
	}

	/** The whole answer: lines to read, and whether it passed. */
	function cetech_card_messages( $word ) {
		if ( ! in_array( $word, array( 'look', 'ping' ), true ) ) {
			throw new RuntimeException( 'Say look or ping.' );
		}
		$set  = cetech_card_settings();
		$last = cetech_card_last_message( $set->mode );
		$say  = array(
			'Plugin: ' . ( $set->version ? $set->version : 'not active' ),
			'Mode: ' . $set->mode,
			'Customers see the card choice: ' . ( $set->shown ? 'yes' : 'no' ),
			"Key of this mode: $set->kind. Signing secret: " . ( $set->signing ? 'there' : 'none' ),
			"Address for Paystack's list: $set->address",
			'Last signed message the plugin believed: ' . ( $last ? gmdate( 'Y-m-d H:i:s', $last ) . ' UTC' : 'none yet' ),
		);
		if ( ! $set->version || version_compare( $set->version, '5.9.0', '<' ) ) {
			throw new RuntimeException( implode( "\n", $say ) . "\nPaystack's plugin 5.9.0 or later is needed: an older one keeps no time of a signed message." );
		}
		if ( 'look' === $word ) {
			return array( $say, true );
		}
		if ( '' === $set->key ) {
			throw new RuntimeException( implode( "\n", $say ) . "\nType the secret key of the $set->mode mode into the plugin's page first." );
		}
		if ( ! $set->signing && ! str_starts_with( $set->key, 'sk_' ) ) {
			throw new RuntimeException( implode( "\n", $say ) . "\nA restricted key signs no messages: type the signing secret of the $set->mode mode into the plugin's page too." );
		}
		list( $mine, $others ) = cetech_card_find( $set );
		$say[]                 = "Other addresses in Paystack's $set->mode list: $others. They belong to other shops; leave them as they are.";
		if ( ! $mine ) {
			throw new RuntimeException( implode( "\n", $say ) . "\nThis shop's address is not in Paystack's $set->mode list. Add it there, letter for letter." );
		}
		if ( empty( $mine['enabled'] ) ) {
			throw new RuntimeException( implode( "\n", $say ) . "\nThis shop's address is in Paystack's list, but switched off there." );
		}

		// Somebody who is not Paystack: the shop must refuse.
		$stranger = wp_remote_post( $set->address, array( 'timeout' => 45, 'body' => '{"event":"ping"}', 'headers' => array( 'Content-Type' => 'application/json' ) ) );
		$refused  = is_wp_error( $stranger ) ? 0 : (int) wp_remote_retrieve_response_code( $stranger );
		$say[]    = 'A message without a signature, sent by this server: ' . ( $refused ? "answered $refused" : 'could not be sent' ) . ( 401 === $refused ? ', refused as it must be' : '. It has to be 401: send one from another computer to be sure' );

		$start  = time();
		$ping   = cetech_card_ask( 'POST', 'integration/webhooks/endpoints/' . rawurlencode( $mine['webhook_url_code'] ) . '/ping', $set->key )['data'] ?? array();
		$status = $ping['http_status'] ?? null;
		$last   = cetech_card_last_message( $set->mode );
		$say[]  = "Paystack's signed ping: " . ( $status ? "the shop answered $status" : 'Paystack could not reach the shop' ) . ( isset( $ping['latency_ms'] ) ? " in {$ping['latency_ms']} ms" : '' );
		// The plugin writes down when it believed a message only when it holds a signing secret. With a secret key
		// alone the proof is the difference: the same address refuses a stranger with 401 and answers Paystack 200.
		$noted  = $last >= $start;
		$proven = $set->signing ? $noted && 200 !== $refused : 401 === $refused;
		$say[]  = $set->signing
			? 'The plugin believed the signature: ' . ( $noted ? 'yes, at ' . gmdate( 'H:i:s', $last ) . ' UTC' : 'no' )
			: 'No signing secret is typed, so the plugin checks with the secret key and writes down no time.';
		$passed = ! empty( $ping['ok'] ) && 200 === (int) $status && $proven;
		if ( ! $passed && 401 === (int) $status ) {
			$say[] = 'The message arrived and its signature did not fit: compare the ' . ( $set->signing ? 'signing secret' : 'secret key' ) . " of the $set->mode mode with the one at Paystack." . ( $set->signing ? '' : ' If they are the same, type the signing secret too.' );
		} elseif ( ! $passed && 403 === (int) $status ) {
			$say[] = 'Something in front of the shop turned Paystack away before the plugin saw the message.';
		}
		$say[] = $passed
			? "PASSED: Paystack's own message reaches this shop in $set->mode mode and is believed."
			: 'NOT PASSED: do not offer card payments yet.';
		return array( $say, $passed );
	}
}

if ( ! defined( 'CETECH_CARD_MESSAGES_TRY' ) ) {
	try {
		list( $lines, $passed ) = cetech_card_messages( $args[0] ?? '' );
	} catch ( RuntimeException $e ) {
		WP_CLI::error( $e->getMessage() );
	}
	array_map( array( 'WP_CLI', 'log' ), $lines );
	if ( ! $passed ) {
		WP_CLI::halt( 1 );
	}
}
