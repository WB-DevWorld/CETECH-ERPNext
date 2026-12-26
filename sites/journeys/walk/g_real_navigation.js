// The owner's test G, "Real navigation", as far as it can be walked today. See README.md.
//
//   WALK_ADDRESS=<address of the bench container> WALK_OUT=<private folder> node g_real_navigation.js
//
// Starts from My Work, from filtered results, from the bell and from a direct link; uses the browser's
// Back and Forward, signs in again after the session is gone, changes to a login that may not see the
// product, opens the page at the width of a phone, and goes to the full form and back. It changes no
// record: it only opens and looks, at the product of the first row of My Work.
//
// Not walked here yet: the keyboard of a real phone, and a notification that leads to its task (there was
// none to press on 26 Dec 2026).
const { Staff } = require('./staff');
const { Lines, WORDS, placeNow } = require('./checks');

const SYSTEM_WORDS = /doctype|DocType|role permission|Traceback|frappe\.|resource you are looking for/;

(async () => {
  const lines = new Lines('G. Real navigation: My Work, filtered results, the bell, a direct link, Back and Forward, signing in again, another role, a phone, the full form');
  const editor = await Staff.open('editor', { name: 'g_editor_1280' });
  const staffs = [editor];
  try {
    lines.step(await editor.signIn());

    // From My Work: one selection opens the identified task.
    const rows = editor.page.getByRole('link').filter({ hasText: /Draft|Sent back|left to do/ });
    const first = ((await rows.first().innerText().catch(() => '')).split('\n')[0] || '').trim();
    if (!first) throw new Error('My Work has no row to open.');
    const before = editor.presses;
    const opened = lines.step(await editor.press(first, { kind: 'link' }));
    await editor.waitFor(WORDS.place, { kind: 'text' });
    lines.check(editor.presses - before === 1 && (await editor.sees(first, { kind: 'text' })), 'From My Work one selection opens the product of that row, and the page names it', opened.headings.slice(0, 2).join(' | '), opened);
    lines.check(await editor.sees(WORDS.onward, { kind: 'button' }), 'The page offers one way on, named by where it leads', '', opened);
    const address = opened.address;
    const placeAtFirst = await placeNow(editor);

    // The browser's Back and Forward.
    const back = lines.step(await editor.back());
    lines.check(/pim-home\/?$/.test(back.address.split('?')[0]), "The browser's Back from the product returns to My Work", back.address, back);
    const forward = lines.step(await editor.forward());
    await editor.waitFor(WORDS.place, { kind: 'text', ms: 5000 });
    lines.check((await editor.sees(first, { kind: 'text' })) && (await placeNow(editor)) === placeAtFirst, "The browser's Forward shows the same product at the same step", await editor.read(WORDS.place), forward);

    // From filtered results, and back to them.
    lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    const words = first.split(' ').slice(0, 2).join(' ');
    const typed = lines.step(await editor.type('Find a product by name, brand or code', words));
    lines.check(/pim_search|products/.test(typed.address) || !(await editor.sees(/Finish what you started/i, { kind: 'text' })), 'Typing in the search of My Work filters without a further key', 'the page did not change until Enter was pressed', typed);
    lines.step(await editor.key('Enter'));
    const fromList = lines.step(await editor.press(first, { kind: 'link' }));
    await editor.waitFor(WORDS.place, { kind: 'text' });
    const label = await editor.find(WORDS.toQueue, { kind: 'button' });
    const says = label ? (await label.locator.innerText()).trim() : '';
    const returned = lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    const kept = await editor.page.getByRole('searchbox').first().inputValue().catch(() => '');
    lines.check(kept === words, 'The return from a product opened in filtered results restores the search', `the search box holds "${kept}"`, returned);
    lines.check(!/My Work/.test(says) || /pim-home\/?$/.test(returned.address.split('?')[0]), 'The return control names the place it leads to', `it says "${says}" and led to ${returned.address.includes('products') ? 'the list of products' : returned.address}`, fromList);

    // The full form and back.
    lines.step(await editor.press(first, { kind: 'link' }));
    await editor.waitFor(WORDS.place, { kind: 'text' });
    lines.step(await editor.press('More', { kind: 'button', exact: true }));
    const full = lines.step(await editor.press(/full form/i, { kind: 'link' }));
    const wayBack = /Open the simple page|Back to the (simple|guided) page|Return to/i;
    lines.check(await editor.sees(wayBack), 'The full form offers a named way back to the guided page', full.buttons_in_view.slice(0, 12).join(' | '), full);
    const fromFull = lines.step(await editor.press(wayBack));
    await editor.waitFor(WORDS.place, { kind: 'text', ms: 5000 });
    lines.check((await editor.sees(first, { kind: 'text' })) && (await placeNow(editor)) === placeAtFirst, 'That way back shows the same product at the step it was left at', `${fromFull.headings.slice(0, 2).join(' | ')} ${await editor.read(WORDS.place)}`, fromFull);

    // A direct link with no history, then the session gone.
    const direct = await Staff.open('editor', { name: 'g_editor_direct' });
    staffs.push(direct);
    lines.step(await direct.signIn());
    const linked = lines.step(await direct.link(address));
    await direct.waitFor(WORDS.place, { kind: 'text' });
    lines.check(await direct.sees(first, { kind: 'text' }), 'A direct link opens the product', linked.headings.slice(0, 2).join(' | '), linked);
    const out = lines.step(await direct.press(WORDS.toQueue, { kind: 'button' }));
    lines.check(/pim-home\/?$/.test(out.address.split('?')[0]), 'With no history, the return control leads to My Work', out.address, out);
    await direct.signedOut();
    const asked = lines.step(await direct.link(address));
    const atSignIn = await direct.sees('Password', { kind: 'text' });
    lines.check(atSignIn, 'With the session gone, the link asks to sign in', asked.address, asked);
    if (atSignIn) {
      const inAgain = lines.step(await direct.signIn({ here: true }));
      await direct.waitFor(WORDS.place, { kind: 'text', ms: 6000 });
      lines.check(await direct.sees(first, { kind: 'text' }), 'After signing in again the person is at the product of the link', `${inAgain.address} ${inAgain.headings.slice(0, 2).join(' | ')}`, await direct.look('after-signing-in-again'));
    }

    // Another role, which may not see the product.
    const sales = await Staff.open('sales', { name: 'g_sales_1280' });
    staffs.push(sales);
    lines.step(await sales.signIn());
    const denied = lines.step(await sales.link(address));
    const text = (await sales.page.locator('body').innerText()).replace(/\s+/g, ' ');
    lines.check(!(await sales.sees(WORDS.onward, { kind: 'button' })), 'A login without the right sees no action of the product', '', denied);
    lines.check(!SYSTEM_WORDS.test(text), 'What a refused person reads has no system words', text.slice(0, 160), denied);
    lines.check(await sales.sees(/Back to|Return to|Go to (my|your) work|Home/i), 'A refused person is offered a way out', denied.buttons_in_view.join(' | ') || 'nothing but the box', denied);

    // The bell.
    const reviewer = await Staff.open('reviewer', { name: 'g_reviewer_1280' });
    staffs.push(reviewer);
    const home = lines.step(await reviewer.signIn());
    const waiting = home.headings.find((heading) => /Waiting for you/i.test(heading)) || '';
    const bell = lines.step(await reviewer.press('Notification', { kind: 'text', exact: true }));
    const none = await reviewer.sees(/No New Notifications/i, { kind: 'text' });
    if (waiting) lines.check(!none, 'Products wait to be checked, and the bell has a note for the person who checks', `My Work says "${waiting}", the bell says ${none ? '"No New Notifications"' : 'something'}`, bell);
    else lines.note('Nothing waits for the reviewer, so the bell could not be judged.', bell);

    // The width of a phone.
    const phone = await Staff.open('editor', { width: 390, height: 844, name: 'g_editor_390' });
    staffs.push(phone);
    lines.step(await phone.signIn());
    const small = lines.step(await phone.link(address));
    await phone.waitFor(WORDS.place, { kind: 'text' });
    lines.check(!small.wide_overflow, 'At 390 wide nothing is wider than the screen', '', small);
    lines.check(await phone.sees(first, { kind: 'text' }), 'At 390 wide the product is named on the first screen', small.headings.slice(0, 2).join(' | '), small);
    const others = await phone.page.getByRole('button', { name: WORDS.stepButton('\\d') }).allInnerTexts().catch(() => []);
    lines.check(others.filter((one) => /[a-z]{4}/i.test(one)).length > 1, 'At 390 wide every step can be read by its name, not only the current one', others.map((one) => one.replace(/\s+/g, ' ').trim()).join(' | '), small);
    const bottom = lines.step(await phone.scroll('bottom'));
    lines.check(await phone.sees(WORDS.onward, { kind: 'button' }), 'At 390 wide the way on is reached by scrolling down, without scrolling sideways', bottom.buttons_in_view.slice(-4).join(' | '), bottom);
  } catch (error) {
    lines.check(false, 'The walk came to its end', String(error).split('\n')[0], await editor.look('stopped').catch(() => null));
  } finally {
    for (const staff of staffs) await staff.close();
    lines.end(staffs);
  }
})();
