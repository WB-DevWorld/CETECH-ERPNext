// The owner's test D, "Two companies and markets", as far as the practice system has the set-up.
// See README.md.
//
//   WALK_SET=<n> WALK_ADDRESS=<address of the bench container> WALK_OUT=<private folder> node d_two_shops.js
//
// An Editor prepares one product for one shop and then for a second shop of another company, in another
// country and language: Step 3 for the first shop with 9 and then 10 search phrases, the window that
// copies words to another shop and what it says before words are shared, the second shop's own words and
// its own progress beside the first's, Step 4 for each shop, and at the end a copy sent for checking
// unchanged, to see whether the page warns that two shops are about to show identical words.
//
// It needs "Journeys toothbrush Travel <n>" of a set no walk has used (`toothbrush.py --again <n>`): its
// general details are done and no shop is prepared. The presses are real: afterwards the product is on the
// first shop's list, three texts for a shop are written, and one of them waits for a PIM Manager.
//
// Not walked here yet: a second seller on the same shop, a market without a place, a delivery wish of its
// own, a picture done again for one shop, and what each shop shows after approval.
const { Staff } = require('./staff');
const { Lines, WORDS, placeNow, addressOf, between, openByName } = require('./checks');

const SET = (process.env.WALK_SET || '').trim();
const PRODUCT = process.env.WALK_PRODUCT || `Journeys toothbrush Travel ${SET}`;
const ONE = process.env.WALK_SHOP || 'Matlao shop';
const TWO = process.env.WALK_SHOP_TWO || 'CETECH web shop';
const MARKET_TWO = process.env.WALK_MARKET_TWO || 'Togo, French';
const SAME_MARKET = process.env.WALK_MARKET_SAME || 'Ghana, English';
const TITLE_ONE = `QA walk D ${SET}: travel toothbrush for the first shop`;
const TITLE_TWO = `QA walk D ${SET}: brosse a dents de voyage`;
const NINE = ['travel toothbrush', 'folding toothbrush', 'small toothbrush', 'toothbrush with case', 'toothbrush for trips', 'soft toothbrush', 'toothbrush accra', 'buy toothbrush', 'toothbrush price'];
const THREE = ['brosse a dents', 'brosse de voyage', 'brosse a dents lome'];
const COUNT = /\d+ of at least 10 search phrases/i;
const SHOP_STEP = /\/step-3\/([^/]+)\/([^/]+)\/([^/]+)$/;
const escaped = (words) => words.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const shopButton = (shop) => new RegExp(`^(Prepare|Carry on with) ${escaped(shop)}$`, 'i');

(async () => {
  const lines = new Lines('D. Two companies and markets: Step 3 for one shop and for a second, each with its own words and progress, what the page says before words are shared, and Step 4 for each shop');
  if (!SET && !process.env.WALK_PRODUCT) {
    lines.check(false, 'The walk has a product of its own', 'WALK_SET is not given. Make a set with toothbrush.py --again <n> and give its number.');
    lines.end();
    return;
  }
  const editor = await Staff.open('editor', { name: 'd_editor_1280', height: 1000 });
  const title = () => editor.page.getByRole('textbox', { name: 'Title customers see' }).first().inputValue().catch(() => '');
  const phrases = async (list) => {
    lines.step(await editor.type('Search phrases customers type', list.join(', ')));
    lines.step(await editor.key('Tab'));
    await editor.waitFor(new RegExp(`^${list.length} of at least 10 search phrases`, 'i'), { kind: 'text', ms: 6000 });
    return editor.read(COUNT);
  };
  const beside = () => between(editor, /text: Also prepared for this product/, /heading "What to do in this step"/);
  let last = null;
  try {
    lines.step(await editor.signIn());
    const opened = await openByName(editor, lines, PRODUCT);
    last = opened;
    if (opened.missing) throw new Error(`My Work's search did not find "${PRODUCT}". Is the set made (toothbrush.py --again ${SET})?`);
    // My Work opens the product at the step it stands at. If that is not Step 3, its button leads there.
    if ((await placeNow(editor)) !== 3) {
      lines.step(await editor.press(WORDS.stepButton(3), { kind: 'button' }));
      await editor.waitFor(WORDS.place, { kind: 'text' });
    }
    const question = await editor.look('which-shop', { full: true });
    last = question;
    const offered = await between(editor, /heading "Which shop are you preparing\?"/, /heading "What to do in this step"/);
    const shops = (offered.match(/(Prepare|Carry on with) [^·]+/g) || []).map((one) => one.trim());
    lines.check((await placeNow(editor)) === 3 && shops.length >= 2 && /One shop at a time/i.test(offered), 'Step 3 asks which shop is being prepared, offers each shop with how far it is, and says that choosing one changes nothing in the others', offered.slice(0, 520) || question.headings.join(' | '), question);

    // ---- The first shop.
    lines.step(await editor.press(shopButton(ONE), { kind: 'button' }));
    await editor.waitFor(WORDS.shopChosen, { kind: 'button', ms: 8000 });
    const first = await editor.look('first-shop', { full: true });
    last = first;
    const chosen = await between(editor, /- term: Shop/, /heading "What to do in this step"/);
    const firstAt = addressOf(first).match(SHOP_STEP) || [];
    lines.check(Boolean(firstAt[1]) && chosen.includes(ONE) && (await editor.sees(new RegExp(`What customers of ${escaped(ONE)} read`, 'i'), { kind: 'text' })), 'One press opens that shop with its market and language, the page names both, and so does the address', `${chosen.slice(0, 260)} · ${addressOf(first)}`, first);
    lines.check(/list|sold/i.test(chosen), 'The page says what that press did besides opening the shop', chosen.slice(0, 260), first);
    lines.step(await editor.type('Title customers see', TITLE_ONE));
    const nine = await phrases(NINE);
    const adviceAtNine = await editor.read(/Add at least 10 search phrases/i);
    const atNine = await editor.look('nine-phrases');
    lines.check(/^9 of/.test(nine) && Boolean(adviceAtNine) && (await editor.sees(WORDS.onward, { kind: 'button' })), 'With 9 search phrases the page counts 9, still advises 10, and does not stop the way on', `${nine || 'no count'} · ${adviceAtNine || 'no advice'}`, atNine);
    const ten = await phrases([...NINE, 'toothbrush for travel bag']);
    const adviceAtTen = await editor.read(/Add at least 10 search phrases/i);
    const atTen = await editor.look('ten-phrases', { full: true });
    last = atTen;
    lines.check(/^10 of/.test(ten) && !adviceAtTen, 'With 10 the count says 10 and the advice is gone', `${ten || 'no count'}${adviceAtTen ? ` · still: ${adviceAtTen}` : ''}`, atTen);
    const checkOne = await between(editor, /heading "The check of these words"/, /button "Where it is sold/);
    lines.check(/Draft/.test(checkOne) && /Send these words for checking/.test(checkOne), 'The words of this shop have a state of their own and a way to send them to be checked', checkOne.slice(0, 300) || 'no such part', atTen);

    // ---- The window that copies words: what it says before words are shared.
    const copy = lines.step(await editor.press(/^Copy these words to another shop/i, { kind: 'button' }));
    last = copy;
    await editor.waitFor(/Which shop are the words copied to\?/i, { kind: 'text', ms: 6000 });
    const window1 = await between(editor, /- dialog "Copy these words to"/, /^- contentinfo/m);
    const copyLook = await editor.look('copy-window');
    lines.check(window1.includes(TWO) && /Second choice: the same words in every shop/i.test(window1) && /does better with its own words/i.test(window1), 'Before words are shared, the window puts one shop first and says that each shop does better with its own words', window1.slice(0, 420) || (copy.says || []).join(' | '), copyLook);
    lines.step(await editor.press(TWO, { kind: 'button', exact: true, within: 'role=dialog' }));
    await editor.waitFor(new RegExp(`Copy to ${escaped(TWO)}`, 'i'), { kind: 'text', ms: 6000 });
    const window2 = await between(editor, new RegExp(`- dialog "Copy to ${escaped(TWO)}"`), /^- contentinfo/m);
    const marketLook = await editor.look('copy-which-market');
    lines.check(window2.includes(MARKET_TWO) && /Not written|Draft|Approved/.test(window2), 'The window then asks for the market and language, and says for each whether words are written there', window2.slice(0, 420), marketLook);
    const copied = lines.step(await editor.press(new RegExp(`^${escaped(MARKET_TWO)}`, 'i'), { kind: 'button', within: 'role=dialog' }));
    last = copied;
    await editor.waitFor(new RegExp(`What customers of ${escaped(TWO)} read`, 'i'), { kind: 'text', ms: 8000 });
    const second = await editor.look('second-shop', { full: true });
    last = second;
    const secondAt = addressOf(second).match(SHOP_STEP) || [];
    const chosenTwo = await between(editor, /- term: Shop/, /text: Also prepared for this product|heading "What to do in this step"/);
    lines.check(Boolean(secondAt[1]) && secondAt[1] !== firstAt[1] && chosenTwo.includes(TWO) && /Copied/i.test((copied.says || []).join(' ')), 'The copy opens the second shop in its market, the address names both, and a receipt says it was copied', `${(copied.says || []).filter((one) => /Copied/i.test(one)).join(' | ') || 'no receipt'} · ${chosenTwo.slice(0, 200)} · ${addressOf(second)}`, second);
    const from = await editor.read(/were copied from/i);
    lines.check(Boolean(from), 'The copy says where its words came from and asks for the ones of this place', from || 'nothing about where the words came from', second);
    const besideTwo = await beside();
    lines.check(besideTwo.includes(ONE) && /10 of 10 search phrases/.test(besideTwo), 'The first shop stands beside it with its own progress', besideTwo.slice(0, 260) || 'no list of what else is prepared', second);
    const delivery = await between(editor, /heading "How .* delivers it"/, /heading "The check of these words"/);
    const country = MARKET_TWO.split(',')[0].trim();
    lines.check(new RegExp(escaped(country), 'i').test(delivery.replace(/^[^·]*·/, '')), `The delivery part speaks about ${country}, the market being prepared`, delivery.slice(0, 420) || 'no delivery part', second);

    // ---- The second shop's own words, and that the first shop's stay as they were.
    lines.step(await editor.type('Title customers see', TITLE_TWO));
    const three = await phrases(THREE);
    const atThree = await editor.look('second-shop-own-words', { full: true });
    last = atThree;
    const besideAfter = await beside();
    lines.check(/^3 of/.test(three) && /10 of 10 search phrases/.test(besideAfter), "The second shop counts its own 3 search phrases, and the first shop's 10 stay", `here: ${three || 'no count'} · beside: ${besideAfter.slice(0, 200)}`, atThree);
    lines.step(await editor.press(ONE, { kind: 'button', exact: true }));
    await editor.waitFor(new RegExp(`What customers of ${escaped(ONE)} read`, 'i'), { kind: 'text', ms: 8000 });
    const backAtOne = await editor.look('first-shop-again', { full: true });
    last = backAtOne;
    const titleNow = await title();
    const besideOne = await beside();
    lines.check(titleNow === TITLE_ONE && /^10 of/.test(await editor.read(COUNT)) && besideOne.includes(TWO) && /3 of 10 search phrases/.test(besideOne), "One press goes back to the first shop: its title and its 10 phrases are as they were written, and the second shop stands beside with its 3", `title: ${titleNow || '(empty)'} · ${await editor.read(COUNT)} · beside: ${besideOne.slice(0, 200)}`, backAtOne);

    // ---- Step 4 for each shop.
    lines.step(await editor.press(/^Continue to pictures$/i, { kind: 'button' }));
    await editor.waitFor(/Prepare product · Step 4 of 4/i, { kind: 'text', ms: 8000 });
    const picturesOne = await editor.look('step-4-first-shop', { full: true });
    last = picturesOne;
    const shopAtFour = await between(editor, /- term: Shop/, /heading "What to do in this step"/);
    lines.check((await placeNow(editor)) === 4 && /\/step-4\/[^/]+$/.test(addressOf(picturesOne)) && shopAtFour.includes(ONE), 'From the first shop the way on opens Step 4 for that shop, and the page and the address say whose pictures these are', `${shopAtFour.slice(0, 160)} · ${addressOf(picturesOne)}`, picturesOne);
    const pressesAtFour = editor.presses;
    lines.step(await editor.press(/^Choose another shop/i, { kind: 'button' }));
    await editor.waitFor(WORDS.shopQuestion, { kind: 'text', ms: 8000 });
    const again = await editor.look('which-shop-again', { full: true });
    const offeredAgain = await between(editor, /heading "Which shop are you preparing\?"/, /heading "What to do in this step"/);
    lines.check((await placeNow(editor)) === 3 && offeredAgain.includes(`Carry on with ${ONE}`) && offeredAgain.includes(`Carry on with ${TWO}`), 'Back at the question, each prepared shop says how far its words are and offers to carry on', offeredAgain.slice(0, 520), again);
    lines.step(await editor.press(shopButton(TWO), { kind: 'button' }));
    await editor.waitFor(new RegExp(`What customers of ${escaped(TWO)} read`, 'i'), { kind: 'text', ms: 8000 });
    lines.step(await editor.press(/^Continue to pictures$/i, { kind: 'button' }));
    await editor.waitFor(/Prepare product · Step 4 of 4/i, { kind: 'text', ms: 8000 });
    const picturesTwo = await editor.look('step-4-second-shop', { full: true });
    last = picturesTwo;
    const shopAtFourTwo = await between(editor, /- term: Shop/, /heading "What to do in this step"/);
    lines.check((await placeNow(editor)) === 4 && addressOf(picturesTwo) !== addressOf(picturesOne) && shopAtFourTwo.includes(TWO), 'Step 4 opens for the second shop too, under an address of its own', `${shopAtFourTwo.slice(0, 160)} · ${addressOf(picturesTwo)}`, picturesTwo);
    lines.note(`From Step 4 of one shop to Step 4 of the other took ${editor.presses - pressesAtFour} presses, through Step 3's question.`, picturesTwo);

    // ---- Identical words: the first shop's words copied to the second shop in the same market and
    // language, and sent for checking as they are.
    lines.step(await editor.press(/^Choose another shop/i, { kind: 'button' }));
    await editor.waitFor(WORDS.shopQuestion, { kind: 'text', ms: 8000 });
    lines.step(await editor.press(shopButton(ONE), { kind: 'button' }));
    await editor.waitFor(new RegExp(`What customers of ${escaped(ONE)} read`, 'i'), { kind: 'text', ms: 8000 });
    lines.step(await editor.press(/^Copy these words to another shop/i, { kind: 'button' }));
    await editor.waitFor(/Which shop are the words copied to\?/i, { kind: 'text', ms: 6000 });
    lines.step(await editor.press(new RegExp(`^${escaped(TWO)}`, 'i'), { kind: 'button', within: 'role=dialog' }));
    await editor.waitFor(new RegExp(`Copy to ${escaped(TWO)}`, 'i'), { kind: 'text', ms: 6000 });
    lines.step(await editor.press(new RegExp(`^${escaped(SAME_MARKET)}`, 'i'), { kind: 'button', within: 'role=dialog' }));
    await editor.waitFor(new RegExp(`What customers of ${escaped(TWO)} read`, 'i'), { kind: 'text', ms: 8000 });
    const same = await editor.look('identical-copy', { full: true });
    last = same;
    const identical = (await title()) === TITLE_ONE;
    const sent = lines.step(await editor.press(/^Send these words for checking$/i, { kind: 'button' }));
    last = sent;
    await editor.settle(1500);
    const afterSend = await editor.look('identical-sent', { full: true });
    const heard = [...(sent.says || []), ...(afterSend.says || [])].filter((one, i, all) => all.indexOf(one) === i && !/General details saved/i.test(one));
    const warned = heard.some((one) => /same (words|text|as)|identical|word for word|own words|already (shows|has)/i.test(one));
    const checkSame = await between(editor, /heading "The check of these words"/, /button "Where it is sold/);
    lines.check(identical && warned, `Before identical words are sent for a second shop, the page warns that ${TWO} would show the same words as ${ONE}`, `${identical ? 'the copy was word for word' : 'the copy was not word for word'} · the page said: ${heard.join(' | ') || 'nothing'} · now: ${checkSame.slice(0, 200)}`, afterSend);
  } catch (error) {
    lines.check(false, 'The walk came to its end', String(error).split('\n')[0], last);
  } finally {
    await editor.close();
    lines.end([editor]);
  }
})();
