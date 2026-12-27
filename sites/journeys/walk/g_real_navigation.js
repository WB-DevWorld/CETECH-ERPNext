// The owner's test G, "Real navigation", as far as it can be walked today. See README.md.
//
//   WALK_ADDRESS=<address of the bench container> WALK_OUT=<private folder> node g_real_navigation.js
//
// Starts from My Work, from filtered results, from the bell and from a direct link; uses the browser's
// Back and Forward, signs in again after the session is gone, changes to a login that may not see the
// product, opens the page at the width of a phone, and goes to the full form and back. It changes no
// record: it only opens and looks, at the product of the first row of My Work that stands at one of
// the four numbered steps. A row says where it leads ("Step 3 of 4 · Prepare a shop and market"), and
// the walk holds the page to that: the step it opens at and the browser's address
// (/desk/pim-home/product/<name>/step-3; "Review and publish" is .../review).
//
// Not walked here yet: the keyboard of a real phone, and a notification that leads to its task (there was
// none to press on 26 Dec 2026).
const { Staff } = require('./staff');
const { Lines, WORDS, REVIEW, placeNow, addressOf } = require('./checks');

const SYSTEM_WORDS = /doctype|DocType|role permission|Traceback|frappe\.|resource you are looking for/;

(async () => {
  const lines = new Lines('G. Real navigation: My Work, filtered results, the bell, a direct link, Back and Forward, signing in again, another role, a phone, the full form');
  const editor = await Staff.open('editor', { name: 'g_editor_1280' });
  const staffs = [editor];
  try {
    lines.step(await editor.signIn());

    // From My Work: one selection opens the identified task. The row names the step it leads to.
    const rows = editor.page.getByRole('link').filter({ hasText: /Step \d of \d/ });
    const rowWords = (await rows.first().innerText().catch(() => '')).split('\n').map((one) => one.trim()).filter(Boolean);
    const first = rowWords[0] || '';
    if (!first) throw new Error('My Work has no row that stands at a numbered step.');
    const promised = Number((rowWords.join(' ').match(/Step (\d) of \d/) || [])[1]) || 0;
    const before = editor.presses;
    const opened = lines.step(await editor.press(first, { kind: 'link' }));
    await editor.waitFor(WORDS.place, { kind: 'text' });
    lines.check(editor.presses - before === 1 && (await editor.sees(first, { kind: 'text' })), 'From My Work one selection opens the product of that row, and the page names it', opened.headings.slice(0, 2).join(' | '), opened);
    const placeAtFirst = await placeNow(editor);
    const arrived = await editor.look('arrived');
    lines.check(placeAtFirst === promised, `The row said Step ${promised} of 4, and the page opens at that step`, await editor.read(WORDS.place), arrived);
    lines.check(WORDS.address(promised).test(addressOf(arrived)), "The browser's address names that step", addressOf(arrived), arrived);
    const wayOn = await editor.find(WORDS.onward, { kind: 'button' });
    lines.check(Boolean(wayOn), 'The page offers one way on, named by where it leads or by what pressing it does', wayOn ? (await wayOn.locator.innerText()).replace(/\s+/g, ' ').trim() : arrived.buttons_in_view.slice(-4).join(' | '), arrived);
    if (promised === 3) lines.check((await editor.sees(WORDS.shopQuestion, { kind: 'text' })) || (await editor.sees(WORDS.shopChosen, { kind: 'button' })), 'Step 3 asks which shop is being prepared, or names the one chosen before', arrived.headings.join(' | '), arrived);
    const address = arrived.address;

    // A row that leads to "Review and publish", when My Work has one. Opened and looked at, nothing pressed there.
    lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    const reviewRows = editor.page.getByRole('link').filter({ hasText: /Review and publish/ });
    const reviewName = ((await reviewRows.first().innerText().catch(() => '')).split('\n')[0] || '').trim();
    if (reviewName) {
      const review = lines.step(await editor.press(reviewName, { kind: 'link' }));
      await editor.waitFor(WORDS.place, { kind: 'text', ms: 6000 });
      const atReview = await editor.look('review');
      lines.check((await placeNow(editor)) === REVIEW && WORDS.address(REVIEW).test(addressOf(atReview)), 'A row that says Review and publish opens Review and publish, and the address ends in /review', `${await editor.read(WORDS.place)} ${addressOf(atReview)}`, atReview);
      lines.check(await editor.sees(WORDS.backAStep, { kind: 'button' }), 'From Review and publish one visible Back action leads to the step before', review.buttons_in_view.slice(-5).join(' | '), atReview);
      lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    } else {
      lines.note('My Work has no row that leads to Review and publish, so that row was not walked.');
    }
    lines.step(await editor.press(first, { kind: 'link' }));
    await editor.waitFor(WORDS.place, { kind: 'text' });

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
    // The page answers while a person types: a heading that repeats the words, and the product among the
    // rows under it. (The first version of this line looked whether My Work's own groups were gone. They
    // stay further down the page, so it failed on a page that had found the product: wrong for the wrong reason.)
    const found = await editor.waitFor(new RegExp(`Products that match .${words}.`, 'i'), { kind: 'text', ms: 5000 });
    const results = await editor.look('results-while-typing');
    lines.check(found && (await editor.sees(first, { kind: 'link' })), 'Typing in the search of My Work finds the product without a further key', found ? results.headings.slice(0, 3).join(' | ') : 'no results under the search until Enter was pressed', results);
    if (!found) lines.step(await editor.key('Enter'));
    const fromList = lines.step(await editor.press(first, { kind: 'link' }));
    await editor.waitFor(WORDS.place, { kind: 'text' });
    const label = await editor.find(WORDS.toQueue, { kind: 'button' });
    const says = label ? (await label.locator.innerText()).trim() : '';
    const returned = lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    const kept = await editor.page.getByRole('searchbox').first().inputValue().catch(() => '');
    lines.check(kept === words, 'The return from a product opened in filtered results restores the search', `the search box holds "${kept}"`, returned);
    lines.check(!/My Work/.test(says) || /pim-home\/?$/.test(returned.address.split('?')[0]), 'The return control names the place it leads to', `it says "${says}" and led to ${returned.address.includes('products') ? 'the list of products' : returned.address}`, fromList);

    // A group of My Work that shows only its first rows: every one of them is one press away, on a page of
    // its own, and a product opened there leads back to that list by its name. ("Sent back to you 12" showed
    // six, and led to the list of all products for the others.)
    const seeAll = editor.page.getByRole('button', { name: /^See all \d+$/ }).first();
    const many = Number(((await seeAll.innerText().catch(() => '')).match(/\d+/) || [])[0] || 0);
    if (many) {
      const whole = lines.step(await editor.press(`See all ${many}`, { kind: 'button', exact: true }));
      await editor.waitFor(/Return to My Work/, { kind: 'button', ms: 6000 });
      const rows = editor.page.getByRole('link').filter({ hasText: /Step \d of 4|Review and publish/ });
      const shown = await rows.count();
      const named = whole.headings.map((one) => one.replace(/\s*\d+$/, '').trim()).find((one) => one && !/^Products$/.test(one)) || '';
      lines.check(shown === Math.min(many, 24) && /waiting\/\w+$/.test(addressOf(whole)), 'See all opens every row of that group at an address of its own', `${shown} rows of ${many} under "${named}" ${addressOf(whole)}`, whole);
      const last = ((await rows.nth(shown - 1).innerText()).split('\n').find((line) => line.trim()) || '').trim();
      await rows.nth(shown - 1).click();
      await editor.waitFor(WORDS.place, { kind: 'text', ms: 8000 });
      const opened = await editor.look('from-the-whole-list');
      lines.check(await editor.sees(`Return to “${named}”`, { kind: 'button' }), 'The last of them opens, and its way out names that list', `${last}: ${opened.buttons_in_view.slice(0, 6).join(' | ')}`, opened);
      const again = lines.step(await editor.press(`Return to “${named}”`, { kind: 'button' }));
      await editor.waitFor(/Return to My Work/, { kind: 'button', ms: 6000 });
      lines.check(addressOf(again) === addressOf(whole) && (await editor.sees(last, { kind: 'link' })), 'The way out leads to that list, with the product in sight', addressOf(again), again);
      lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    } else {
      lines.note('No group of My Work holds more than it shows, so the whole list was not walked.');
    }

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
    lines.check((await direct.sees(first, { kind: 'text' })) && (await placeNow(direct)) === placeAtFirst, 'A direct link opens the product at the step its address names', `${linked.headings.slice(0, 2).join(' | ')} ${await direct.read(WORDS.place)}`, linked);
    // The same product at another step, by its address alone: a step that lies before is looked at, not changed.
    const other = placeAtFirst > 1 ? placeAtFirst - 1 : 2;
    const elsewhere = lines.step(await direct.link(address.split('?')[0].replace(/\/step-\d.*$/, `/step-${other}`)));
    await direct.waitFor(WORDS.place, { kind: 'text' });
    lines.check((await placeNow(direct)) === other && (await direct.sees(first, { kind: 'text' })), `A direct link to step-${other} of the same product opens Step ${other}`, `${await direct.read(WORDS.place)} ${addressOf(elsewhere)}`, elsewhere);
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
    // A name that is there for a screen reader and squeezed to a dot for the eye is not a name a person
    // can read: each word has to stand in a box of its own size, and so has everything around it up to
    // the button. (The first version of this line read the words alone and was right for the wrong reason.)
    // The marks stand in one row there, and one press names them all.
    if (await phone.sees('Show all steps by name', { kind: 'button' })) lines.step(await phone.press('Show all steps by name', { kind: 'button' }));
    const stepsAt390 = await phone.page
      .getByRole('button', { name: WORDS.stepButton('\\d') })
      .or(phone.page.getByRole('button', { name: WORDS.reviewButton }))
      .evaluateAll((buttons) =>
        buttons
          .filter((button) => button.closest('nav'))
          .map((button) => {
            const inSight = (el) => {
              for (let at = el; at && at !== button.parentElement; at = at.parentElement) {
                const box = at.getBoundingClientRect();
                const style = getComputedStyle(at);
                if (box.width <= 2 || box.height <= 2 || style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity) < 0.05) return false;
              }
              return true;
            };
            const read = [...button.querySelectorAll('*')]
              .filter((el) => [...el.childNodes].some((node) => node.nodeType === 3 && /[a-z]{4}/i.test(node.textContent)) && inSight(el))
              .map((el) => [...el.childNodes].filter((node) => node.nodeType === 3).map((node) => node.textContent).join(' ').replace(/\s+/g, ' ').trim());
            return read.join(' ');
          })
      )
      .catch(() => []);
    const namedAt390 = stepsAt390.filter((one) => /[a-z]{4}/i.test(one)).length;
    lines.check(stepsAt390.length > 1 && namedAt390 === stepsAt390.length, 'At 390 wide every step can be read by its name, not only the current one, at the latest after one press', `${namedAt390} of ${stepsAt390.length} show a name: ${stepsAt390.map((one) => one || '(a mark without a name)').join(' | ')}`, small);
    const bottom = lines.step(await phone.scroll('bottom'));
    lines.check(await phone.sees(WORDS.onward, { kind: 'button' }), 'At 390 wide the way on is reached by scrolling down, without scrolling sideways', bottom.buttons_in_view.slice(-4).join(' | '), bottom);
  } catch (error) {
    lines.check(false, 'The walk came to its end', String(error).split('\n')[0], await editor.look('stopped').catch(() => null));
  } finally {
    for (const staff of staffs) await staff.close();
    lines.end(staffs);
  }
})();
