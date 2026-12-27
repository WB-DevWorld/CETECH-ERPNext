<?php
/**
 * Gets a WooCommerce shop ready for the samples of at_the_shop.php: switches WoodMart's Dynamic Discounts on
 * and makes the B2BKing groups that the sheet names. README.md says when to use which word.
 *
 *   wp eval-file ready_for_samples.php look <shop.json>
 *   wp eval-file ready_for_samples.php on   <shop.json> <file for the way back>
 *   wp eval-file ready_for_samples.php undo <the same file>
 *
 * "look" changes nothing. A discount rule that is published already would start to work the moment the
 * discounts are on, so "on" stops where there is one.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_ready_run' ) ) {

	/** Where WoodMart keeps its Theme Settings, and the one we need in it. */
	define( 'CETECH_READY_OPTION', 'xts-woodmart-options' );
	define( 'CETECH_READY_SWITCH', 'discounts_enabled' );

	/** Published discount rules that are not our samples. Read past WordPress: the kind is unknown while the switch is off. */
	function cetech_ready_rules_in_use() {
		global $wpdb;
		return array_map(
			'intval',
			$wpdb->get_col(
				"SELECT p.ID FROM {$wpdb->posts} p
				LEFT JOIN {$wpdb->postmeta} ours ON ours.post_id = p.ID AND ours.meta_key = '_cetech_sample'
				WHERE p.post_type = 'wd_woo_discounts' AND p.post_status = 'publish' AND ours.meta_id IS NULL"
			)
		);
	}

	/** B2BKing's groups at this shop: name => number. */
	function cetech_ready_groups() {
		$groups = array();
		foreach ( get_posts( array( 'post_type' => 'b2bking_group', 'post_status' => 'publish', 'numberposts' => -1, 'orderby' => 'ID', 'order' => 'ASC' ) ) as $post ) {
			$groups[ $post->post_title ] = $post->ID;
		}
		return $groups;
	}

	/** What the sheet needs: whether a WoodMart discount, and which groups. */
	function cetech_ready_needs( $file ) {
		$sheet = is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null;
		if ( empty( $sheet['products'] ) ) {
			WP_CLI::error( "$file cannot be read. Nothing done." );
		}
		$names    = array();
		$woodmart = false;
		foreach ( $sheet['products'] as $product ) {
			$names    = array_merge( $names, array_keys( $product['groups'] ) );
			$woodmart = $woodmart || ( ! $product['groups'] && count( $product['everyone'] ) > 1 );
		}
		return array( $woodmart, array_values( array_unique( $names ) ) );
	}

	/** Says what is there and what is missing. Returns: must the switch go on, which groups, from which group, what stands in the way. */
	function cetech_ready_plan( $file ) {
		list( $woodmart, $names ) = cetech_ready_needs( $file );
		$settings = get_option( CETECH_READY_OPTION );
		$on       = is_array( $settings ) && ! empty( $settings[ CETECH_READY_SWITCH ] );
		$switch   = $woodmart && ! $on;
		$ways     = array();
		if ( $switch && ! is_array( $settings ) ) {
			$ways[] = "WoodMart's Theme Settings are not where this program looks for them: switch Dynamic Discounts on by hand";
		}
		$rules = cetech_ready_rules_in_use();
		if ( $switch && $rules ) {
			$ways[] = 'these discount rules are published and would start to work at once: ' . implode( ', ', $rules );
		}
		// B2BKing names its groups to WordPress only in the admin pages, so its own class is asked for.
		$b2bking = class_exists( 'B2bking' ) || class_exists( 'B2bkingcore' ) || post_type_exists( 'b2bking_group' );
		$groups  = $b2bking ? cetech_ready_groups() : array();
		$missing = array_values( array_diff( $names, array_keys( $groups ) ) );
		if ( $names && ! $b2bking ) {
			$ways[] = 'B2BKing is not on this shop';
		}
		$like = (int) get_option( 'b2bking_b2bgroup_id_setting', 0 );
		$like = in_array( $like, $groups, true ) ? $like : (int) reset( $groups );
		if ( $missing && $b2bking && ! $like ) {
			$ways[] = 'B2BKing has no group whose ways to pay and to deliver could be copied';
		}
		WP_CLI::log( "WoodMart's Dynamic Discounts: " . ( $on ? 'on' : 'off' ) . ( post_type_exists( 'wd_woo_discounts' ) ? ', and WoodMart shows its rules' : ', and WoodMart shows no rules' ) . '. Published rules that are not samples: ' . count( $rules ) . '.' );
		WP_CLI::log( 'B2BKing groups: ' . ( $groups ? implode( ', ', array_keys( $groups ) ) : 'none' ) . '. Missing for this sheet: ' . ( $missing ? implode( ', ', $missing ) : 'none' ) . '.' );
		foreach ( $ways as $way ) {
			WP_CLI::warning( $way );
		}
		return array( $switch, $missing, $like, $ways );
	}

	function cetech_ready_on( $plan, $file ) {
		list( $switch, $missing, $like, $ways ) = $plan;
		if ( $ways ) {
			WP_CLI::error( 'Nothing done.' );
		}
		if ( file_exists( $file ) ) {
			WP_CLI::error( "$file is there already. Give a new name, so that an earlier way back is not lost." );
		}
		$done = array( 'switch' => null, 'groups' => array() );
		$keep = function () use ( &$done, $file ) {
			if ( false === file_put_contents( $file, wp_json_encode( $done ) ) ) {
				WP_CLI::error( "$file cannot be written. Stopped." );
			}
		};
		$keep();
		foreach ( $missing as $name ) {
			// Made as a draft and written down first, then published with every setting of the group beside it.
			$id = wp_insert_post( array( 'post_type' => 'b2bking_group', 'post_status' => 'draft', 'post_title' => $name ), true );
			if ( is_wp_error( $id ) ) {
				WP_CLI::error( "The group $name: " . $id->get_error_message() );
			}
			$done['groups'][ $name ] = $id;
			$keep();
			foreach ( get_post_meta( $like ) as $key => $values ) {
				if ( 0 === strpos( $key, 'b2bking_' ) ) {
					update_post_meta( $id, $key, wp_slash( maybe_unserialize( $values[0] ) ) );
				}
			}
			update_post_meta( $id, '_cetech_sample_group', 1 );
			wp_update_post( array( 'ID' => $id, 'post_status' => 'publish' ) );
			WP_CLI::log( "Group $name is $id, with the settings of " . get_the_title( $like ) . '.' );
		}
		if ( $switch ) {
			$settings       = get_option( CETECH_READY_OPTION );
			$done['switch'] = array( 'there' => array_key_exists( CETECH_READY_SWITCH, $settings ), 'was' => $settings[ CETECH_READY_SWITCH ] ?? null );
			$keep();
			$settings[ CETECH_READY_SWITCH ] = '1';
			update_option( CETECH_READY_OPTION, $settings );
			WP_CLI::log( "WoodMart's Dynamic Discounts are switched on." );
		}
		WP_CLI::success( "Say look once more: it has to say that WoodMart shows its rules. The way back is in $file. Empty the page cache." );
		return $done;
	}

	function cetech_ready_undo( $file ) {
		$done = is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null;
		if ( ! is_array( $done ) || ! isset( $done['groups'] ) ) {
			WP_CLI::error( "$file cannot be read. Nothing done." );
		}
		global $wpdb;
		$samples = (int) $wpdb->get_var( "SELECT COUNT(*) FROM {$wpdb->postmeta} WHERE meta_key = '_cetech_sample'" );
		if ( $samples ) {
			WP_CLI::error( 'The samples are still here. Take them back first (at_the_shop.php undo). Nothing done.' );
		}
		foreach ( $done['groups'] as $name => $id ) {
			$members = (int) $wpdb->get_var( $wpdb->prepare( "SELECT COUNT(*) FROM {$wpdb->usermeta} WHERE meta_key = 'b2bking_customergroup' AND meta_value = %s", (string) $id ) );
			if ( $members ) {
				WP_CLI::warning( "$name has $members customers by now and stays." );
			} elseif ( get_post_meta( $id, '_cetech_sample_group', true ) ) {
				wp_delete_post( $id, true );
				WP_CLI::log( "Group $name is gone." );
			}
		}
		if ( ! empty( $done['switch'] ) ) {
			$rules = cetech_ready_rules_in_use();
			if ( $rules ) {
				WP_CLI::warning( 'Dynamic Discounts stay on: somebody made rules of their own since: ' . implode( ', ', $rules ) );
			} else {
				$settings = get_option( CETECH_READY_OPTION );
				if ( $done['switch']['there'] ) {
					$settings[ CETECH_READY_SWITCH ] = $done['switch']['was'];
				} else {
					unset( $settings[ CETECH_READY_SWITCH ] );
				}
				update_option( CETECH_READY_OPTION, $settings );
				WP_CLI::log( "WoodMart's Dynamic Discounts are as they were." );
			}
		}
		WP_CLI::success( 'Taken back. Empty the page cache.' );
	}

	function cetech_ready_run( $words ) {
		$word = $words[0] ?? '';
		if ( 'look' === $word && ! empty( $words[1] ) ) {
			cetech_ready_plan( $words[1] );
			WP_CLI::success( 'Nothing was changed.' );
		} elseif ( 'on' === $word && ! empty( $words[2] ) ) {
			return cetech_ready_on( cetech_ready_plan( $words[1] ), $words[2] );
		} elseif ( 'undo' === $word && ! empty( $words[1] ) ) {
			cetech_ready_undo( $words[1] );
		} else {
			WP_CLI::error( 'Say look <shop.json>, on <shop.json> <file for the way back>, or undo <that file>.' );
		}
	}
}

if ( ! empty( $args ) ) {
	cetech_ready_run( $args );
}
