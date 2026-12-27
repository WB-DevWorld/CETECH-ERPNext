# One test payment with nobody at a browser

Two ways to answer one question about a **test copy** of a WooCommerce shop that takes cards and Mobile Money through Paystack's own plugin: is an order marked paid from Paystack's message alone, as when the customer closes the browser right after paying?

A person cannot show it by closing the browser. Paystack's window lies over the shop's own page, and that page tells the shop about the payment within a second.

## A person pays, and the shop does not listen to the browser

Use this one where test payments, too, are made by a person.

1. Copy `ignore_the_return_for_a_test.php` into `wp-content/mu-plugins/` of the test copy. It works for three hours, and only while Paystack's plugin is in test mode.
2. The person orders one piece and pays with Paystack's test card, as any customer would. The page then says "The payment is made. For this test the shop does not listen to your browser".
3. Look at the order. **Processing**, with the payment's reference: Paystack's message alone marked it paid. **Pending payment** although Paystack lists the payment as successful: the message did not arrive or was refused; look at the address set in Paystack for test messages, and at WooCommerce > Status > Logs, `paystack`.
4. Delete the file.

## The server pays by itself

`paid_without_a_browser.php`: the server makes an order with one piece and asks Paystack, in its test mode, to take the payment from Paystack's own test number for MTN Mobile Money.

    THIS_IS_A_PRACTICE_SHOP=yes wp eval-file paid_without_a_browser.php <number of a product> alone
    THIS_IS_A_PRACTICE_SHOP=yes wp eval-file paid_without_a_browser.php <number of a product> together

| Word | What it does | What must come |
| --- | --- | --- |
| `alone` | Nobody comes back to the shop | `Success: Paid by Paystack's message alone, and counted once.` |
| `together` | The customer's return is played through the plugin's own code, as soon as Paystack says "paid", so that it meets the message | `Success: Paid and counted once, with the message and the return.` Without the store app's shop helper `cetech-one-payment-at-a-time.php` the piece may leave the stock twice; whether the two meet is chance, so one good run proves nothing |

- Each run leaves one order at the test copy, for "Test Without A Browser". It is read into ERPNext like any other.
- It refuses a shop where Paystack's plugin is not switched on in test mode with a test key, and it never shows the key. No money moves.
- **NOT PAID at the shop** with Paystack saying `success` means that the message did not arrive or was refused: look at the address set in Paystack for test messages, and at WooCommerce > Status > Logs, `paystack`.
- It waits up to two minutes. Paystack sends a test message again for ten hours, so an order can still turn paid later.

Tried on 27 December 2026 on the practice shop of [sites/woo_journeys](../woo_journeys/README.md) (WooCommerce 11.4, Paystack's plugin 5.9.0), where `practice-only.php` stands in for Paystack: the first way with the file fresh and four hours old, both words of the second, and its three refusals. What Paystack itself answers to a charge in test mode is seen only at a shop with a real test key. Read in Paystack's documentation the same day: the [Charge API](https://paystack.com/docs/api/charge/) and the [test numbers](https://paystack.com/docs/payments/test-payments/).
