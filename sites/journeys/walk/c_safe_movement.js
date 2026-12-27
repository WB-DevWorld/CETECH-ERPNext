// The owner's test C, "Safe movement", as far as it can be walked today. See README.md.
//
//   WALK_ADDRESS=<address of the bench container> WALK_OUT=<private folder> node c_safe_movement.js
//
// An Editor adds a product by its name (a made-up one, new at every run), saves part of Step 1, leaves,
// comes back, moves 2 > 3 > 2 > 3, answers Step 3's first question (which shop), refreshes, uses the
// browser's Back and Forward, and looks whether looking alone changed anything. The page has four
// numbered steps and "Review and publish" after them, and the browser's address names the step
// (/desk/pim-home/product/<name>/step-3). With WALK_READY=<words of a draft whose general details are
// complete> the button that finishes the general details is pressed twice in a row, and the company SKU
// is read before and after a second look. WALK_SHOP=<words of a shop> chooses that shop at Step 3;
// without it, the first shop offered.
//
// Not walked here yet: two people at one box, a save the server refuses, a late answer of the AI after
// the shop was changed. They need a second browser, a server that can be made to refuse, and the AI on.
const { Staff } = require('./staff');
const { Lines, WORDS, placeNow, addressOf } = require('./checks');

(async () => {
  const lines = new Lines('C. Safe movement: part of the work saved, left, resumed, 2 > 3 > 2 > 3, refresh, Back');
  const size = (process.env.WALK_SIZE || '1280x900').split('x').map(Number);
  const editor = await Staff.open('editor', { width: size[0], height: size[1], name: `c_editor_${size[0]}` });
  const name = `QA walk C ${new Date().toISOString().slice(5, 19).replace(/[-:T]/g, '')}`;
  const said = 'QA walk. What the pack says, typed by the walk. Soft bristles, blue, pack of 6.';
  try {
    lines.step(await editor.signIn());

    // A product by its name only.
    lines.step(await editor.press('Add a product', { kind: 'button' }));
    lines.step(await editor.press(/Only its name/i, { kind: 'button' }));
    lines.step(await editor.type('What is it called?', name));
    // The kind of product: the one named in WALK_KIND, or the first one offered.
    const kinds = editor.page.getByRole('group', { name: /What kind of product/i }).getByRole('button');
    if ((await kinds.count()) > 1 || process.env.WALK_KIND) {
      const kind = process.env.WALK_KIND || (await kinds.first().innerText()).trim();
      lines.step(await editor.press(kind, { kind: 'button', exact: true }));
    }
    const made = lines.step(await editor.press(/Save and continue/i, { kind: 'button' }));
    const open = await editor.waitFor(WORDS.place, { kind: 'text', ms: 8000 });
    lines.check(open && (await editor.sees(name, { kind: 'text' })), 'After "Save and continue" the page of the new product is open and names it', made.headings.join(' | '), made);
    if (!open) throw new Error('The new product did not open, so the rest could not be walked.');
    lines.check((await placeNow(editor)) === 1, 'A new product opens at Step 1 of 4', await editor.read(WORDS.place), made);
    const opened = await editor.look('opened');
    lines.check(WORDS.address(1).test(addressOf(opened)), "The browser's address names the step: .../product/<name>/step-1", addressOf(opened), opened);

    // Part of step 1: the text of the pack, typed and saved, not checked.
    let waited = await editor.waitFor(/Type what the pack says|Write it yourself|Read the photos|Put together/i, { kind: 'button', ms: 6000 });
    lines.check(waited, 'Step 1 offers the text of the pack within six seconds of opening', waited ? '' : await editor.read(/Loading/), await editor.look('pack-text-offered'));
    if (!waited) {
      // What a person tries next: another step and back.
      lines.step(await editor.press(WORDS.stepButton(2), { kind: 'button' }));
      lines.step(await editor.press(WORDS.stepButton(1), { kind: 'button' }));
      waited = await editor.waitFor(/Type what the pack says|Write it yourself/i, { kind: 'button', ms: 6000 });
      lines.note(waited ? 'It came after another step was opened and step 1 again: two presses a person has to think of.' : 'It did not come after another step and back either.');
    }
    if (waited) {
      lines.step(await editor.press(/Type what the pack says|Write it yourself/i, { kind: 'button' }));
      lines.step(await editor.type('What the pack and papers say', said));
      const saved = lines.step(await editor.press('Save', { kind: 'button', exact: true }));
      lines.check(await editor.sees(said, { kind: 'text' }), 'The typed text stands on the page after Save', saved.says.join(' | '), saved);
      lines.check(await editor.sees(/Not checked yet|Nobody has checked/i, { kind: 'text' }), 'A text that nobody has checked says so in words', '', saved);
    }

    // Leave, and come back by the search.
    const left = lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    lines.check(/pim-home\/?$/.test(left.address.split('?')[0]), 'The return to the queue leads to My Work', left.address, left);
    lines.step(await editor.type('Find a product by name, brand or code', name, { enter: true }));
    const again = lines.step(await editor.press(name, { kind: 'link' }));
    lines.check(await editor.sees(name, { kind: 'text' }), 'Found by its name, one press opens the same product', again.headings.join(' | '), again);
    if (waited) {
      const there = await editor.waitFor(said, { kind: 'text', ms: 6000 });
      lines.check(there, 'Resumed: the text saved before leaving is on the page without another press', there ? '' : `the place of the text says: ${await editor.read(/Loading|There is no text/)}`, await editor.look('resumed'));
    }

    // 2 > 3 > 2 > 3 by what the page offers. Looking must not finish anything.
    const walk = [];
    for (const n of [2, 3]) {
      const entry = lines.step(await editor.press(WORDS.stepButton(n), { kind: 'button' }));
      await editor.waitFor(WORDS.place, { kind: 'text', ms: 4000 });
      walk.push([n, await placeNow(editor), await editor.look(`step-${n}`)]);
      if (entry.missing) lines.check(false, `The steps of the product offer Step ${n} by its number`, entry.how, entry);
    }
    lines.check(await editor.sees(WORDS.shopQuestion, { kind: 'text' }), 'Step 3 asks first which shop is being prepared', (walk[1][2].headings || []).join(' | '), walk[1][2]);
    const back = lines.step(await editor.press(WORDS.backAStep, { kind: 'button' }));
    walk.push([2, await placeNow(editor), await editor.look('back-to-2')]);
    lines.check(!back.missing, 'From Step 3, one visible Back action returns to the step before', back.how, back);
    const on = lines.step(await editor.press(WORDS.stepButton(3), { kind: 'button' }));
    await editor.waitFor(WORDS.place, { kind: 'text', ms: 4000 });
    walk.push([3, await placeNow(editor), await editor.look('on-to-3')]);
    lines.check(walk.every(([wanted, got]) => wanted === got), 'Moving 2 > 3 > 2 > 3 shows the step asked for each time', walk.map(([wanted, got]) => `${wanted}:${got}`).join(' '), on);
    lines.check(walk.every(([wanted, , entry]) => WORDS.address(wanted).test(addressOf(entry))), "The browser's address names the step each time", walk.map(([, , entry]) => addressOf(entry).split('/').slice(-1)[0]).join(' '), on);
    lines.check(await editor.sees(name, { kind: 'text' }), 'At Step 3 the screen still names the product without scrolling back', '', on);

    // Step 3's first question: one shop, then its market and language. Nothing is sold by answering.
    const shops = editor.page.getByRole('button', { name: WORDS.shopChoice });
    const offered = (await shops.allInnerTexts().catch(() => [])).map((one) => one.replace(/\s+/g, ' ').trim());
    lines.check(offered.length > 0, 'Step 3 offers each shop as a button named for it', offered.join(' | ') || 'no button that begins with "Prepare"', on);
    let withShop = '';
    if (offered.length) {
      const shop = process.env.WALK_SHOP ? new RegExp(process.env.WALK_SHOP, 'i') : offered[0];
      const chosen = lines.step(await editor.press(shop, { kind: 'button' }));
      // The page asks the server before it shows the shop as chosen; two seconds is what a person gives it.
      await editor.page.waitForTimeout(2000);
      const after = await editor.look('shop-chosen');
      withShop = addressOf(after);
      lines.check(!after.says.some((one) => /^Message|Not permitted|Error/i.test(one)), 'Choosing a shop is taken without a message box', after.says.join(' | '), after);
      lines.check((await editor.sees(WORDS.shopChosen, { kind: 'button' })) && (await placeNow(editor)) === 3, 'After the choice Step 3 names the shop and offers to choose another', (after.headings || []).join(' | '), after);
      const market = (await editor.sees(WORDS.marketChosen, { kind: 'button' })) || (await editor.sees(WORDS.marketQuestion, { kind: 'text' }));
      lines.check(market, 'Then the market and language: named, or asked for', await editor.read(/Market and language/i), after);
      lines.check(WORDS.address(3).test(withShop) && Boolean(withShop.split('/step-3/')[1]), "The browser's address carries the shop that was chosen", withShop, chosen);
      // A message box, if one came, has to be closed before anything else can be pressed.
      if (after.says.some((one) => /^Message|Not permitted|Error/i.test(one))) await editor.key('Escape').catch(() => {});

      // Back to Step 2 and on again: the same shop and market, not the question a second time.
      lines.step(await editor.press(WORDS.backAStep, { kind: 'button' }));
      lines.step(await editor.press(WORDS.stepButton(3), { kind: 'button' }));
      await editor.waitFor(WORDS.place, { kind: 'text', ms: 4000 });
      const again3 = await editor.look('step-3-again');
      lines.check(addressOf(again3) === withShop && (await editor.sees(WORDS.shopChosen, { kind: 'button' })), 'Back to Step 2 and on to Step 3 again shows the same shop and market', `${addressOf(again3)} (was ${withShop})`, again3);
    }

    // Refresh in the middle.
    lines.step(await editor.refresh());
    await editor.waitFor(WORDS.place, { kind: 'text' });
    const fresh = await editor.look('after-refresh');
    lines.check((await placeNow(editor)) === 3, 'A refresh at Step 3 shows Step 3 again', await editor.read(WORDS.place), fresh);
    if (withShop) lines.check(addressOf(fresh) === withShop && (await editor.sees(WORDS.shopChosen, { kind: 'button' })), 'After the refresh the shop and market are the ones chosen before', `${addressOf(fresh)} (was ${withShop})`, fresh);

    // The browser's own Back and Forward.
    const browserBack = lines.step(await editor.back());
    const stayed = (await placeNow(editor)) > 0 && (await editor.sees(name, { kind: 'text' }));
    lines.check(stayed, "The browser's Back from Step 3 stays with the product", `${await editor.read(WORDS.place)} ${addressOf(browserBack)}`, browserBack);
    const browserForward = lines.step(await editor.forward());
    await editor.waitFor(WORDS.place, { kind: 'text', ms: 4000 });
    lines.check((await placeNow(editor)) === 3, "The browser's Forward comes back to Step 3", `${await editor.read(WORDS.place)} ${addressOf(browserForward)}`, browserForward);

    // Looking was safe: still a draft, nothing sent, the general details not finished by looking.
    lines.step(await editor.press(WORDS.stepButton(2), { kind: 'button' }));
    lines.check(await editor.sees('Draft', { kind: 'text' }), 'After all of this the product is still a Draft', '', await editor.look('still-draft'));
    lines.check(!(await editor.sees(/company SKU [A-Z0-9-]+/i, { kind: 'text' })), 'No company SKU was given by looking and moving', await editor.read(/company SKU [A-Z0-9-]+/i));
    const missing = await editor.read(/^Next: [^\n]+|Before you go on[^\n]*/i);
    lines.check(Boolean(missing) || (await editor.sees(WORDS.finish, { kind: 'button' })), 'Step 2 offers its finishing button, or names what is missing before it can', missing);

    // Twice on the finishing button, on a draft somebody prepared for it.
    if (process.env.WALK_READY) {
      const ready = process.env.WALK_READY;
      lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
      lines.step(await editor.type('Find a product by name, brand or code', ready, { enter: true }));
      lines.step(await editor.press(ready, { kind: 'link' }));
      lines.step(await editor.press(WORDS.stepButton(2), { kind: 'button' }));
      // A press within a second of opening the step was once lost without a word (26 Dec 2026), so wait.
      await editor.page.waitForTimeout(2000);
      const twice = lines.step(await editor.pressTwice(WORDS.finish, { kind: 'button' }));
      await editor.waitFor(/General details saved/i, { kind: 'text', ms: 8000 });
      const after = await editor.look('after-finishing');
      const receipt = await editor.read(/General details saved[^\n]*/i);
      lines.check(/Company SKU assigned/i.test(receipt), 'A short receipt reads "General details saved. Company SKU assigned."', receipt || after.says.join(' | '), after);
      lines.check((await placeNow(editor)) === 3 && WORDS.address(3).test(addressOf(after)), 'After the finishing press the next view is Step 3 of 4, with no press in between', `${await editor.read(WORDS.place)} ${addressOf(after)}`, after);
      lines.check(await editor.sees(/The till (needs|can sell|cannot)/i, { kind: 'text' }), 'The receipt says what the till can do, apart from the SKU', await editor.read(/The till [^\n]*/i), after);
      lines.check(await editor.sees(WORDS.shopQuestion, { kind: 'text' }), 'The main task then asks which shop to prepare', (after.headings || []).join(' | '), after);
      const toGeneral = lines.step(await editor.press(/^Back to (general details|Step 2)/i, { kind: 'button' }));
      lines.check(!toGeneral.missing && (await placeNow(editor)) === 2, 'One visible action, Back to general details, shows them again', await editor.read(WORDS.place), toGeneral);
      lines.check(!(await editor.sees(WORDS.finish, { kind: 'button' })), 'Back at Step 2 the finishing button is not offered a second time', '', await editor.look('step2-after-done'));
    } else {
      lines.note('The press twice on the finishing button was not walked: give WALK_READY the name of a draft whose general details are complete.');
    }
  } catch (error) {
    lines.check(false, 'The walk came to its end', String(error).split('\n')[0], await editor.look('stopped').catch(() => null));
  } finally {
    await editor.close();
    lines.end([editor]);
  }
})();
