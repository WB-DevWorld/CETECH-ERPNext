// The owner's test A, "Demand", as far as today's pages lead. See README.md.
//
//   WALK_SET=<n> WALK_ADDRESS=<address of the bench container> WALK_OUT=<private folder> node a_demand.js
//
// Sales staff write down a customer's request for goods we do not have, from the first page of Orders and
// Shops, and a second customer's request for the same goods; the buyer finds them on their own first page,
// reaches the Material Request with one press, passes it to buying, and goes back to the request and to
// the first page by the page's own "Return to" buttons, never by the browser's.
//
// The goods are one version of a made-up toothbrush of set <n> (`toothbrush.py --again <n>`), which has
// no stock and is on no order. The presses are real: every run leaves two Customer Requests named
// "QA walk A <month day time>" and a submitted Material Request with their goods.
//
// Not walked here yet: a product that is new to us (a request without an Item), a reorder signal beside
// the two requests, the Purchase Order, the goods coming in, the note under the bell that the request's
// page promises to sales staff, and telling the customer.
const { Staff } = require('./staff');
const { Lines, TOLD, addressOf, between } = require('./checks');

const SET = (process.env.WALK_SET || '').trim();
const ITEM = process.env.WALK_ITEM || `J-TB${SET}-SEN-BLUE`;
const STORE = process.env.WALK_STORE || 'Stores - CETECH';
const now = new Date();
const two = (n) => String(n).padStart(2, '0');
const STAMP = `${two(now.getUTCMonth() + 1)}${two(now.getUTCDate())}${two(now.getUTCHours())}${two(now.getUTCMinutes())}${two(now.getUTCSeconds())}`;
const FIRST = `QA walk A ${STAMP}`;
const SECOND = `QA walk A ${STAMP} second`;
const OFFER = /A customer asks for something we do not have/i;
const REQUEST = /\/store-home\/request\/(ASK-[\w-]+)$/;
const NEXT = /paragraph: What (happens|you do) next/;
const FORM_BOX = /region "Where this form stands on the way"/;

// One request, written as a person writes it: who, a phone number, the Item, their words, the shop or
// store, Save. Returns what the page showed right after Save.
async function writeDown(lines, sales, customer, readStock) {
  lines.step(await sales.press(OFFER, { kind: 'button' }));
  await sales.waitFor(/Write down who asked/i, { kind: 'text', ms: 8000 });
  lines.step(await sales.type("Customer's Name", customer));
  lines.step(await sales.type('Phone', '0200000000'));
  lines.step(await sales.type('Item', ITEM));
  await sales.waitFor(ITEM, { kind: 'option', ms: 5000 });
  lines.step(await sales.press(ITEM, { kind: 'option' }));
  lines.step(await sales.type('What the Customer Asked For', `${customer}: a request made up by a walk`));
  lines.step(await sales.type('Shop or Store', STORE));
  await sales.waitFor(STORE, { kind: 'option', ms: 5000 });
  lines.step(await sales.press(STORE, { kind: 'option' }));
  await sales.waitFor(/free to sell|waits for it/i, { kind: 'text', ms: 5000 });
  if (readStock) await readStock(await sales.look('before-save', { full: true }));
  const saved = lines.step(await sales.press('Save', { kind: 'button', exact: true }));
  await sales.waitFor(/Who has it now|What happens next|What you do next/i, { kind: 'text', ms: 10000 });
  return saved;
}

const materialRequest = (text) => ((text || '').match(/MAT-MR-[\d-]+/) || [''])[0];

(async () => {
  const lines = new Lines("A. Demand: a customer's request from the first page of sales staff, the buyer's first page, the Material Request in one press, and back without the browser's history");
  if (!SET && !process.env.WALK_ITEM) {
    lines.check(false, 'The walk has goods of its own to ask for', 'WALK_SET is not given. Make a set with toothbrush.py --again <n> and give its number, or name an Item without stock in WALK_ITEM.');
    lines.end();
    return;
  }
  const staffs = [];
  let last = null;
  try {
    // ---- Sales staff: the first page, the form, and the request's own page.
    const sales = await Staff.open('sales', { name: 'a_sales_1280', height: 1000 });
    staffs.push(sales);
    const home = lines.step(await sales.signIn());
    last = home;
    lines.check(/store-home/.test(addressOf(home)) && (await sales.sees(OFFER, { kind: 'button' })), 'The first page of sales staff offers it in its own words: a customer asks for something we do not have', `${addressOf(home)} · ${home.headings.slice(0, 2).join(' | ')}`, home);
    let said = '';
    const before = sales.presses;
    const saved = await writeDown(lines, sales, FIRST, async (entry) => {
      said = `${await sales.read(/free to sell/i)} ${await sales.read(/waits for it/i)}`.trim();
      lines.check(sales.presses - before >= 1 && (await sales.sees(/^Return to Orders and Shops$/i, { kind: 'button' })) && (await sales.sees(/Write down who asked/i, { kind: 'text' })), 'The form says what to write down, and keeps one visible way back to the first page', (await sales.read(/Write down who asked/i)) || entry.buttons_in_view.join(' | '), entry);
      lines.check(/free to sell/i.test(said), 'Once the goods and the shop are chosen, the form says whether any is free to sell and whether somebody else waits', said || 'nothing about stock on the form', entry);
    });
    last = saved;
    const page = await sales.look('the-request', { full: true });
    last = page;
    const mine = (addressOf(page).match(REQUEST) || [])[1] || '';
    lines.check(Boolean(mine) && (await sales.sees(FIRST, { kind: 'text' })), "Saving leads to the request's own page, which names the goods and the customer", `${addressOf(page)} · ${page.headings.slice(0, 2).join(' | ')}`, page);
    const next = await between(sales, NEXT, /heading "(Ordered|What happened)"/);
    lines.check(/Who has it now/i.test(next), 'The page says what happens next and who has it now', next.slice(0, 420) || 'no such part on the page', page);
    const told = next.match(TOLD);
    lines.check(Boolean(next) && !told, 'Nothing there says that somebody was told', told ? `"${told[0]}"` : next ? 'no such words' : 'nothing to read', page);
    const noise = (saved.says || []).filter((one) => /price list|rates have been updated|buying price/i.test(one));
    lines.check(!noise.length, 'Saving tells sales staff about the request, and nothing about price lists', noise.length ? noise.join(' | ') : (saved.says || []).join(' | ') || 'no message', saved);
    const firstMr = materialRequest(next);
    lines.check(Boolean(firstMr), 'The goods are on a Material Request at once, and the page names it', firstMr || next.slice(0, 200), page);
    const goods = ((page.headings || [])[0] || '').replace(/^\d+(\.\d+)? × /, '');

    // Back to where the request is listed, and to it again, by the page's own buttons.
    const wayBack = await sales.find(/Return to /i, { kind: 'button' });
    const place = wayBack ? (await wayBack.locator.innerText()).replace(/\s+/g, ' ').replace(/^.*Return to /i, '').trim() : '';
    const backHome = lines.step(await sales.press(/Return to /i, { kind: 'button' }));
    last = backHome;
    await sales.waitFor(/Return to Orders and Shops/i, { ms: 8000 });
    const listed = await sales.look('listed', { full: true });
    const rowWords = goods ? new RegExp(goods.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i') : /QA walk A/;
    lines.check(Boolean(place) && sales.moves === 0 && !REQUEST.test(addressOf(listed)) && (await sales.sees(place, { kind: 'text' })) && (await sales.sees(rowWords, { kind: 'button' })), `The request's page has one way back, "Return to ${place || '?'}", and it leads to that list with the request in it`, `${addressOf(listed)} · ${listed.headings.join(' | ')}`, listed);

    const again = lines.step(await sales.press(rowWords, { kind: 'button' }));
    await sales.waitFor(/What (happens|you do) next/i, { kind: 'text', ms: 8000 });
    const reopened = await sales.look('the-request-again');
    lines.check(!again.missing && (addressOf(reopened).match(REQUEST) || [])[1] === mine, 'From that list one press opens the request again', addressOf(reopened), reopened);
    lines.step(await sales.press(/Return to /i, { kind: 'button' }));
    const toWork = lines.step(await sales.press(/Return to Orders and Shops/i));
    last = toWork;
    await sales.waitFor(OFFER, { kind: 'button', ms: 8000 });
    const atWork = await sales.look('my-work-again');
    lines.check(sales.moves === 0 && /store-home$/.test(addressOf(atWork)) && (await sales.sees(OFFER, { kind: 'button' })), 'The list has its own way back to the first page', `${addressOf(atWork)} · ${atWork.headings.slice(0, 2).join(' | ')}`, atWork);

    // A second customer asks for the same goods.
    let saidSecond = '';
    const savedSecond = await writeDown(lines, sales, SECOND, async () => {
      saidSecond = `${await sales.read(/free to sell/i)} ${await sales.read(/waits for it|wait for it|already asked/i)}`.trim();
    });
    last = savedSecond;
    const pageSecond = await sales.look('the-second-request', { full: true });
    lines.note(`Before the second request was saved the form said: ${saidSecond || 'nothing about the first customer'}`, pageSecond);
    const nextSecond = await between(sales, NEXT, /heading "(Ordered|What happened)"/);
    const secondMr = materialRequest(nextSecond);
    lines.check(Boolean(firstMr) && firstMr === secondMr, "A second customer's request for the same goods joins the same draft Material Request: the shortage is asked for once", `first: ${firstMr || 'none named'}; second: ${secondMr || 'none named'}`, pageSecond);

    // ---- The buyer: their own first page, one press to the Material Request, and the way back.
    const buyer = await Staff.open('buyer', { name: 'a_buyer_1280', height: 1000 });
    staffs.push(buyer);
    const buyerHome = lines.step(await buyer.signIn());
    last = buyerHome;
    const rowOfMr = new RegExp(`Material Request ${firstMr || 'MAT-MR'}`, 'i');
    const row = await buyer.find(rowOfMr, { kind: 'button' });
    const rowSays = row ? (await row.locator.innerText()).replace(/\s+/g, ' ').trim() : '';
    lines.check(Boolean(row) && /store-home/.test(addressOf(buyerHome)), 'The buyer finds it on their own first page, named by its Material Request and its goods', rowSays || buyerHome.headings.join(' | '), buyerHome);
    // Goods an earlier run left on the same draft are counted with them, so the goods of this run are read.
    lines.check(/for \d+ customers/i.test(rowSays) && new RegExp(`2 × [^,·]*${SET}\\b`).test(rowSays), 'The row counts both customers who wait', rowSays || 'no such row', buyerHome);
    const pressesBefore = buyer.presses;
    lines.step(await buyer.press(rowOfMr, { kind: 'button' }));
    await buyer.waitFor(/What to do here/i, { kind: 'text', ms: 10000 });
    const form = await buyer.look('material-request', { full: true });
    last = form;
    const box = (await between(buyer, FORM_BOX, null)).slice(0, 900);
    lines.check(buyer.presses - pressesBefore === 1 && new RegExp(`/material-request/${firstMr}$`).test(addressOf(form)), 'One press leads from the first page to the Material Request itself', addressOf(form), form);
    lines.check(box.includes(FIRST) && box.includes(SECOND), 'The form says for which customers these goods are', box.slice(0, 420) || 'no such box on the form', form);
    lines.check((await buyer.sees('Pass it to buying', { kind: 'button', exact: true })) && (await buyer.sees(/^Return to /i, { kind: 'button' })), 'The form names its one next press and a way back that says where it leads', (box.match(/What to do here.*$/) || [box])[0].slice(0, 300), form);
    const passed = lines.step(await buyer.press('Pass it to buying', { kind: 'button', exact: true }));
    last = passed;
    // It asks once before the form is locked, in the page's own words: which form, and that it can only be cancelled.
    const erpnextsOwn = await buyer.sees(/Permanently Submit/i, { kind: 'text' });
    const asks = await buyer.sees(/^Pass it to buying\?/i, { kind: 'text' });
    lines.check(!erpnextsOwn, 'Pass it to buying asks at most once, and in the words of the page', erpnextsOwn ? "ERPNext's own question: Permanently Submit" : await buyer.read(/^Pass it to buying\?/i), passed);
    if (asks || erpnextsOwn) lines.step(await buyer.press('Yes', { kind: 'button', exact: true }));
    await buyer.waitFor(/Order these goods|with buying/i, { kind: 'text', ms: 10000 });
    const after = await buyer.look('passed-to-buying', { full: true });
    last = after;
    const boxAfter = (await between(buyer, FORM_BOX, null)).slice(0, 900);
    const whatNow = (boxAfter.match(/What to do here.*$/) || [''])[0];
    lines.check(/with buying|Purchase Order/i.test(whatNow) && !TOLD.test(whatNow), 'After it the form says where the goods stand now and what comes next, and not that somebody was told', whatNow.slice(0, 380) || boxAfter.slice(0, 300) || 'the form says nothing new', after);

    // To one customer's request by its line in the form's box, and back by the pages' own buttons.
    const toRequest = lines.step(await buyer.press(FIRST, { kind: 'link' }));
    last = toRequest;
    await buyer.waitFor(/What (happens|you do) next/i, { kind: 'text', ms: 10000 });
    const request = await buyer.look('at-the-request', { full: true });
    lines.check(buyer.moves === 0 && (addressOf(request).match(REQUEST) || [])[1] === mine, "The customer's line on the form leads to that request's own page with one press", `${addressOf(request)} · ${request.headings.slice(0, 2).join(' | ')}`, request);
    lines.check(request.headings.includes((request.title || '').trim()) && !/Material Request|Purchase Request/i.test(request.title || ''), "The browser's tab names the request, not the form that was left", request.title || 'no title', request);
    const nextForBuyer = await between(buyer, NEXT, /heading "(Ordered|What happened)"/);
    lines.check(/Purchase Order/i.test(nextForBuyer), 'The request tells the buyer what they do next', nextForBuyer.slice(0, 380) || 'no such part on the page', request);
    lines.note(`After the buyer passed it on, "What happened" on the request says: ${(await between(buyer, /heading "What happened"/, /region "Other things you can do"|- contentinfo/)).slice(0, 420)}`, request);
    const buyerWay = await buyer.find(/Return to /i, { kind: 'button' });
    const buyerPlace = buyerWay ? (await buyerWay.locator.innerText()).replace(/\s+/g, ' ').replace(/^.*Return to /i, '').trim() : '';
    lines.step(await buyer.press(/Return to /i, { kind: 'button' }));
    await buyer.waitFor(/Return to Orders and Shops/i, { ms: 8000 });
    const buyerBack = await buyer.look('the-list', { full: true });
    last = buyerBack;
    lines.check(Boolean(buyerPlace) && buyer.moves === 0 && /store-home\/requests\/\w+$/.test(addressOf(buyerBack)) && (await buyer.sees(buyerPlace, { kind: 'text' })) && (await buyer.sees(new RegExp(firstMr), { kind: 'button' })), `From the request, "Return to ${buyerPlace || '?'}" leads to that list, with these goods in it`, `${addressOf(buyerBack)} · ${buyerBack.headings.join(' | ')}`, buyerBack);

    // A row of the list is the next task: a new Purchase Order. Then back to the Material Request and out
    // of it, by the forms' own buttons.
    lines.step(await buyer.press(new RegExp(firstMr), { kind: 'button' }));
    await buyer.waitFor(/What to do here/i, { kind: 'text', ms: 10000 });
    const task = await buyer.look('the-next-task', { full: true });
    last = task;
    const unsaved = await buyer.read(/Nothing is ordered/i);
    lines.check(/\/purchase-order\/new-/.test(addressOf(task)) && (await buyer.sees(FIRST, { kind: 'link' })) && Boolean(unsaved), 'A row of that list opens the next task with one press: a new Purchase Order that names the customers who wait and says that nothing is ordered yet', `${addressOf(task)} · ${unsaved || 'nothing about being ordered'}`, task);
    const toForm = lines.step(await buyer.press(/Back to Material Request/i, { kind: 'button' }));
    last = toForm;
    await buyer.waitFor(/Order these goods|What to do here/i, { kind: 'text', ms: 10000 });
    const formAgain = await buyer.look('material-request-again', { full: true });
    lines.check(!toForm.missing && buyer.moves === 0 && new RegExp(`/material-request/${firstMr}$`).test(addressOf(formAgain)), 'From the new Purchase Order, "Back to Material Request" leads to it, and nothing was saved on the way', `${addressOf(formAgain)} · ${(formAgain.says || []).join(' | ') || 'no message'}`, formAgain);
    const formWay = await buyer.find(/^Return to /i, { kind: 'button' });
    const formPlace = formWay ? (await formWay.locator.innerText()).replace(/\s+/g, ' ').replace(/^.*Return to /i, '').trim() : '';
    lines.step(await buyer.press(/^Return to /i, { kind: 'button' }));
    await buyer.settle(1200);
    const left = await buyer.look('left-the-form', { full: true });
    last = left;
    lines.check(Boolean(formPlace) && buyer.moves === 0 && !/material-request/.test(addressOf(left)) && (await buyer.sees(formPlace.replace(/^the request of /i, ''), { kind: 'text' })), `The Material Request's own "Return to ${formPlace || '?'}" leads there, without the browser's history`, `${addressOf(left)} · ${left.headings.slice(0, 3).join(' | ')}`, left);
    if (!/store-home$/.test(addressOf(await buyer.look('where')))) lines.step(await buyer.press(/Return to Orders and Shops/i));
    await buyer.waitFor(OFFER, { kind: 'button', ms: 8000 });
    const buyerWork = await buyer.look('my-work-again');
    last = buyerWork;
    lines.check(buyer.moves === 0 && /store-home$/.test(addressOf(buyerWork)), "And one press returns to the buyer's first page", `${addressOf(buyerWork)} · ${buyerWork.headings.slice(0, 3).join(' | ')}`, buyerWork);
  } catch (error) {
    lines.check(false, 'The walk came to its end', String(error).split('\n')[0], last);
  } finally {
    for (const staff of staffs) await staff.close();
    lines.end(staffs);
  }
})();
