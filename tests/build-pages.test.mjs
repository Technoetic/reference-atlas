import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { sourcePath } from '../src/core/slug.mjs';
import { assertLinks } from '../scripts/pages/audit.mjs';
import { SITE } from '../scripts/pages/site.mjs';
import { Site, sampleCatalog } from './build-fixture.mjs';

const pageOf = id => `${sourcePath(id)}index.html`;
// The places where a line may break are not part of what is read.
const published = async (site, id) => (await site.published(pageOf(id), 'utf8')).replaceAll('<wbr>', '');
const AMEM = 'arxiv:2502.12110';
const TOOL = 'github:owner/tool';

test('a source page says what the source is, where it was used and how to get on', async t => {
  const site = await Site.create(t);
  const manifest = await site.build();
  const html = await published(site, AMEM);
  const image = Site.asset(manifest, 'media/amem.webp');
  for (const expected of [
    '<html lang="ko">',
    '<title>A-MEM · Reference Atlas</title>',
    '<meta name="description" content="기억을 스스로 엮는 방법을 제안한 논문">',
    `<link rel="canonical" href="${SITE}s/arxiv-2502.12110/">`,
    `<meta property="og:image" content="${SITE}${image}">`,
    '<meta name="twitter:card" content="summary_large_image">',
    `<img src="../../${image}" alt="설명을 돕는 생성 그림"`,
    '2025년 (첫 공개판이 나온 해)',
    '<blockquote>A-MEM · 노트 연결</blockquote>',
    '>docs/references.md:1<span',
    'href="https://arxiv.org/abs/2502.12110"',
    `href="../../${sourcePath(TOOL)}"`,
    'href="../../?view=sources&amp;tag=%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8+%EA%B8%B0%EC%96%B5%C2%B7%EA%B2%80%EC%83%89"',
    'href="../../?view=sources&amp;source=arxiv%3A2502.12110"',
    '인용은 코드 도입이나 성능 재현의 증거가 아닙니다.',
    '틀린 내용 알리기',
    '>앱에서 보기</a>',
    '<p>요약과 쓰임 설명은 AI 모델이 썼고 틀릴 수 있으니 인용문과 원문을 먼저 믿으세요. 요약, 쓰임 설명, 그림은 MIT 조건으로',
    'href="https://github.com/Technoetic/reference-atlas/blob/main/docs/data.md#terms"',
  ]) assert.ok(html.includes(expected), expected);
});

test('a quotation of several lines and a mistake in the document are shown as in the app', async t => {
  const site = await Site.create(t);
  const catalog = sampleCatalog();
  const [use] = catalog.sources[0].uses;
  use.caution = '문서는 제목을 <i>다르게</i> 적었습니다.';
  use.evidence[0].lineEnd = 4;
  await site.writeCatalog(catalog);
  await site.build();
  const html = await published(site, AMEM);
  assert.match(html, /href="[^"]+\/docs\/references\.md\?plain=1#L1-L4"[^>]*>docs\/references\.md:1–4<span/);
  const caution = '<p class="caution"><b>확인할 점</b> 문서는 제목을 &lt;i&gt;다르게&lt;/i&gt; 적었습니다.</p>';
  assert.ok(html.indexOf(use.purpose) < html.indexOf(caution) && html.indexOf(caution) < html.indexOf('<blockquote'), 'between the purpose and the quotations');
  assert.doesNotMatch(await site.published(pageOf(TOOL), 'utf8'), /class="caution"/);
});

test('other names hold names, and every number and address stands once among the identifiers', async t => {
  const site = await Site.create(t);
  const catalog = sampleCatalog();
  const [source] = catalog.sources;
  source.keys = [source.id, 'url:https://example.org/paper', 'name:a mem'];
  source.aliases = ['A-MEM', 'Agentic Memory', '2502.12110', 'https://example.org/paper', 'https://example.org/code'];
  delete source.related; // Most sources have none.
  await site.writeCatalog(catalog);
  await site.build();
  const html = await site.published(pageOf(AMEM), 'utf8');
  const items = id => [...html.split(`<h2 id="${id}">`)[1].split('</section>')[0].matchAll(/<li>(.*?)<\/li>/g)].map(match => match[1].replace(/<[^>]+>/g, ''));
  assert.deepEqual(items('aliases'), ['Agentic Memory']);
  assert.deepEqual(items('keys'), [source.id, 'https://example.org/paper', 'https://example.org/code']);
});

test('text from outside cannot become markup or script', async t => {
  const site = await Site.create(t);
  await site.build();
  const html = await site.published(pageOf(TOOL), 'utf8');
  assert.doesNotMatch(html, /<img|<b>other/);
  const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)];
  assert.equal(scripts.length, 1);
  assert.match(scripts[0][0], /^<script type="application\/ld\+json">/);
  const { name, mainEntity } = JSON.parse(scripts[0][1]);
  const [, { title }] = sampleCatalog().sources;
  assert.equal(name, title);
  assert.equal(mainEntity['@type'], 'SoftwareSourceCode');
  assert.equal(mainEntity.datePublished, undefined, 'an unknown year is left out');
  assert.ok(html.includes('<dd>적지 않음 (계속 바뀌는 문서이거나 확인하지 못함)</dd>'));
});

test('a source without its own picture claims none', async t => {
  const site = await Site.create(t);
  await site.build();
  const html = await site.published(pageOf(TOOL), 'utf8');
  assert.doesNotMatch(html, /og:image|<figure/);
  assert.match(html, /<meta name="twitter:card" content="summary">/);
});

test('sources that cannot be published correctly stop the build', async t => {
  const site = await Site.create(t);
  const broken = async (change, message) => {
    const catalog = sampleCatalog();
    change(catalog.sources);
    await site.writeCatalog(catalog);
    await assert.rejects(site.build(), message);
  };
  await broken(rows => { rows[1].id = 'arxiv:2502-12110'; rows[0].id = 'arxiv 2502-12110'; }, /share the address/);
  await broken(rows => { rows[1].url = 'javascript:alert(1)'; }, /Not a web address/);
  await broken(rows => { rows[0].summary = ' '; }, /No title or summary/);
});

test('the sitemap and the plain list lead to every source page', async t => {
  const site = await Site.create(t);
  await site.build();
  const sitemap = await site.published('sitemap.xml', 'utf8');
  const list = await site.published('s/index.html', 'utf8');
  for (const id of [AMEM, TOOL]) {
    assert.ok(sitemap.includes(`<loc>${SITE}${sourcePath(id)}</loc><lastmod>2026-12-25</lastmod>`));
    assert.ok(list.includes(`href="${sourcePath(id).slice(2)}"`));
  }
  for (const address of ['', '?view=about', '?view=sources']) assert.ok(sitemap.includes(`<loc>${SITE}${address}</loc>`));
});

test('the 404 page works at any depth and shares the page style', async t => {
  const site = await Site.create(t);
  const manifest = await site.build();
  const html = await site.published('404.html', 'utf8');
  assert.ok(html.includes(`href="/reference-atlas/${Site.asset(manifest, 'styles/page.css')}"`));
  assert.match(html, /href="\/reference-atlas\/"/);
  assert.match(html, /href="\/reference-atlas\/\?view=sources"/);
  assert.doesNotMatch(html, /(?:href|src)="(?!\/|#|data:)/, 'a relative address would break below the root');
});

test('the menu says the same as in the app', async t => {
  const site = await Site.create(t);
  await site.build();
  const menu = html => {
    const nav = html.match(/<nav\b[^]*?<\/nav>/)[0];
    return [...nav.matchAll(/<a href="[^"]*\?view=(\w+)"[^>]*>([^<]+)<\/a>/g)].map(match => match.slice(1, 3));
  };
  const app = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  assert.deepEqual(menu(app), [['atlas', '연구 지도'], ['sources', '출처 탐색']]);
  for (const path of ['404.html', 's/index.html', pageOf(AMEM)]) {
    assert.deepEqual(menu(await site.published(path, 'utf8')), menu(app), path);
  }
});

test('a dead link in any generated page is reported', () => {
  const files = new Map([['index.html', ''], ['s/a/index.html', '<a href="../../?view=about">ok</a><a class="x" href="../b/">gone</a>']]);
  assert.throws(() => assertLinks(files), /s\/a\/index\.html -> \.\.\/b\//);
  files.set('s/b/index.html', '<img src="../../x.webp">');
  assert.throws(() => assertLinks(files), /x\.webp/);
  files.set('x.webp', '');
  assertLinks(files);
});

test('page.css uses only colours and sizes that tokens.css defines', async () => {
  const [tokens, page] = await Promise.all(['tokens', 'page'].map(name =>
    readFile(new URL(`../styles/${name}.css`, import.meta.url), 'utf8')));
  const used = new Set([...page.matchAll(/var\((--[a-z-]+)/g)].map(match => match[1]));
  assert.ok(used.size > 5);
  assert.deepEqual([...used].filter(name => !tokens.includes(`${name}:`)), []);
});
