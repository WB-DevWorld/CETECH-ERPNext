// Walks a WooCommerce shop as a customer without an account, on a phone or a computer: the list, one product,
// the basket and the checkout, for one town. It writes down what the customer meets and stops at the checkout.
// It never presses "Place order", so it leaves no order and pays nothing.
//
//   node walk.js <shop address> [--product <address or part after the shop's>] [--region "Greater Accra"]
//                [--town Accra] [--desk] [--out <folder for pictures>] [--at <ip of a practice shop>]
//                [--closed <address of a product that must be sold out>]
//                [--collect] [--with <address of a second product, delivered>] [--way "Next day"]
//                [--pieces 10] [--again 5] [--again-way "Same day"] [--again-collect] [--again-region Ashanti]
//                [--move Ashanti]
//
// --move changes the region at the checkout to another one and back, and then looks at the basket page once more.
// --again puts the first product into the basket a second time, that many pieces, if wanted with another delivery
// or for another region. The basket page, the checkout and the shop's own count of the basket must then agree.
//
// A shop with the CETECH Delivery Engine asks at each product whether it is delivered or collected. --collect
// collects the first product at the shop; --with puts a second one, delivered, into the same basket; --way names
// the delivery to choose, else the shop's own first choice stays.
//
// Copyright (c) 2026, CETECH Ghana. License: MIT.
const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');

const given = process.argv.slice(2);
const option = (name, otherwise) => { const i = given.indexOf(`--${name}`); return i < 0 ? otherwise : given[i + 1]; };
const shop = (given[0] || '').replace(/\/*$/, '/');
if (!/^https:\/\/[^/]+\//.test(shop)) { console.error('Say the shop\'s address, with https://'); process.exit(2); }
const desk = given.includes('--desk');
const region = option('region', 'Greater Accra');
const town = option('town', 'Accra');
const out = option('out', '');
const at = option('at', '');
const collect = given.includes('--collect');
const second = option('with', '');
const way = option('way', '');
const pieces = Number(option('pieces', 1));
const again = Number(option('again', 0));
if (out) fs.mkdirSync(out, { recursive: true });

const started = Date.now();
const problems = [];
const say = (what, said) => console.log(`${((Date.now() - started) / 1000).toFixed(0).padStart(4)}s  ${what.padEnd(10)} ${said}`);
const wrong = (what, said) => { problems.push(`${what}: ${said}`); say(what, `NOT RIGHT: ${said}`); };
const words = (text) => (text || '').replace(/\s+/g, ' ').trim();

async function main() {
  const browser = await chromium.launch(at ? { args: [`--host-resolver-rules=MAP ${new URL(shop).hostname} ${at}`, `--proxy-bypass-list=${new URL(shop).hostname}`], proxy: { server: 'http://127.0.0.1:9', bypass: new URL(shop).hostname } } : {});
  const context = await browser.newContext({
    ...(desk ? { viewport: { width: 1366, height: 900 } } : devices['Pixel 7']),
    ignoreHTTPSErrors: !!at,
  });
  // Jetpack's file host is closed to some machines. The same files stand on the shop itself.
  await context.route('https://c0.wp.com/**', async (route) => {
    const file = new URL(route.request().url()).pathname;
    const core = file.match(/^\/c\/[^/]+\/((?:wp-includes|wp-admin)\/.*)$/);
    const plugin = file.match(/^\/p\/([^/]+)\/[^/]+\/(.*)$/);
    const own = core ? shop + core[1] : plugin ? `${shop}wp-content/plugins/${plugin[1]}/${plugin[2]}` : null;
    if (!own) return route.abort();
    try {
      const answer = await context.request.get(own);
      return route.fulfill({ status: answer.status(), contentType: answer.headers()['content-type'], headers: { 'access-control-allow-origin': '*' }, body: await answer.body() });
    } catch (e) { return route.abort(); }
  });
  const page = await context.newPage();
  // WooCommerce asks for a size or a colour in a box of the browser's own.
  page.on('dialog', async (box) => { say('product', `a box opens: "${words(box.message())}"`); await box.accept().catch(() => {}); });
  page.on('pageerror', (e) => say('script', `error on ${page.url().replace(shop, '/')}: ${words(e.message).slice(0, 140)}`));
  const picture = async (name) => { if (out) await page.screenshot({ path: path.join(out, `${desk ? 'desk' : 'phone'}_${name}.png`) }); };
  const go = async (address, what) => {
    const from = Date.now();
    const answer = await page.goto(address, { waitUntil: 'domcontentloaded', timeout: 90000 });
    say(what, `${answer.status()} after ${((Date.now() - from) / 1000).toFixed(1)} s, ${page.url()}, "${words(await page.title())}"`);
    if (!answer.ok()) wrong(what, `the page answers ${answer.status()}`);
    // A shop that delays its scripts starts them at the first sign of a person.
    await page.mouse.move(40, 200); await page.mouse.wheel(0, 200);
    await page.waitForTimeout(3500);
  };
  const messages = () => page.evaluate(() => [...document.querySelectorAll('.woocommerce-error, .woocommerce-message, .woocommerce-info, .wc-block-components-notice-banner, [role="alert"], .cetech-notice')]
    .filter((e) => e.offsetParent && e.innerText.trim())
    .map((e) => { const r = e.getBoundingClientRect(); return { text: e.innerText.replace(/\s+/g, ' ').trim().slice(0, 200), seen: r.bottom > 0 && r.top < innerHeight }; }));

  // A product that is not on sale: its page opens, says so, and offers no button.
  if (option('closed', '')) {
    await go(new URL(option('closed'), shop).href, 'closed');
    const said = words((await page.locator('.summary .stock, .product .stock, .summary .wd-product-stock').allInnerTexts().catch(() => [])).join(' | '));
    const button = await page.locator('form.cart .single_add_to_cart_button:visible').count();
    say('closed', `the page says ${said ? `"${said}"` : 'nothing about its stock'}; "Add to cart" is ${button ? 'THERE' : 'not there'}`);
    // A product with sizes keeps its button; what counts is what the button does once a size is chosen.
    const sizes = page.locator('form.variations_form select[name^="attribute_"]');
    if (button && await sizes.count()) {
      const open = await page.locator('form.variations_form').first().evaluate((f) => { try { const all = JSON.parse(f.dataset.productVariations || f.dataset.product_variations); return Array.isArray(all) ? all.filter((v) => v.is_in_stock).map((v) => Object.values(v.attributes).join(' / ')) : null; } catch (e) { return null; } });
      for (let i = 0; i < await sizes.count(); i++) {
        const first = await sizes.nth(i).evaluate((e) => (([...e.options].find((o) => o.value)) || {}).value || null);
        if (first) { await sizes.nth(i).selectOption(first, { force: true }); await page.waitForTimeout(1500); }
      }
      const shut = await page.locator('form.cart .single_add_to_cart_button').first().evaluate((b) => b.disabled || b.classList.contains('disabled'));
      say('closed', `it comes in sizes: ${open === null ? 'too many to read at once' : open.length ? `ON SALE: ${open.join(', ')}` : 'none of them is on sale'}; with the first one chosen the button is ${shut ? 'shut' : 'OPEN'}`);
      if (!shut || (open && open.length)) wrong('closed', 'a size of a product that should be sold out can be bought');
    } else if (button) wrong('closed', 'a product that should be sold out can still be pressed');
    else if (!/out of stock|sold out/i.test(said)) wrong('closed', 'the page does not say that the product is sold out');
    await picture('closed');
    return;
  }

  // 1. The list.
  await go(option('list', '') ? new URL(option('list'), shop).href : `${shop}shop/`, 'list');
  const buttons = await page.$$eval('.product a.button, .product .add_to_cart_button, .product .wd-add-btn a', (all) => {
    const counted = {};
    new Set(all).forEach((a) => { const t = a.innerText.replace(/\s+/g, ' ').trim() || a.getAttribute('aria-label') || '(no words)'; counted[t] = (counted[t] || 0) + 1; });
    return counted;
  });
  say('list', `buttons: ${JSON.stringify(buttons)}`);
  const inList = await page.evaluate(() => (document.body.innerText.match(/available in (?:the )?(?:physical shop|warehouse)/gi) || []).length);
  say('list', `words about where the goods stand: ${inList || 'none'}`);
  let product = option('product', '');
  if (!product) {
    product = await page.$$eval('.product:not(.outofstock)', (all) => (all.map((p) => p.querySelector('.product-image-link, .woocommerce-LoopProduct-link, .wd-entities-title a, a[href*="/product/"]')).find(Boolean) || {}).href || '');
    if (!product) return wrong('list', 'no product that can be bought');
  }
  await picture('1_list');

  // 2. The product, first without choosing where it goes, as a hurried customer does.
  const putIn = async (address, { collected, nth, amount = 1, by = way, to = region, hurried = true }) => {
  await go(new URL(address, shop).href, 'product');
  const price = words(await page.locator('.summary .price, .wd-single-price .price, p.price').first().innerText().catch(() => ''));
  say('product', `price ${price || 'not found'}`);
  const add = page.locator('form.cart .single_add_to_cart_button').first();
  if (!(await add.count())) { wrong('product', 'no Add to cart button'); await picture(`2_product${nth}`); return false; }
  const inBasket = async () => page.evaluate(async (base) => {
    const answer = await fetch(`${base}wp-json/wc/store/v1/cart`, { credentials: 'same-origin' }).catch(() => null);
    return answer && answer.ok ? (await answer.json()).items_count : null;
  }, shop);
  const press = async (when) => {
    await add.scrollIntoViewIfNeeded();
    const much = page.locator('form.cart input.qty').first();
    if (amount > 1 && await much.count()) { await much.fill(String(amount)); await much.dispatchEvent('change'); await page.waitForTimeout(1200); if (asked) await settled(`${amount} pieces`); }
    const had = await inBasket().catch(() => 0) || 0;
    // The price of a chosen size carries the same mark as a message: what stood there before the press is no answer.
    const stood = new Set((await messages().catch(() => [])).map((m) => m.text));
    const news = async () => (await messages().catch(() => [])).filter((m) => !stood.has(m.text));
    const from = Date.now();
    await add.click({ timeout: 15000 }).catch((e) => wrong('product', `the button cannot be pressed ${when}: ${words(e.message).slice(0, 160)}`));
    // A slow shop answers after ten seconds and more: wait for its word, or for the basket to change.
    await page.waitForTimeout(3000);
    let count = await inBasket().catch(() => null);
    let said = await news();
    while (Date.now() - from < 60000 && !(count > had) && !said.length) {
      await page.waitForTimeout(3000);
      count = await inBasket().catch(() => null);
      said = await news();
    }
    say('product', `the shop answered ${((Date.now() - from) / 1000).toFixed(0)} s after the press`);
    say('product', `${when}: ${count} in the basket; the shop says ${said.length ? said.map((m) => `"${m.text}"${m.seen ? '' : ' (out of sight)'}`).join(', ') : 'nothing'}`);
    if (!count && said.length && !said.some((m) => m.seen)) say('product', 'the customer sees no reason on the screen');
    return count;
  };
  const places = page.locator('form.cart select, .summary select, .product select:not(#rating)');
  const asks = await places.evaluateAll((all) => all.map((s) => ({ name: s.name || s.id, options: s.options.length, first: s.options[0] ? s.options[0].text : '' })));
  if (asks.length) say('product', `asks for: ${asks.map((a) => `${a.name} (${a.options} choices, "${a.first}")`).join('; ')}`);
  // The Delivery Engine's own questions: delivered or collected, the region, and which delivery.
  const engine = page.locator('.cetech-de-product-delivery-selector').first();
  const settled = async (what) => {
    const from = Date.now();
    await page.waitForTimeout(700);
    const quiet = await page.waitForFunction(() => ![...document.querySelectorAll('.cetech-de-delivery-selector__status')].some((e) => e.offsetParent && /updating|loading/i.test(e.innerText)), null, { timeout: 60000, polling: 200 }).then(() => true, () => false);
    if (!quiet) return wrong('delivery', `still loading the delivery choices a minute after ${what}`);
    say('delivery', `${what}: ${((Date.now() - from) / 1000).toFixed(1)} s`);
  };
  const theirWords = async () => words(await engine.evaluate((f) => { const c = f.cloneNode(true); c.querySelectorAll('select, script').forEach((e) => e.remove()); const box = document.createElement('div'); box.style.cssText = 'position:absolute;left:-9999px'; box.append(c); document.body.append(box); const t = c.innerText; box.remove(); return t; }).catch(() => ''));
  const asked = await engine.count() > 0;
  const before = await inBasket().catch(() => null) || 0;
  if (asked) {
    await settled('the first look');
    // The words about where the goods stand may be anywhere on the page, so they are looked for in all of it.
    const label = await page.evaluate(() => [...new Set((document.body.innerText.match(/(?:available )?in (?:the )?physical shop|(?:available )?in (?:the )?warehouse|in store\b|estimated delivery[^\n]*/gi) || []).map((t) => t.trim()))]);
    say('delivery', `words on the page about the goods: ${label.join(' | ') || 'none'}`);
    const pickup = page.locator('input[name="cetech_de_fulfilment_ui"][value="store_pickup"]').first();
    const open = await pickup.count() > 0 && await pickup.isEnabled();
    say('delivery', `store pickup is ${open ? 'offered' : 'not offered'}`);
    if (collected && !open) wrong('delivery', 'this product should be one to collect, and the page does not offer it');
  }
  let count = hurried ? await press('without choosing anything') : before;
  if (count !== null) count -= before;
  await picture(`2_product${nth}_first_press`);
  if (count <= 0) {
    // Sizes and colours come before the delivery, which waits for them: the first of each that is on sale. A choice can close others, so one after the other.
    const choices = page.locator('form.cart select[name^="attribute_"]');
    for (let i = 0; i < await choices.count(); i++) {
      const choice = choices.nth(i);
      const first = await choice.evaluate((s) => (([...s.options].find((o) => o.value && !o.disabled)) || {}).value || null);
      if (first === null) { wrong('product', `nothing to choose for ${await choice.getAttribute('name')}`); continue; }
      await choice.selectOption(first, { force: true });
      await page.waitForTimeout(1500);
    }
    if (await choices.count()) {
      const chosen = await choices.evaluateAll((all) => all.map((s) => s.options[s.selectedIndex].text.trim()).join(', '));
      const its = words((await page.locator('.woocommerce-variation-price:visible, .woocommerce-variation-availability:visible').allInnerTexts().catch(() => [])).join(', '));
      say('product', `chosen: ${chosen}${its ? `; it says ${its}` : ''}`);
      if (asked) await settled('the size chosen');
    }
    if (asked) {
      if (collected) {
        await page.locator('label[for="cetech-de-fulfilment-ui-store_pickup"]').first().click({ timeout: 8000 }).catch((e) => wrong('delivery', `pickup cannot be chosen: ${words(e.message).slice(0, 120)}`));
        await settled('pickup chosen');
      } else {
        // A product that can be both asks first which of the two it is.
        const brought = page.locator('label[for="cetech-de-fulfilment-ui-delivery"]').first();
        if (await brought.isVisible().catch(() => false)) { await brought.click({ timeout: 8000 }).catch((e) => wrong('delivery', `delivery cannot be chosen: ${words(e.message).slice(0, 120)}`)); await settled('delivery chosen'); }
        const state = page.locator('select[name="cetech_de_matching_state"]').first();
        if (await state.isVisible().catch(() => false)) {
          await state.selectOption({ label: to }, { force: true }).catch((e) => wrong('delivery', `the region cannot be chosen: ${words(e.message).slice(0, 120)}`));
          await settled(`${to} chosen`);
        }
        if (by) {
          const change = page.locator('.cetech-de-delivery-selection__change').first();
          if (await change.isVisible().catch(() => false)) { await change.click(); await page.waitForTimeout(1500); }
          const wanted = page.locator('.cetech-de-delivery-option label', { hasText: by }).first();
          if (await wanted.count()) { await wanted.click({ timeout: 8000 }).catch((e) => wrong('delivery', `"${by}" cannot be pressed: ${words(e.message).slice(0, 120)}`)); await settled(`"${by}" chosen`); }
          else wrong('delivery', `"${by}" is not offered`);
        }
      }
      say('delivery', `it says: ${(await theirWords()).slice(0, 420)}`);
    }
    for (let i = 0; !asked && i < await places.count(); i++) {
      const box = places.nth(i);
      const found = await box.evaluate((s, wanted) => { const o = [...s.options].find((x) => wanted.some((w) => x.text.trim().toLowerCase().startsWith(w.toLowerCase()))); return o ? o.value : null; }, [region, town]);
      if (found !== null) { await box.selectOption(found, { force: true }); say('product', `chosen: ${await box.evaluate((s) => s.options[s.selectedIndex].text.trim())}`); await page.waitForTimeout(4000); }
    }
    if (asked) await settled('before the second press');
    await picture(`3_product${nth}_place_chosen`);
    count = await press('with everything chosen');
    if (count !== null) count -= before;
  }
  if (!(count > 0)) { wrong('product', 'a customer cannot put it in the basket'); return false; }
  return true;
  };
  if (!await putIn(product, { collected: collect, nth: '', amount: pieces })) return;
  if (again && !await putIn(product, { collected: given.includes('--again-collect'), nth: '_again', amount: again, by: option('again-way', way), to: option('again-region', region), hurried: false })) return;
  if (second && !await putIn(second, { collected: false, nth: '_two' })) return;

  // 3. The basket and the checkout.
  // What the shop counts, and what a page shows as its total.
  const counted = async (when) => {
    const cart = await page.evaluate(async (base) => { const a = await fetch(`${base}wp-json/wc/store/v1/cart`, { credentials: 'same-origin' }); return a.ok ? a.json() : null; }, shop).catch(() => null);
    if (!cart) return null;
    const money = (value) => (Number(value) / 10 ** cart.totals.currency_minor_unit).toFixed(2);
    cart.items.forEach((i) => say(when, `the shop counts: ${i.quantity} of ${words(i.name)} at ${money(i.prices.price)}, together ${money(i.totals.line_subtotal)}`));
    say(when, `the shop counts: goods ${money(cart.totals.total_items)}, delivery ${money(cart.totals.total_shipping || 0)}, to pay ${money(cart.totals.total_price)}`);
    return money(cart.totals.total_price);
  };
  const shown = async () => { const t = words(await page.locator('.order-total .amount, .wc-block-components-totals-footer-item .wc-block-components-totals-item__value').last().innerText().catch(() => '')); const m = t.replace(/,/g, '').match(/[\d.]+/); return m ? Number(m[0]).toFixed(2) : null; };
  const totals = async () => words((await page.locator('.cart_totals, .wc-block-cart__sidebar, .woocommerce-checkout-review-order-table, .wc-block-checkout__sidebar').allInnerTexts().catch(() => [])).join(' | ')).slice(0, 700);
  await go(`${shop}cart/`, 'basket');
  say('basket', await totals() || 'no totals found');
  // Each line says how it reaches the customer.
  const lines = await page.locator('.woocommerce-cart-form .cart_item, .wc-block-cart-items__row').allInnerTexts().catch(() => []);
  lines.forEach((l) => say('basket', `line: ${words(l).slice(0, 260)}`));
  const inTheBasket = [await shown(), await counted('basket')];
  await picture('4_basket');
  if (out) await page.screenshot({ path: path.join(out, `${desk ? 'desk' : 'phone'}_4_basket_whole.png`), fullPage: true });
  await go(`${shop}checkout/`, 'checkout');
  if (!/checkout/.test(page.url())) { wrong('checkout', `it leads to ${page.url()}`); await picture('5_checkout'); return; }
  // WooCommerce's older checkout names its boxes billing_city, the newer one shipping-city or billing-city.
  const box = (name) => page.locator(`#billing_${name}, #shipping-${name}, #billing-${name}`).first();
  const fill = async (name, value) => {
    const here = box(name);
    if (!(await here.count())) return;
    if ((await here.evaluate((e) => e.tagName)) === 'SELECT') {
      const found = await here.evaluate((e, wanted) => { const o = [...e.options].find((x) => x.text.trim().toLowerCase() === wanted.toLowerCase()); return o ? o.value : null; }, value);
      if (found === null) return say('checkout', `${name}: no "${value}" to choose`);
      await here.selectOption(found, { force: true, timeout: 5000 });
    } else if (await here.isVisible()) { await here.fill(value, { timeout: 5000 }); await here.blur(); }
  };
  const form = { first_name: 'Test', last_name: 'Guest', address_1: 'Test street 1', state: region, city: town, phone: '0240000000' };
  for (const [name, value] of Object.entries(form)) await fill(name, value).catch((e) => say('checkout', `${name}: ${words(e.message).slice(0, 120)}`));
  await page.locator('#billing_email, #email').first().fill('test@example.com', { timeout: 5000 }).catch(() => {});
  await page.waitForTimeout(7000);
  const delivery = await page.$$eval('#shipping_method li, .woocommerce-shipping-totals td, .wc-block-components-shipping-rates-control__package label', (all) => [...new Set(all.filter((e) => e.offsetParent).map((e) => e.innerText.replace(/\s+/g, ' ').trim()))]);
  say('checkout', `delivery to ${town}: ${delivery.join(' | ') || 'nothing is offered'}`);
  const pay = await page.$$eval('.wc_payment_methods > li, .wc-block-components-radio-control-accordion-option', (all) => all.map((e) => (e.querySelector('label') ? e.querySelector('label').innerText : e.innerText).replace(/\s+/g, ' ').trim()));
  say('checkout', `ways to pay: ${pay.join(' | ') || 'none'}`);
  if (!pay.filter((p) => !/no available payment/i.test(p)).length) wrong('checkout', 'no way to pay');
  say('checkout', await totals() || 'no totals found');
  const atTheCheckout = [await shown(), await counted('checkout')];
  say('total', `basket page ${inTheBasket[0]}, checkout ${atTheCheckout[0]}, the shop's own count ${inTheBasket[1]} and ${atTheCheckout[1]}`);
  if (new Set([...inTheBasket, ...atTheCheckout].filter(Boolean)).size > 1) wrong('total', 'the basket page, the checkout and the shop do not name the same sum');
  for (const m of await messages()) say('checkout', `the shop says "${m.text}"`);
  // The customer changes the place at the checkout and changes it back: the sums must be the first ones again.
  if (option('move', '')) {
    const delivered = () => page.$$eval('#shipping_method li, .woocommerce-shipping-totals td, .shipping_total, tr.shipping, .wc-block-components-totals-shipping', (all) => [...new Set(all.filter((e) => e.offsetParent).map((e) => e.innerText.replace(/\s+/g, ' ').trim()))].join(' | '));
    const before = [await shown(), await counted('move')];
    for (const [to, city] of [[option('move'), option('move-town', 'Kumasi')], [region, town]]) {
      await fill('state', to).catch((e) => wrong('move', words(e.message).slice(0, 120)));
      await fill('city', city).catch(() => {});
      await page.waitForTimeout(9000);
      say('move', `${to}: the checkout shows ${await shown()}; delivery: ${(await delivered()).slice(0, 260) || 'not shown'}`);
      for (const m of await messages()) say('move', `the shop says "${m.text}"`);
      await counted('move');
    }
    await picture('6_moved_back');
    const back = [await shown(), await counted('move')];
    await go(`${shop}cart/`, 'basket');
    say('basket', `after the move: ${await totals()}`);
    await picture('7_basket_after_the_move');
    const all = [...before, ...back, await shown(), await counted('basket')];
    say('total', `before the move ${before.join(' and ')}, moved back ${back.join(' and ')}, basket page ${all[4]} and ${all[5]}`);
    if (new Set(all.filter(Boolean)).size > 1) wrong('total', 'the place was changed and changed back, and the sums are not the first ones');
    await go(`${shop}checkout/`, 'checkout');
  }
  say('checkout', `"Place order" is ${await page.locator('#place_order:visible, .wc-block-components-checkout-place-order-button').count() ? 'there' : 'NOT there'}; it was not pressed`);
  await page.locator('#payment, .wp-block-woocommerce-checkout-payment-block').first().scrollIntoViewIfNeeded().catch(() => {});
  await picture('5_checkout');
  if (out) await page.screenshot({ path: path.join(out, `${desk ? 'desk' : 'phone'}_5_checkout_whole.png`), fullPage: true });
}

main().catch((e) => wrong('walk', words(e.message).slice(0, 300))).finally(() => {
  console.log(problems.length ? `\n${problems.length} not right:\n- ${problems.join('\n- ')}` : option('closed', '') ? '\nThe product is sold out, and its page says so.' : '\nA customer reaches "Place order".');
  process.exit(problems.length ? 1 : 0);
});
