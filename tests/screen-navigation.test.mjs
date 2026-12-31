import test from 'node:test';
import assert from 'node:assert/strict';
import { link, readState, routeURL } from '../src/screens/util.mjs';
import { BASE, lightCatalog, openApp, sampleCatalog } from './fixtures/fake-browser.mjs';

const param = (name, url = location) => url.searchParams.get(name);

test('old addresses still open: the check view, old repository names, old kinds and build marks', () => {
  const state = search => readState(new URL(search, BASE));
  assert.equal(state('?view=check&q=memory').view, 'sources');
  assert.equal(state('?view=sources&plugin=pg-traceability').plugin, 'epcis');
  assert.equal(state('?view=sources&plugin=agentic-vault&compare=agentic-vault-prompt-router').compare, 'decision-router');
  assert.equal(state('?view=sources&kind=research-name').kind, 'all');
  assert.equal(routeURL({}, `${BASE}?view=sources&_build=abc#x`).href, `${BASE}?view=sources#x`);
  assert.equal(state('?view=unknown').view, 'unknown');
});

test('Semantic Checker has one shareable address for both spellings and both filters', () => {
  for (const filter of ['plugin', 'compare']) {
    for (const value of ['semantic-crosscheck', 'semantic-checker', 'Semantic Crosscheck', 'Semantic Checker']) {
      const base = BASE + '?view=sources&' + filter + '=' + encodeURIComponent(value) + '&page=2#results';
      const url = routeURL({}, base);
      assert.equal(url.search, '?view=sources&' + filter + '=semantic-checker&page=2');
      assert.equal(url.hash, '#results');
      assert.equal(readState(url)[filter], 'semantic-crosscheck');
      assert.equal(routeURL({}, url).href, url.href);
    }
    assert.equal(link({ view: 'sources', [filter]: 'semantic-crosscheck' }),
      '?view=sources&' + filter + '=semantic-checker');
  }
  const byTool = routeURL({ plugin: 'semantic-crosscheck', q: 'semantic-crosscheck' }, BASE);
  assert.equal(byTool.search, '?plugin=semantic-checker&q=semantic-crosscheck');
  assert.equal(routeURL({ plugin: 'all' }, byTool).search, '?q=semantic-crosscheck');
  for (const id of ['agent-cli-kit', 'epcis', 'bqa', 'shared']) {
    assert.equal(link({ plugin: id }), '?plugin=' + id);
  }
});

test('setting a filter to its default removes it, but a search for the word "all" stays', () => {
  const url = routeURL({ plugin: 'all', page: 1, layout: 'cards', q: 'all' }, `${BASE}?view=sources&plugin=bqa&page=3&layout=list`);
  assert.equal(url.search, '?view=sources&q=all');
});

test('every change inside a screen is drawn at once, without asking the network', async t => {
  const page = await openApp(t, { path: '?view=sources', catalog: sampleCatalog() });
  page.app.version.check = () => assert.fail('a filter change must not check the version');
  page.app.screen.change({ kind: 'format' });
  assert.equal(page.inside('#result-count').textContent, '1');
  page.follow('?view=sources&page=2');
  assert.match(page.inside('.source-pages').innerHTML, /page=2[^>]*aria-current="page"/);
});

test('each of the five boxes changes the address and the list by itself', async t => {
  const catalog = sampleCatalog();
  catalog.sources.at(-1).year = 2026;
  const page = await openApp(t, { path: '?view=sources&page=2', catalog });
  const count = () => Number(page.inside('#result-count').textContent);
  const first = () => page.inside('#source-results').innerHTML.match(/data-source="([^"]+)"/)[1];
  assert.equal(count(), 63);
  for (const [filter, value, expected] of [['plugin', 'bqa', 1], ['kind', 'project', 1], ['status', 'background', 1], ['tag', '모델 평가', 1]]) {
    page.choose(filter, value);
    assert.equal(param(filter), value);
    assert.equal(param('page'), null, 'the list starts again at its first page');
    assert.equal(count(), expected, filter);
    page.choose(filter, filter === 'tag' ? '' : 'all');
    assert.equal(param(filter), null);
    assert.equal(count(), 63, `${filter} is off again`);
  }
  assert.equal(first(), 'arxiv:2502.12110');
  page.choose('sort', 'year-desc');
  assert.equal(param('sort'), 'year-desc');
  assert.equal(first(), catalog.sources.at(-1).id);
});

test('choosing one repository ends the comparison of two', async t => {
  const page = await openApp(t, { path: '?view=sources&plugin=agentic-vault&compare=bqa', catalog: sampleCatalog() });
  page.choose('plugin', 'agentic-vault');
  assert.equal(location.search, '?view=sources&plugin=agentic-vault');
});

test('following a saved query and returning to all sources stays within the current build', async t => {
  const page = await openApp(t, { path: '?view=sources&page=3', catalog: sampleCatalog(), pending: 'B' });
  page.follow('?view=sources&q=Paper+07');
  assert.equal(param('q'), 'Paper 07');
  assert.equal(param('page'), null);
  assert.equal(page.inside('#result-count').textContent, '1');
  page.follow('?view=sources');
  assert.equal(param('q'), null);
  assert.equal(page.inside('#result-count').textContent, '63');
  assert.deepEqual(page.documents, []);
});

test('opening a card from a saved query and going back keep its query', async t => {
  const page = await openApp(t, { path: '?view=sources&q=Paper+07', catalog: sampleCatalog() });
  const href = page.inside('#source-results').innerHTML.match(/href="([^"]+)"[^>]*data-source=/)[1];
  page.follow(href.replaceAll('&amp;', '&'));
  assert.equal(param('q'), 'Paper 07');
  assert.equal(param('source'), 'arxiv:2601.10007');
  await page.back();
  assert.equal(param('q'), 'Paper 07');
});

test('a move to another screen or a source opens the new build when one is known, and only then', async t => {
  const page = await openApp(t, { path: '?view=sources', catalog: sampleCatalog() });
  page.follow('?view=about');
  assert.deepEqual(page.documents, []);
  assert.equal(page.app.view, 'about');
  page.app.version.pending = 'B';
  page.follow('?view=sources');
  assert.equal(page.documents.length, 1);
  assert.equal(param('_build', page.documents[0].url), 'B');
  assert.equal(page.app.view, 'about', 'the running page waits for the new document');
  page.app.openSource('arxiv:2502.12110');
  assert.equal(param('source', page.documents[1].url), 'arxiv:2502.12110');
});

test('Ctrl, Shift and middle clicks are left to the browser', async t => {
  const page = await openApp(t, { path: '?view=atlas', catalog: sampleCatalog() });
  for (const keys of [{ ctrlKey: true }, { shiftKey: true }, { metaKey: true }, { button: 1 }]) {
    assert.equal(page.follow('?view=sources', keys).defaultPrevented, false);
  }
  assert.equal(page.app.view, 'atlas');
});

test('Back returns one screen at a time, to the same scroll position', async t => {
  const page = await openApp(t, { path: '?view=atlas', catalog: sampleCatalog() });
  page.follow('?view=sources');
  page.window.scrollY = 1200;
  page.follow('?view=sources&source=arxiv:2502.12110');
  assert.ok(page.dialog.open);
  assert.equal(page.window.scrollY, 1200, 'opening a source leaves the list where it was');
  page.window.scrollY = 0;
  await page.back();
  assert.equal(page.dialog.open, false);
  assert.equal(page.window.scrollY, 1200);
  await page.back();
  assert.equal(page.app.view, 'atlas');
});

test('Esc closes a source and returns to the card, however many sources were opened on the way', async t => {
  const page = await openApp(t, { path: '?view=sources', catalog: sampleCatalog() });
  page.follow('?view=sources&source=arxiv:2502.12110');
  page.follow('?view=sources&source=github%3Awujiangxu%2Fa-mem');
  assert.match(page.dialog.innerHTML, /A-mem code/);
  const escape = new Event('cancel', { cancelable: true });
  page.dialog.dispatchEvent(escape);
  assert.ok(escape.defaultPrevented);
  await page.settle();
  assert.equal(page.dialog.open, false);
  assert.equal(param('source'), null);
  assert.equal(document.activeElement.dataset.source, 'github:wujiangxu/a-mem');
  assert.equal(document.title, '출처 탐색 — Reference Atlas');
});

test('closing twice in a hurry goes back once', async t => {
  const page = await openApp(t, { path: '?view=atlas', catalog: sampleCatalog() });
  page.follow('?view=sources');
  page.follow('?view=sources&source=arxiv:2502.12110');
  page.dialog.dispatchEvent(new Event('cancel', { cancelable: true }));
  page.dialog.dispatchEvent(new Event('cancel'));
  page.dialog.dispatchEvent(new Event('close'));
  await page.settle();
  assert.equal(location.search, '?view=sources');
  page.follow('?view=sources&source=arxiv:2502.12110');
  page.dialog.dispatchEvent(new Event('cancel', { cancelable: true }));
  await page.settle();
  assert.equal(page.dialog.open, false);
});

test('a source opened by its address closes onto the list without leaving the site', async t => {
  const page = await openApp(t, { path: '?view=sources&source=arxiv%3A2502.12110', catalog: sampleCatalog() });
  assert.ok(page.dialog.open);
  assert.equal(document.title, 'A-MEM — Reference Atlas');
  page.app.closeDetail();
  assert.equal(page.length(), 1);
  assert.equal(param('source'), null);
  assert.equal(page.dialog.open, false);
});

test('the card that gets the focus is in view at once, also where smooth scrolling stands still', async t => {
  const page = await openApp(t, { path: '?view=sources&source=arxiv%3A2502.12110', catalog: sampleCatalog() });
  const jumps = [];
  t.mock.method(Object.getPrototypeOf(page.dialog), 'scrollIntoView', function jump(options) { jumps.push([this.dataset.source, options]); });
  page.app.closeDetail();
  assert.equal(document.activeElement.dataset.source, 'arxiv:2502.12110');
  assert.deepEqual(jumps, [['arxiv:2502.12110', { behavior: 'instant', block: 'center' }]]);
});

test('a topic chosen inside a source shows that list from the top', async t => {
  const page = await openApp(t, { path: '?view=sources&page=2', catalog: sampleCatalog() });
  page.window.scrollY = 900;
  page.follow('?view=sources&page=2&source=arxiv:2502.12110');
  page.follow('?view=sources&tag=SQL');
  assert.equal(page.dialog.open, false);
  assert.equal(page.window.scrollY, 0);
  assert.equal(page.inside('#result-count').textContent, '62');
});

test('quotations arrive later: waiting, failure and retry are all said in words', async t => {
  const full = sampleCatalog();
  let fail = true;
  const details = async () => { if (fail) throw new Error('offline'); return full; };
  const page = await openApp(t, { path: '?view=sources', catalog: lightCatalog(full), services: { details } });
  const place = { dataset: { evidence: 'agentic-vault' }, innerHTML: '' };
  page.dialog.querySelectorAll = () => [place];
  page.app.openSource('arxiv:2502.12110');
  assert.match(place.innerHTML, /불러오는 중/);
  await page.settle();
  assert.match(place.innerHTML, /role="alert"[^]*data-retry-evidence/);
  fail = false;
  page.app.detail.requestEvidence();
  await page.settle();
  assert.match(place.innerHTML, /인용 1<\/blockquote>/);
  assert.equal(page.app.catalog, full, 'the search now covers quotations too');
});

const announced = () => new Promise(resolve => setTimeout(resolve, 760));
function screenText(page) {
  const [context, status] = ['#result-context', '#result-status'].map(id => page.inside(id).textContent);
  return { count: page.inside('#result-count').textContent, context, results: page.inside('#source-results').innerHTML, status };
}

test('until the quotations are read a search says that more may follow, and only then what it found', async t => {
  const full = sampleCatalog();
  let arrive, asked = 0;
  const details = () => { asked += 1; return new Promise(resolve => { arrive = () => resolve(full); }); };
  const page = await openApp(t, { path: '?view=sources', catalog: lightCatalog(full), services: { details } });
  assert.equal(asked, 0, 'the list alone does not need them');
  page.app.screen.change({ q: '배경' });
  assert.equal(asked, 1);
  page.app.screen.change({ q: '인용' });
  assert.equal(asked, 1, 'one file is read once');
  await announced();
  let now = screenText(page);
  assert.equal(now.count, '0');
  assert.match(now.context, /인용문을 읽는 중입니다\. 더 나올 수 있습니다\./);
  assert.match(now.results, /인용문을 읽는 중입니다/);
  assert.doesNotMatch(page.app.main.markup(), /자료가 없습니다|맞는 자료는 없습니다/);
  assert.equal(now.status, '');
  arrive();
  await announced();
  now = screenText(page);
  assert.equal(now.count, '63');
  assert.doesNotMatch(now.context, /읽/);
  assert.equal(now.status, '자료 63건');
  page.app.screen.change({ q: 'zzzqqq' });
  await announced();
  assert.match(screenText(page).results, /조건에 맞는 자료가 없습니다/);
  assert.equal(screenText(page).status, '자료 0건');
});

test('an address, a number or a repository is answered without waiting for the quotations', async t => {
  const full = sampleCatalog();
  const page = await openApp(t, { path: '?view=sources', catalog: lightCatalog(full), services: { details: () => new Promise(() => {}) } });
  const cases = { 'arXiv 2502.12110': '이미 참고한 자료입니다. 자료 1건', 'https://www.rfc-editor.org/rfc/rfc1': '이 목록에는 없습니다. 자료 0건', BarcodeQA: '이 목록을 만든 저장소의 이름입니다. 자료 1건' };
  for (const [q, status] of Object.entries(cases)) {
    page.app.screen.change({ q });
    await announced();
    assert.doesNotMatch(page.app.main.markup() + screenText(page).context, /인용문을 읽/, q);
    assert.equal(screenText(page).status, status);
  }
});

test('quotations that could not be read are missed in one line, and the next search asks again', async t => {
  const full = sampleCatalog();
  let fail = true, asked = 0;
  const details = async () => { asked += 1; if (fail) throw new Error('offline'); return full; };
  const page = await openApp(t, { path: '?view=sources&q=인용', catalog: lightCatalog(full), services: { details } });
  await announced();
  let now = screenText(page);
  const line = '인용문을 읽지 못해 제목, 요약, 쓰임에서만 찾았습니다.';
  assert.ok(now.context.endsWith(line));
  assert.match(now.results, /찾지 못했습니다/);
  assert.equal(now.status, `자료 0건 ${line}`);
  assert.equal(asked, 1);
  page.app.screen.change({ q: 'Paper 07' });
  await page.settle();
  assert.equal(asked, 2);
  assert.ok(screenText(page).context.endsWith(line), 'what was found stands');
  assert.equal(screenText(page).count, '1');
  fail = false;
  // Changing the filter retries the outstanding quotation request.
  page.choose('kind', 'paper');
  await page.settle();
  now = screenText(page);
  assert.equal(asked, 3);
  assert.doesNotMatch(now.context, /읽/);
});

test('a failed catalog says so in Korean, is announced, and can be retried', async t => {
  let attempts = 0;
  const load = async () => { attempts += 1; if (attempts === 1) throw new Error('서버에 연결하지 못했습니다.'); return sampleCatalog(); };
  const page = await openApp(t, { path: '?view=sources', catalog: null, services: { load } });
  assert.match(page.app.main.innerHTML, /role="alert"[^]*서버에 연결하지 못했습니다\.[^]*다시 시도/);
  page.inside('#retry-catalog').dispatchEvent(new Event('click'));
  await page.settle();
  assert.equal(page.app.view, 'sources');
});

test('unknown screens and unknown sources offer a way on', async t => {
  const page = await openApp(t, { path: '?view=nowhere', catalog: sampleCatalog() });
  assert.match(page.app.main.innerHTML, /요청한 화면을 찾을 수 없습니다[^]*view=sources/);
  assert.match(document.title, /^없는 화면/);
  page.follow('?view=sources&source=arxiv:9999.99999');
  assert.match(page.dialog.innerHTML, /이 목록에 없는 자료입니다[^]*q=arxiv%3A9999\.99999/);
});
