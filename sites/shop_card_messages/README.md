# Do Paystack's own messages reach the shop?

When a customer pays by card and closes the browser, only Paystack's message tells the shop that the order is paid. So a shop offers card payments only after one of these messages has arrived there and the shop believed its signature. On a test copy that is shown with a test card. On a real shop nobody pays with a test card, and nobody charges a real card to try something out. Paystack has a third way: it sends a signed **ping** to a shop's address, in live mode too, with no order and no money.

`card_messages.php` runs on the shop's own server, asks Paystack for that ping with the key the shop already holds, and says whether Paystack's own plugin for WooCommerce (5.9.0 or later) believed it.

| Word | What it does |
|---|---|
| `look` | Version, test or live mode, whether customers see the card choice, which kind of key is typed, the address for Paystack's list, when the plugin last believed a signed message. Asks nobody. |
| `ping` | First sends the shop a message without a signature, which must be refused. Then Paystack's ping. Ends with **PASSED** or **NOT PASSED** and why. |

It changes no setting, makes no order, and never shows a key, a signing secret, or another shop's address on the same Paystack account.

**PASSED** means more than a 200, because a page that answers everybody says 200 too. With a signing secret typed: Paystack says the shop answered 200, and the plugin itself noted a signed message in that second. With the secret key alone the plugin notes nothing, so the proof is the difference: the same address refused a stranger with 401.

## On a real shop, before the first card payment

The card choice stays hidden from customers until step 5.

1. The plugin is active and its version is 5.9.0 or later. Its settings page shows the shop's address in red.
2. The owner adds that address at Paystack in **live** mode (Developers, Webhooks) with all transaction and refund events. **Add, never type over**: other shops may use the same account. The signing secret is shown and copied. It is never renewed: the other shops may use it too.
3. The owner types the live public key, the live secret key and, where Paystack shows one, the live signing secret into the plugin's page. Test mode off, **Enable** not ticked.
4. `look`, then `ping`. Only **PASSED** counts.
5. **Enable** is ticked. A person orders by card as a guest up to Paystack's page, sees the right amount and no sign of test mode, and closes it without paying.
6. The first real card order is watched: 200 in Paystack's list, the order on Processing, its stock taken once. Otherwise the card choice goes off again.

What the ping does not show: that a paid order turns to Processing. That is shown on a test copy, with test cards ([one test payment with nobody at a browser](../paystack_try/README.md)).

## When it does not pass

| It says | What to do |
|---|---|
| answered 401 | The message arrived, the signature did not fit: the signing secret or the key was copied from the other mode, or not whole |
| answered 403 | Something in front of the shop (a robot check, a firewall) turned Paystack away. Paystack's addresses are on [its page about webhooks](https://paystack.com/docs/v2/developer-tools/integration/webhooks) |
| answered 200, not believed | Something else than the plugin answered: a page store, or another shop's address |
| may not look at or ping | A restricted key needs the rights `webhooks:read` and `webhooks:write` |

## Tried

`try.php` runs on a practice shop only (28 December 2026, WooCommerce 11.4, Paystack's plugin 5.9.0): the shop, the plugin and the plugin's check of the signature are real, and Paystack's half is stood in, from its documents. Twenty lines have to say ok. The first real ping is still to come; write here what it said.

```bash
docker cp sites/shop_card_messages woo-shop:/tmp/cards
docker exec -u www-data -w /var/www/html -e THIS_IS_A_PRACTICE_SHOP=yes woo-shop \
  php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval-file /tmp/cards/try.php
```
