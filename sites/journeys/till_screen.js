// One sale at the real till screen, in a browser, by the practice system's cashier. See README.md.
//
//   node till_screen.js <address of the bench container>
//
// It fails when the total is not the shelf price or the sale does not go through. The server's side of the
// till is in journeys.py; some faults show only here, because the screen chooses the tax itself.
const { chromium } = require('playwright');

const HOST = 'journeys.localhost';
const SITE = `http://${HOST}:8000`;
const BULB = 'J00000000002';
const PRICE = '25.00';

async function sell(page) {
  await page.goto(`${SITE}/login`);
  await page.fill('#login_email', 'cashier@journeys.test');
  await page.fill('#login_password', 'journeys-0001');
  await Promise.all([page.waitForURL((url) => !url.pathname.startsWith('/login')), page.press('#login_password', 'Enter')]);

  await page.goto(`${SITE}/desk/point-of-sale`);
  await page.waitForSelector('.items-container .item-wrapper', { timeout: 30000 });
  const customer = page.locator('.customer-section input').first();
  await customer.click();
  await customer.fill('Walk in');
  await page.waitForTimeout(1500);
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Enter');
  await page.waitForTimeout(1500);

  await page.locator('.search-field input').first().fill(BULB);
  await page.waitForTimeout(3000);
  // A scanner's quick typing puts the goods in the cart by itself. Typed by hand, they are only found.
  if (!(await page.locator('.cart-item-wrapper').count())) await page.locator('.items-container .item-wrapper').first().click();
  await page.waitForSelector('.cart-item-wrapper', { timeout: 10000 });
  await page.waitForTimeout(2000);
  const total = await page.locator('.grand-total-container').innerText();
  if (!total.includes(PRICE)) throw new Error(`the bulb costs ${PRICE} on the shelf, the till says ${total.replace(/\s+/g, ' ')}`);

  await page.locator('.checkout-btn:visible').first().click();
  await page.locator('.mode-of-payment').first().click();
  await page.waitForTimeout(800);
  await page.locator('.submit-order-btn').click();
  await page.locator('.modal.show button:visible', { hasText: 'Yes' }).first().click({ timeout: 15000 });
  await page.waitForSelector('.past-order-summary .abs-container', { timeout: 15000 });
  const summary = await page.locator('.past-order-summary').innerText();
  if (!/Paid/.test(summary)) throw new Error(`not paid: ${summary.replace(/\s+/g, ' ').slice(0, 300)}`);
  return (summary.match(/ACC-SINV-\S+/) || ['a sale'])[0];
}

(async () => {
  const address = process.argv[2];
  if (!address) throw new Error('Give the address of the bench container.');
  const browser = await chromium.launch({ args: [`--host-resolver-rules=MAP ${HOST} ${address}`, '--no-proxy-server'] });
  const page = await browser.newPage({ viewport: { width: 1300, height: 850 } });
  try {
    console.log(`ok    ${await sell(page)} sold at the till's screen for ${PRICE}`);
  } catch (error) {
    await page.screenshot({ path: '/tmp/till_screen.png' });
    console.log(`FAIL  ${error.message}\n      The screen as it was: /tmp/till_screen.png`);
    process.exitCode = 1;
  } finally {
    await browser.close();
  }
})();
