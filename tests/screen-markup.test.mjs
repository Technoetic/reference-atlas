import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { KINDS, STATUSES } from '../src/core/labels.mjs';
import { repositories } from '../src/core/plugins.mjs';
import { aboutMarkup } from '../src/screens/about.mjs';
import { answerFor } from '../src/screens/answer.mjs';
import { AtlasScreen } from '../src/screens/atlas.mjs';
import { sourceCard, sourceRow } from '../src/screens/cards.mjs';
import { detailMarkup, evidenceMarkup, findSource, useGroups } from '../src/screens/detail.mjs';
import { activeFilters, filterChips, filterFields, pagination } from '../src/screens/library.mjs';
import { breakable, readState } from '../src/screens/util.mjs';
import { BASE, lightCatalog, openApp, sampleCatalog } from './fixtures/fake-browser.mjs';

const catalog = sampleCatalog();
const [paper] = catalog.sources;
const state = search => readState(new URL(search, BASE));
const inOrder = (html, ...parts) => parts.reduce((from, part) => {
  const at = html.indexOf(part, from);
  assert.notEqual(at, -1, `${part} is missing or out of order`);
  return at + part.length;
}, 0);
// The places where a line may break are not part of what is read.
const unbroken = html => html.replaceAll('<wbr>', '');
const links = html => [...html.matchAll(/<a\b[^>]*>/g)].map(match => match[0]);

test('cards, rows and page numbers are real links that keep the current search', t => {
  t.after(() => { delete globalThis.location; });
  globalThis.location = new URL('?view=sources&q=memory&page=2', BASE);
  for (const html of [sourceCard(paper), sourceRow(paper)]) {
    const [anchor] = links(html);
    assert.match(anchor, /data-nav/);
    const href = new URL(anchor.match(/href="([^"]+)"/)[1].replaceAll('&amp;', '&'), BASE);
    assert.deepEqual(Object.fromEntries(href.searchParams), { view: 'sources', q: 'memory', page: '2', source: paper.id });
    inOrder(html, 'A-MEM', 'A-MEM 요약');
    assert.match(html, /Agentic Vault <b>/);
  }
  const pages = pagination(2, 9);
  assert.equal(links(pages).length, 9);
  for (const anchor of links(pages)) assert.match(anchor, /href="[^"]+" data-nav/);
  assert.equal(pages.match(/aria-current="page"/g).length, 1);
  assert.equal(pagination(1, 1), '');
});

test('text from the data is never read as markup', () => {
  const draft = catalog.sources[2];
  for (const html of [sourceCard(draft), sourceRow(draft), detailMarkup(catalog, draft, state(''))]) {
    assert.doesNotMatch(html, /<draft>/);
    assert.match(html, /&lt;draft&gt;/);
  }
});

test('an address gets a yes-or-no answer, a plain search does not', () => {
  const cases = {
    'https://arxiv.org/abs/2502.12110v2': ['known', '이미 참고한 자료입니다'],
    'https://www.rfc-editor.org/rfc/rfc1': ['not_found', '이 목록에는 없습니다'],
    'https://github.com/example/tool': ['cited', '카드는 없지만 저장소 문서에 나온 주소입니다'],
    'https://github.com/Technoetic/agentic-vault': ['citing', '이 목록을 만든 저장소의 주소입니다'],
    'Xu et al. 2025, arXiv:2502.12110': ['possible', '글에 든 주소나 번호는 이미 참고한 자료입니다'],
    'the tool at https://github.com/example/tool': ['cited', '카드는 없지만 글에 든 주소나 번호가 저장소 문서에 나옵니다'],
    'javascript:alert(1)': ['invalid', '알아볼 수 없는 주소입니다'],
  };
  for (const [query, expected] of Object.entries(cases)) {
    const answer = answerFor(catalog, query);
    assert.deepEqual([answer.status, answer.title], expected, query);
  }
  assert.match(answerFor(catalog, 'https://arxiv.org/abs/2502.12110').body, /data-source="arxiv:2502\.12110"/);
  assert.match(answerFor(catalog, 'https://github.com/example/tool').body, /README\.md:7[^]*관련 카드[^]*A-MEM/);
  assert.match(answerFor(catalog, 'javascript:alert(1)').body, /arXiv 2502\.12110/);
  assert.match(answerFor(catalog, 'arXiv 1901.00001').body, /새로운 자료라는 증거는 아닙니다/);
  for (const words of ['', '  ', 'A-MEM', 'memory']) assert.equal(answerFor(catalog, words), null);
});

test('a source explains itself before its identifiers: what, where used, then the original', () => {
  const html = detailMarkup(catalog, paper, state(''));
  inOrder(html, 'A-MEM', 'A-MEM 요약', '논문', '2025년 (', 'Wujiang Xu 외 3명', '어디에 썼나',
    '메모 잇기에 썼습니다.', '원문 열기', '이 카드 주소 복사', '짝 자료', '주제', '식별자', '틀린 내용 알리기');
  assert.match(html, new RegExp(STATUSES.applied.text.slice(0, 12)));
  assert.match(html, /data-copy="s\/[^"]+\/"/);
});

// Without ?plain=1 GitHub shows a Markdown file as a page and opens it at the top.
test('two quotations are open and the rest are one click away, each linked to its line', () => {
  const html = unbroken(evidenceMarkup(paper.uses[0]));
  const [open, folded] = html.split('<details>');
  assert.equal(open.match(/<blockquote>/g).length, 2);
  assert.equal(folded.match(/<blockquote>/g).length, 1);
  assert.match(folded, /인용 1곳 더 보기/);
  assert.match(open, /href="https:\/\/github\.com\/Technoetic\/agentic-vault\/blob\/a{40}\/docs\/m\.md\?plain=1#L1"[^>]*>docs\/m\.md:1 </);
});

test('a quotation of several lines names its first and last line and links to all of them', () => {
  assert.match(unbroken(evidenceMarkup(paper.uses[1])), /href="[^"]+\/docs\/r\.md\?plain=1#L9-L12"[^>]*>docs\/r\.md:9–12 </);
  assert.match(unbroken(answerFor(catalog, 'https://github.com/example/tool').body), /href="[^"]+\/README\.md\?plain=1#L7-L9"[^]*EPCIS[^<]* README\.md:7–9 </);
});

test('a mistake in the repository\'s own document is pointed out below the purpose, where there is one', () => {
  const html = useGroups(paper, state(''));
  inOrder(html, '배경 설명에 썼습니다.', '<p class="caution"><b>확인할 점</b> 문서는 제목을 &lt;i&gt;다르게&lt;/i&gt; 적었습니다.</p>', '저장소에 적힌 글 1곳');
  assert.equal(html.match(/class="caution"/g).length, 1);
});

test('an identifier that is an address is shown as the address alone', () => {
  assert.match(unbroken(detailMarkup(catalog, catalog.sources[2], state(''))), /<code>https:\/\/datatracker\.ietf\.org\/doc\/html\/rfc9846<\/code>/);
});

test('a long name breaks after a slash, not inside a word', () => {
  assert.equal(breakable('owner/tool <b>'), 'owner/<wbr>tool &lt;b&gt;');
  assert.equal(breakable('https://example.org/a/b'), 'https://example.org/<wbr>a/<wbr>b');
  const tool = { ...paper, title: 'owner/tool' };
  for (const html of [sourceCard(tool), sourceRow(tool), detailMarkup(catalog, tool, state(''))]) assert.match(html, />owner\/<wbr>tool<\/(a|h2)>/);
});

test('before quotations arrive the light list still counts them', () => {
  const light = lightCatalog(catalog).sources[0];
  assert.match(sourceCard(light), /인용 4곳/);
  assert.match(useGroups(light, state('')), /저장소에 적힌 글 3곳[^]*불러오는 중/);
});

test('the compared repositories come first in the detail', () => {
  const html = useGroups(paper, state('?plugin=bqa&compare=agentic-vault'));
  inOrder(html, 'BarcodeQA', 'Agentic Vault');
});

test('an identifier folded into another source still opens it', () => {
  assert.equal(findSource(catalog, 'https://arxiv.org/abs/2502.12110v3'), paper);
  assert.equal(findSource(catalog, 'arxiv:1901.00001'), null);
});

test('filters offer every repository, kind, status and topic from the definitions', () => {
  const html = filterFields(catalog);
  const values = key => [...html.match(new RegExp(`id="${key}-filter"[^]*?</select>`))[0].matchAll(/value="([^"]*)"/g)].map(match => match[1]);
  assert.deepEqual(values('plugin'), ['all', ...repositories.map(row => row.id), 'shared']);
  assert.deepEqual(values('kind'), ['all', ...Object.keys(KINDS)]);
  assert.deepEqual(values('status'), ['all', ...Object.keys(STATUSES)]);
  assert.deepEqual(values('tag'), ['', '데이터베이스 보안', '모델 평가']);
});

test('each narrowing is named and can be removed alone; removing all keeps the search', t => {
  t.after(() => { delete globalThis.location; });
  globalThis.location = new URL('?view=sources&q=memory&kind=paper&tag=SQL&layout=list&page=2', BASE);
  const now = state(location.search);
  const active = activeFilters(catalog, now);
  assert.deepEqual(active.map(row => row.label), ['논문', '데이터베이스 보안']);
  const hrefs = links(filterChips(active, now)).map(anchor => anchor.match(/href="([^"]+)"/)[1].replaceAll('&amp;', '&'));
  assert.deepEqual(hrefs, [
    '?view=sources&q=memory&tag=SQL&layout=list', '?view=sources&q=memory&kind=paper&layout=list', '?view=sources&q=memory&layout=list',
  ]);
});

test('the home screen asks first, then draws every repository from the definitions', async t => {
  const page = await openApp(t, { path: '', catalog });
  const html = page.app.main.innerHTML;
  inOrder(html, 'RESEARCH', '이 자료, 이미 참고했을까?', 'hero-map', 'hero-stats', 'system-grid', 'featured-grid');
  for (const { id } of repositories) assert.ok(html.includes(`href="?view=sources&plugin=${id}"`), id);
  assert.equal(html.match(/class="system-panel /g).length, repositories.length);
  page.inside('#home-search').value = ' arXiv 2502.12110 ';
  page.inside('.hero-search').dispatchEvent(new Event('submit', { cancelable: true }));
  assert.equal(location.search, '?view=sources&q=arXiv+2502.12110');
  assert.match(page.inside('#answer').innerHTML, /이미 참고한 자료입니다/);
});

test('the list layout holds more rows than the cards, and an empty result offers a way out', async t => {
  const page = await openApp(t, { path: '?view=sources', catalog });
  const count = () => page.inside('#source-results').innerHTML.match(/data-source=/g)?.length ?? 0;
  const cards = count();
  page.app.screen.change({ layout: 'list' });
  assert.equal(count(), 50);
  assert.ok(cards < 50);
  page.app.screen.change({ q: 'zzzqqq', kind: 'format' });
  assert.match(page.inside('#source-results').innerHTML, /조건에 맞는 자료가 없습니다[^]*거르기를 빼고 다시 찾기/);
});

test('a list of near misses says so, above the rows and aloud', async t => {
  const page = await openApp(t, { path: '?view=sources&q=메모 잇기 바나나', catalog });
  const note = page.inside('#partial-note');
  assert.equal(page.inside('#result-count').textContent, '1');
  assert.equal(note.hidden, false);
  assert.match(note.textContent, /모든 낱말이 든 자료는 없습니다/);
  inOrder(page.app.main.innerHTML, 'id="partial-note"', 'id="source-results"');
  await new Promise(resolve => setTimeout(resolve, 760));
  assert.match(page.inside('#result-status').textContent, /모든 낱말이 든 자료는 없습니다[^]*자료 1건/);
  for (const q of ['메모 잇기', 'zzzqqq', '']) {
    page.app.screen.change({ q });
    assert.deepEqual([note.hidden, note.textContent], [true, ''], q);
  }
});

test('an address that only stands in a document is not followed by "nothing fits"', async t => {
  const page = await openApp(t, { path: '?view=sources&q=https://github.com/example/tool', catalog });
  assert.match(page.inside('#answer').innerHTML, /저장소 문서에 나온 주소입니다/);
  assert.match(page.inside('#source-results').innerHTML, /카드로 만든 자료는 없습니다/);
});

test('the about page says what has no card, how much of it there is, and that it can be looked up', () => {
  inOrder(aboutMarkup(catalog), '카드 없이 문서에만 나온 주소', '취약점 번호', '이제 열리지 않는 주소', '이름만 적힌', '1건 있습니다', '몇째 줄');
});

test('the plain list of everything is one link away: without scripts, on the about page and at the foot', async () => {
  const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  assert.match(html.match(/<main[^]*?<\/main>/)[0], /<noscript>[^]*href="\.\/s\/"[^]*<\/noscript>/);
  assert.match(html.match(/<footer[^]*?<\/footer>/)[0], /href="\.\/s\/"/);
  assert.match(aboutMarkup(catalog).split('id="about-data"')[1], /내려받기와 알리기[^]*href="\.\/s\/"/);
});

test('the page works before and without scripts, and allows nothing from outside', async () => {
  const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  const policy = html.match(/http-equiv="Content-Security-Policy"\s+content="([^"]+)"/)[1];
  for (const rule of ["default-src 'self'", "script-src 'self'", "connect-src 'self'", "object-src 'none'"]) assert.ok(policy.includes(rule), rule);
  assert.doesNotMatch(policy, /frame-ancestors|unsafe/);
  assert.match(html, /<html lang="ko">/);
  assert.match(html, /<meta name="data-id" content="__DATA_ID__">/);
  assert.match(html.match(/<noscript>[^]*?<\/noscript>/)[0], /catalog\.json[^]*catalog\.csv/);
  assert.doesNotMatch(html, /\sstyle="|\son[a-z]+="/);
  inOrder(html, 'class="skip-link"', '<main', '<footer');
  for (const property of ['og:title', 'og:description', 'og:url', 'og:image']) assert.ok(html.includes(`property="${property}"`), property);
});

test('screens written as text carry no inline style, which the policy would drop', async t => {
  const page = await openApp(t, { path: '', catalog });
  for (const path of ['?view=atlas', '?view=sources', '?view=about', '?view=sources&source=arxiv:2502.12110']) {
    page.follow(path);
    assert.doesNotMatch(page.app.main.markup() + page.dialog.innerHTML, /\sstyle="/, path);
  }
});
