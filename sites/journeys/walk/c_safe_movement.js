// The owner's test C, "Safe movement", as far as it can be walked today. See README.md.
//
//   WALK_ADDRESS=<address of the bench container> WALK_OUT=<private folder> node c_safe_movement.js
//
// An Editor adds a product by its name (a made-up one, new at every run), saves part of step 1, leaves,
// comes back, moves 2 > 3 > 2 > 3, refreshes, uses the browser's Back and Forward, and looks whether
// looking alone changed anything. With WALK_READY=<words of a draft whose general details are complete>
// the button that finishes the general details is pressed twice in a row, and the company SKU is read
// before and after a second look.
//
// Not walked here yet: two people at one box, a save the server refuses, a late answer of the AI after
// the shop was changed. They need a second browser, a server that can be made to refuse, and the AI on.
const { Staff } = require('./staff');
const { Lines, WORDS, placeNow } = require('./checks');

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
    lines.check((await placeNow(editor)) === 1, 'A new product opens at step 1', await editor.read(WORDS.place), made);

    // Part of step 1: the text of the pack, typed and saved, not checked.
    let waited = await editor.waitFor(/Write it yourself|Read the photos|Put together/i, { kind: 'button', ms: 6000 });
    lines.check(waited, 'Step 1 offers the text of the pack within six seconds of opening', waited ? '' : await editor.read(/Loading/), await editor.look('pack-text-offered'));
    if (!waited) {
      // What a person tries next: another step and back.
      lines.step(await editor.press(WORDS.stepButton(2), { kind: 'button' }));
      lines.step(await editor.press(WORDS.stepButton(1), { kind: 'button' }));
      waited = await editor.waitFor(/Write it yourself/i, { kind: 'button', ms: 6000 });
      lines.note(waited ? 'It came after another step was opened and step 1 again: two presses a person has to think of.' : 'It did not come after another step and back either.');
    }
    if (waited) {
      lines.step(await editor.press(/Write it yourself/i, { kind: 'button' }));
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
      walk.push([n, await placeNow(editor), entry]);
    }
    const back = lines.step(await editor.press(WORDS.backAStep, { kind: 'button' }));
    walk.push([2, await placeNow(editor), back]);
    lines.check(!back.missing, 'From step 3, one visible Back action returns to the step before', back.how, back);
    const on = lines.step(await editor.press(WORDS.stepButton(3), { kind: 'button' }));
    walk.push([3, await placeNow(editor), on]);
    lines.check(walk.every(([wanted, got]) => wanted === got), 'Moving 2 > 3 > 2 > 3 shows the step asked for each time', walk.map(([wanted, got]) => `${wanted}:${got}`).join(' '), on);
    lines.check(await editor.sees(name, { kind: 'text' }), 'At step 3 the screen still names the product without scrolling back', '', on);

    // Refresh in the middle.
    const fresh = lines.step(await editor.refresh());
    await editor.waitFor(WORDS.place, { kind: 'text' });
    lines.check((await placeNow(editor)) === 3, 'A refresh at step 3 shows step 3 again', await editor.read(WORDS.place), await editor.look('after-refresh'));

    // The browser's own Back and Forward.
    lines.step(await editor.press(WORDS.stepButton(3), { kind: 'button' }));
    const browserBack = lines.step(await editor.back());
    const stayed = (await placeNow(editor)) > 0;
    lines.check(stayed, "The browser's Back from step 3 stays with the product (the step before)", `${browserBack.headings.slice(0, 2).join(' | ')}`, browserBack);
    const browserForward = lines.step(await editor.forward());
    await editor.waitFor(WORDS.place, { kind: 'text', ms: 4000 });
    lines.check((await placeNow(editor)) === 3, "The browser's Forward comes back to step 3", await editor.read(WORDS.place), browserForward);

    // Looking was safe: still a draft, nothing sent, the general details not finished by looking.
    lines.step(await editor.press(WORDS.stepButton(2), { kind: 'button' }));
    lines.check(await editor.sees('Draft', { kind: 'text' }), 'After all of this the product is still a Draft', '', await editor.look('still-draft'));
    lines.check(!(await editor.sees(/company SKU [A-Z0-9-]+/i, { kind: 'text' })), 'No company SKU was given by looking and moving', await editor.read(/company SKU [A-Z0-9-]+/i));
    lines.check(await editor.sees(/General details are done|Finish general details/i, { kind: 'button' }), 'Step 2 still offers its finishing button', '');

    // Twice on the finishing button, on a draft somebody prepared for it.
    if (process.env.WALK_READY) {
      const ready = process.env.WALK_READY;
      lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
      lines.step(await editor.type('Find a product by name, brand or code', ready, { enter: true }));
      lines.step(await editor.press(ready, { kind: 'link' }));
      lines.step(await editor.press(WORDS.stepButton(2), { kind: 'button' }));
      // A press within a second of opening the step was once lost without a word (26 Dec 2026), so wait.
      await editor.page.waitForTimeout(2000);
      const twice = lines.step(await editor.pressTwice(/General details are done|Finish general details/i, { kind: 'button' }));
      const first = await editor.read(/company SKU [A-Z0-9-]+/i);
      lines.check(Boolean(first), 'Finishing the general details says which company SKU was given', first || twice.says.join(' | '), twice);
      lines.check((await placeNow(editor)) === 3, 'After the finishing press the next view is step 3, with no press in between', await editor.read(WORDS.place), twice);
      lines.check(await editor.sees(/The till (needs|can sell|cannot)/i, { kind: 'text' }), 'The receipt says what the till can do, apart from the SKU', await editor.read(/General details (are done|saved)[^\n]*/i), twice);
      lines.step(await editor.press(WORDS.backAStep, { kind: 'button' }));
      lines.check(!(await editor.sees(/General details are done: go on|Finish general details/i, { kind: 'button' })), 'Back at step 2 the finishing button is not offered a second time', '', await editor.look('step2-after-done'));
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
