<?php
/**
 * Tries at_the_shop.php on a practice shop, never on a real one. WoodMart and B2BKing are paid and are not
 * there: this file stands in for the kinds of post they add, so it proves what is written and taken back, and
 * nothing about the prices those plugins then show.
 *
 *   wp eval-file try_at_the_shop.php <shop.json> <a folder it may write in>
 */

defined( 'ABSPATH' ) || exit;

if ( ! str_ends_with( (string) wp_parse_url( home_url(), PHP_URL_HOST ), '.localhost' ) && 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only for a practice shop.' );
}
list( $sheet, $folder ) = $args;
$back = rtrim( $folder, '/' ) . '/samples_way_back_' . uniqid() . '.json';
register_post_type( 'wd_woo_discounts', array( 'public' => true ) );
register_post_type( 'b2bking_group', array( 'public' => true ) );
$groups = array();
foreach ( array( 'Wholesaler', 'Distributor', 'Reseller', 'Contractor' ) as $name ) {
	$groups[ $name ] = wp_insert_post( array( 'post_type' => 'b2bking_group', 'post_status' => 'publish', 'post_title' => $name ) );
}
$wrong = 0;
$check = function ( $said, $true, $seen = '' ) use ( &$wrong ) {
	WP_CLI::log( ( $true ? 'ok    ' : 'WRONG ' ) . $said . ( $true ? '' : '  [' . wp_json_encode( $seen ) . ']' ) );
	$wrong += $true ? 0 : 1;
};
$args = array();
include __DIR__ . '/at_the_shop.php';

$one = function ( $sku ) { return wc_get_product( wc_get_product_id_by_sku( $sku ) ); };
cetech_samples_run( array( 'look', $sheet ) );
$check( 'Looking makes nothing', ! wc_get_product_id_by_sku( 'SAMPLE-CETECH-1' ) );
$made = cetech_samples_run( array( 'put', $sheet, $back ) );
$first = $one( 'SAMPLE-CETECH-1' );
$check( 'Five products and two WoodMart rules', 7 === count( $made ), $made );
$check( 'The products are private and in no list', 'private' === $first->get_status() && 'hidden' === $first->get_catalog_visibility() );
$rule  = (int) get_post_meta( $first->get_id(), '_cetech_sample_rule', true );
$rules = get_post_meta( $rule, 'discount_rules', true );
$check( 'WoodMart: 10 off from 5 to 19 and 20 off from 20 on, on this product only', array( '5', '19', '10', '20', '', '20' ) === array( $rules[0]['_woodmart_discount_rules_from'], $rules[0]['_woodmart_discount_rules_to'], $rules[0]['_woodmart_discount_amount_value'], $rules[1]['_woodmart_discount_rules_from'], $rules[1]['_woodmart_discount_rules_to'], $rules[1]['_woodmart_discount_amount_value'] ) && (string) $first->get_id() === get_post_meta( $rule, 'discount_condition', true )[0]['query'], $rules );
$third = $one( 'SAMPLE-CETECH-3' );
$check( 'B2BKing: the steps for everybody', '10:90.00;50:85.00;' === $third->get_meta( 'b2bking_product_pricetiers_group_b2c' ), $third->get_meta( 'b2bking_product_pricetiers_group_b2c' ) );
$check( 'B2BKing: the wholesaler price with the VAT, and its steps', '81.60' === $third->get_meta( 'b2bking_regular_product_price_group_' . $groups['Wholesaler'] ) && '50:76.80;200:72.00;' === $third->get_meta( 'b2bking_product_pricetiers_group_' . $groups['Wholesaler'] ) );
$check( 'A product with a wholesale price has no WoodMart rule', ! $third->get_meta( '_cetech_sample_rule' ) && ! $one( 'SAMPLE-CETECH-2' )->get_meta( '_cetech_sample_rule' ) );
$again = cetech_samples_run( array( 'put', $sheet, $back . '.2', 'percent', 'visible' ) );
$rules = get_post_meta( $rule, 'discount_rules', true );
$check( 'Again, in percent and for whoever has the link: nothing is made twice', array() === $again && '3.125' === $rules[0]['_woodmart_discount_percentage_value'] && 'publish' === $one( 'SAMPLE-CETECH-1' )->get_status(), array( $again, $rules ) );
cetech_samples_run( array( 'undo', $back ) );
$check( 'Taken back: no product and no rule is left', ! wc_get_product_id_by_sku( 'SAMPLE-CETECH-1' ) && ! get_post( $rule ) );
foreach ( $groups as $id ) {
	wp_delete_post( $id, true );
}
@unlink( $back );
$wrong ? WP_CLI::error( "$wrong wrong" ) : WP_CLI::success( 'All as it should be.' );
