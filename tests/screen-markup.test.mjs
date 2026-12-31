import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { KINDS, REASONS, STATUSES } from '../src/core/labels.mjs';
import { repositories } from '../src/core/plugins.mjs';
import { filterSources } from '../src/core/catalog.mjs';
import { WITHOUT_CARD, aboutMarkup } from '../src/screens/about.mjs';
import { answerFor } from '../src/screens/answer.mjs';
import { sourceCard, sourceRow } from '../src/screens/cards.mjs';
import { detailMarkup, evidenceMarkup, findSource, useGroups } from '../src/screens/detail.mjs';
import { activeFilters, filterChips, filterFields, pagination } from '../src/screens/library.mjs';
import { AI_NOTE, breakable, catalogKindCounts, readState } from '../src/screens/util.mjs';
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
    'https://github.com/example/tool': ['cited', '카드는 없지만 저장소에 나온 주소나 번호입니다'],
    'Xu et al. 2025, arXiv:2502.12110': ['possible', '글에 든 주소나 번호는 이미 참고한 자료입니다'],
    'the tool at https://github.com/example/tool': ['cited', '카드는 없지만 글에 든 주소나 번호가 저장소에 나옵니다'],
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
  for (const words of ['', '  ', 'memory']) assert.equal(answerFor(catalog, words), null);
});

const NAMED = '이름이 같거나 비슷한 자료가 있습니다 — 같은 것인지 확인하세요';
test('a name gets an answer too, and a word that only stands in names does not', () => {
  const cases = {
    'A-MEM': ['possible', NAMED],
    amem: ['possible', NAMED],
    'a mem': ['possible', NAMED],
    'wujiangxu/a-mem': ['known', '이미 참고한 자료입니다'],
    'Example Tool': ['cited', '카드는 없지만 저장소에 나온 자료입니다'],
    'Example Tool: A Longer Title': ['cited', '카드는 없지만 저장소에 나온 자료입니다'],
  };
  for (const [query, expected] of Object.entries(cases)) {
    const answer = answerFor(catalog, query);
    assert.deepEqual([answer?.status, answer?.title], expected, query);
  }
  assert.match(unbroken(answerFor(catalog, 'Example Tool').body), /README\.md:7–9/);
  for (const words of ['Paper', 'code', '메모 잇기', 'zzzqqq']) assert.equal(answerFor(catalog, words), null, words);
  const missed = answerFor(catalog, '메모 잇기 바나나', { partial: true });
  assert.deepEqual([missed.status, missed.title], ['not_found', '이 이름이나 말과 다 맞는 자료는 없습니다']);
  assert.match(missed.body, /새로운 자료라는 증거는 아닙니다\. 아래는 일부 낱말만 맞는 자료입니다\./);
});

test('of many cards with the same name three are listed, and a name that is a common word asks for none', () => {
  const [, tool, ...others] = sampleCatalog().sources;
  const named = { ...catalog, sources: others.slice(0, 5).map(source => ({ ...source, title: 'Same Name' })) };
  assert.equal(answerFor(named, 'same name').body.match(/data-source=/g).length, 3);
  const python = { ...tool, id: 'github:betacal/python', keys: ['github:betacal/python'], title: 'betacal/python', summary: '보정 도구' };
  const about = others.slice(0, 5).map(source => ({ ...source, summary: 'Python으로 만든 도구' }));
  assert.equal(answerFor({ ...catalog, sources: [python, ...others] }, 'python')?.status, 'possible');
  assert.equal(answerFor({ ...catalog, sources: [python, ...about] }, 'python'), null);
});

test('the address or the name of one of the six repositories says what the list below holds', () => {
  const own = { ...paper, id: 'github:technoetic/agentic-vault', keys: ['github:technoetic/agentic-vault'], title: 'Technoetic/agentic-vault', aliases: ['agentic-vault'] };
  const withOwn = { ...catalog, sources: [...catalog.sources, own] };
  const ask = (atlas, query) => answerFor(atlas, query, filterSources(atlas, { query }));
  for (const query of ['https://github.com/Technoetic/agentic-vault', 'Technoetic/agentic-vault', 'Agentic Vault']) {
    assert.match(ask(withOwn, query).body, /<\/ul><p>아래는 ‘Agentic Vault’ 저장소의 카드와 이 저장소가 참고한 자료입니다\.<\/p>$/, query);
  }
  for (const query of ['https://arxiv.org/abs/2502.12110', 'A-MEM']) assert.doesNotMatch(ask(withOwn, query).body, /저장소가 참고한/, query);
  const cases = { 'https://github.com/Technoetic/bqa': '주소', 'Technoetic/agentic-vault': '주소', BarcodeQA: '이름', 'agentic-vault': '이름' };
  for (const [query, word] of Object.entries(cases)) {
    const { status, title, body } = ask(catalog, query);
    assert.deepEqual([status, title], ['citing', `이 목록을 만든 저장소의 ${word}입니다`], query);
    assert.match(body, /^<p>아래는 ‘(BarcodeQA|Agentic Vault)’ 저장소가 참고한 자료입니다\.<\/p>$/);
  }
  const named = { ...catalog, sources: [...catalog.sources, { ...paper, id: 'x', keys: ['x'], title: 'BarcodeQA notes' }] };
  assert.match(ask(named, 'BarcodeQA').body, /참고한 자료입니다\. 이름에 맞는 자료를 먼저 보여 줍니다\./);
});

test('a source explains itself before its identifiers: what, where used, then the original', () => {
  const html = detailMarkup(catalog, paper, state(''));
  inOrder(html, 'A-MEM', 'A-MEM 요약', '논문', '2025년 (', 'Wujiang Xu 외 3명', '어디에 썼나',
    '메모 잇기에 썼습니다.', '<aside', '원문 열기', '이 카드 주소 복사', '짝 자료', '주제', '식별자', '틀린 내용 알리기');
  assert.match(html, new RegExp(STATUSES.applied.text.slice(0, 12)));
  assert.match(html, /data-copy="s\/[^"]+\/"/);
});

test('a source says last who wrote its summary, in the words of its own page', () => {
  inOrder(detailMarkup(catalog, paper, state('')), '</aside>', '인용한 기록입니다', AI_NOTE, '설명을 돕는 생성 그림', '</article>');
});

test('in one column the original is one step below the summary, and only one of its two links exists for the keyboard', async () => {
  const html = detailMarkup(catalog, paper, state(''));
  inOrder(html, 'A-MEM 요약', '<p class="detail-open"><a class="button button-lime"', '원문 열기', '어디에 썼나', '<div class="detail-actions"><a class="button button-lime"');
  const css = await readFile(new URL('../styles/detail.css', import.meta.url), 'utf8');
  const [wide, narrow] = css.split('@media (max-width: 900px)');
  assert.match(wide, /\.detail-open \{ display: none; \}/);
  assert.doesNotMatch(wide, /\.detail-actions > \.button-lime/);
  assert.match(narrow, /\.detail-open \{ display: grid;/);
  assert.match(narrow, /\.detail-actions > \.button-lime \{ display: none; \}/);
  assert.doesNotMatch(detailMarkup(catalog, { ...paper, url: null }, state('')), /원문 열기|detail-open/);
});

test('English is marked as English and each screen starts with a Korean name', async t => {
  const english = 'data-source="arxiv:2502.12110" lang="en">A-MEM</a>';
  for (const html of [sourceCard(paper), sourceRow(paper), answerFor(catalog, 'A-MEM').body]) assert.ok(html.includes(english));
  const korean = { ...paper, title: '바코드 안내서', uses: [{ ...paper.uses[0], evidence: [{ ...paper.uses[0].evidence[0], excerpt: 'Notes are linked.' }, paper.uses[0].evidence[1]] }] };
  assert.doesNotMatch(sourceRow(korean), /lang=/);
  const detail = detailMarkup(catalog, korean, state(''));
  assert.match(detail, /<h2 id="detail-title" tabindex="-1">바코드 안내서/);
  assert.match(detail, /<blockquote lang="en">Notes are linked\.<\/blockquote>[^]*<blockquote>인용 2</);
  assert.match(detailMarkup(catalog, paper, state('')), /<h2 id="detail-title" tabindex="-1" lang="en">A-MEM/);
  const page = await openApp(t, { path: '', catalog });
  for (const [path, name] of [['?view=atlas', '연구 지도'], ['?view=sources', '출처 탐색'], ['?view=about', '안내']]) {
    page.follow(path);
    const html = page.app.main.innerHTML;
    assert.match(html, new RegExp(`<h1><span class="sr-only">${name}</span> <span lang="en">[^]*</span></h1>`), path);
    for (const [line] of html.matchAll(/<p class="eyebrow"[^>]*>(?:<span[^>]*>)?/g)) assert.match(line, /lang="en"/, path);
  }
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

test('on paper the first row of repositories is low enough for the first sheet', async () => {
  const css = await readFile(new URL('../styles/print.css', import.meta.url), 'utf8');
  assert.match(css, /\.system-grid \{ grid-template-columns: repeat\(3,/);
  assert.match(css, /\.system-icon \{ display: none; \}/);
  assert.match(css, /\.hero \{ display: block; min-height: 0; \}/);
});

test('every colour of a repository has a dark one for paper', async () => {
  const [screen, paper] = (await readFile(new URL('../styles/tokens.css', import.meta.url), 'utf8')).split('@media print');
  const tones = [...screen.matchAll(/--tone-\d+: (?:var\((--[\w-]+)\)|#\w+);/g)].map(match => match[1] ?? match[0].split(':')[0]);
  assert.ok(tones.length >= repositories.length);
  for (const name of tones) {
    const [, colour] = paper.match(new RegExp(`${name}: #(\\w{6});`)) ?? assert.fail(`${name} has no colour for paper`);
    assert.ok(Math.max(...colour.match(/../g).map(part => parseInt(part, 16))) < 0xa0, `${name} is too light for paper`);
  }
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

test('the home screen pairs the introduction with the map and links each repository from its card', async t => {
  const page = await openApp(t, { path: '', catalog });
  const html = page.app.main.innerHTML;
  inOrder(html, 'RESEARCH', 'hero-description', 'hero-map', 'hero-stats', 'system-grid', 'featured-grid');
  assert.doesNotMatch(html, /<form\b|home-search|hero-search|전체 자료 둘러보기/);
  for (const { id, route = id } of repositories) assert.ok(html.includes(`href="?view=sources&plugin=${route}"`), id);
  assert.equal(html.match(/class="system-panel /g).length, repositories.length);
  const panels = [...html.matchAll(/<a class="system-panel [^"]*"[^>]*href="\?view=sources&(?:amp;)?plugin=([^"&]+)"[\s\S]*?<div class="system-bottom">([\s\S]*?)<\/div>/g)];
  assert.equal(panels.length, repositories.length);
  for (const [, route, bottom] of panels) {
    const id = state('?plugin=' + route).plugin;
    const items = [...bottom.matchAll(/<span><b>[\s\S]*?data-countup-target="(\d+)"[\s\S]*?<\/b>\s*([^<]+)<\/span>/g)]
      .map(([, value, label]) => [Number(value), label.trim()]);
    const expected = catalogKindCounts(catalog, id);
    assert.deepEqual(items, [
      [expected.papers, '논문'],
      [expected.openSource, '코드'],
      [expected.formats, '표준'],
      [expected.articles, '문서'],
    ], id);
  }
  assert.match(html, /href="\?view=sources" data-nav>전체 자료 보기/);
});

test('the library opens without a search form and saved lookup links still work', async t => {
  const page = await openApp(t, { path: '', catalog });
  page.follow('?view=sources');
  assert.doesNotMatch(page.app.main.innerHTML, /<form\b|source-search|search-form|search-help/);
  assert.match(page.app.main.innerHTML, /id="filters"/);
  page.follow('?view=sources&q=arXiv+2502.12110');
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
  assert.match(page.inside('#source-results').innerHTML, /조건에 맞는 자료가 없습니다[^]*필터를 지우고 다시 찾기/);
});

test('a list of near misses says so, above the rows and aloud', async t => {
  const page = await openApp(t, { path: '?view=sources&q=메모 잇기 바나나', catalog });
  const line = () => ['label', 'count', 'context'].map(part => page.inside(`#result-${part}`).textContent);
  assert.deepEqual(line(), ['일부 낱말이 맞는 자료 ', '1', '']);
  assert.match(page.inside('#answer').innerHTML, /data-status="not_found"><h2>이 이름이나 말과 다 맞는 자료는 없습니다<\/h2>/);
  inOrder(page.app.main.innerHTML, 'id="answer"', 'id="result-label"', 'id="result-count"', 'id="source-results"');
  await new Promise(resolve => setTimeout(resolve, 760));
  assert.match(page.inside('#result-status').textContent, /모든 낱말이 든 자료는 없습니다[^]*자료 1건/);
  for (const q of ['메모 잇기', 'zzzqqq', '']) {
    page.app.screen.change({ q });
    assert.equal(line()[0], '', q);
    assert.equal(page.inside('#answer').innerHTML, '', q);
  }
});

test('a name that stands in a document is answered above the cards and not repeated below them', async t => {
  const withTool = sampleCatalog();
  for (const source of withTool.sources.slice(2, 6)) source.summary = 'Tool for tests';
  const page = await openApp(t, { path: '?view=sources&q=Example Tool', catalog: withTool });
  assert.match(page.inside('#answer').innerHTML, /저장소에 나온 자료입니다[^]*Example Tool/);
  assert.equal(page.inside('#cited-group').innerHTML, '');
  // A plain search still lists such rows below the cards.
  page.app.screen.change({ q: 'Tool' });
  assert.equal(page.inside('#answer').innerHTML, '');
  assert.match(page.inside('#cited-group').innerHTML, /Example Tool/);
});

test('a round of additions that is no longer kept says so and leads to the last ones', async t => {
  const page = await openApp(t, { path: '?view=sources&release=2020-01-02-787-v0.60.0', catalog });
  assert.match(page.inside('#filter-chips').innerHTML, /지난 회차/);
  assert.match(page.inside('#source-results').innerHTML, /<h3>이 회차의 기록은 더 이상 남아 있지 않습니다\.<\/h3>[^]*href="\?view=sources&release=recent&sort=recent"[^>]*>최근 등록</);
  page.app.screen.change({ release: 'recent' });
  assert.match(page.inside('#filter-chips').innerHTML, /최근 등록/);
  assert.doesNotMatch(page.inside('#source-results').innerHTML, /이 회차의 기록/);
});

test('an address that only stands in a document is not followed by "nothing fits"', async t => {
  const page = await openApp(t, { path: '?view=sources&q=https://github.com/example/tool', catalog });
  assert.match(page.inside('#answer').innerHTML, /저장소에 나온 주소나 번호입니다/);
  assert.match(page.inside('#source-results').innerHTML, /카드로 만든 자료는 없습니다/);
});

test('the about page says what has no card, how much of it there is, and that it can be looked up', () => {
  assert.deepEqual(Object.keys(WITHOUT_CARD).sort(), Object.keys(REASONS).sort());
  const rows = (reason, count) => Array.from({ length: count }, () => ({ reason }));
  const html = aboutMarkup({ ...catalog, cited: [...rows('part', 3), ...rows('vulnerability', 12), ...rows('gone', 2), ...rows('front', 1)] });
  inOrder(html, '카드 없이 나온 곳만 적은 주소와 번호', '다음 18건은 카드를 만들지 않았습니다: 취약점 번호 12건, 카드가 있는 자료에 딸린 쪽과 개별 공지 3건, 그 밖의 것 3건.', '몇째 줄', '이 기준을 정하기 전에');
  assert.match(aboutMarkup({ ...catalog, cited: rows('part', 4) }), /다음 4건은 카드를 만들지 않았습니다: 카드가 있는 자료에 딸린 쪽과 개별 공지 4건\./);
  inOrder(aboutMarkup(catalog), 'AI 모델이 저장소의 인용 줄과 자료 소개를 읽고 썼습니다.', '그림의 이름입니다.');
});

test('the citing repositories are called one thing, and a filter is called a filter', async t => {
  const page = await openApp(t, { path: '?view=atlas', catalog });
  assert.match(page.app.main.innerHTML, /저장소 일곱 곳이 참고한 논문과 오픈소스, 공식 문서\./);
  for (const path of ['?view=atlas', '?view=sources&kind=paper&tag=SQL', '?view=about']) {
    page.follow(path);
    assert.doesNotMatch(page.app.main.markup(), /프로젝트|거르기|걸[림린]|공통 참조/, path);
  }
});

test('the main navigation links to the map and library, with help still available at the foot', async () => {
  const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  const nav = html.match(/<nav class="main-nav"[^]*?<\/nav>/)[0];
  assert.deepEqual(links(nav).map(a => a.match(/href="([^"]+)"/)[1]), ['?view=atlas', '?view=sources']);
  assert.match(html.match(/<footer[^]*?<\/footer>/)[0], /href="\?view=about" data-nav>안내/);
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
