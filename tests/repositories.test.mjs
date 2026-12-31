// Every place that shows the citing repositories shows the ones defined in src/core/repositories.mjs.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import { filterSources } from '../src/core/catalog.mjs';
import { OWNER, repositories, repositoryURL } from '../src/core/plugins.mjs';
import { aboutMarkup } from '../src/screens/about.mjs';
import { mapMarkup } from '../src/screens/atlas.mjs';
import { comparisonOptions } from '../src/screens/library.mjs';
import { SITE, escapeHTML, pluginTone, reportURL } from '../src/screens/util.mjs';
import { TONES } from '../src/visuals/orbits.mjs';
import { openApp } from './fixtures/fake-browser.mjs';

const read = path => readFile(new URL(`../${path}`, import.meta.url), 'utf8');
const catalog = JSON.parse(await read('data/catalog.json'));
const ids = rows => rows.map(row => row.id);
const cites = plugin => source => source.uses.some(use => use.plugin === plugin);

test('the data was read from a pinned version of each repository and of no other', () => {
  assert.deepEqual(Object.keys(catalog.snapshots).sort(), ids(repositories).sort());
  for (const { id } of repositories) {
    const { commit, url } = catalog.snapshots[id];
    assert.equal(url, `${repositoryURL(id)}/tree/${commit}`);
  }
});

test('no name and no style belongs to two repositories', () => {
  const owner = new Map();
  for (const { id, label, slug, former } of repositories) {
    for (const name of [id, label, slug, ...former].map(text => text.toLowerCase())) {
      assert.equal(owner.get(name) ?? id, id, name);
      owner.set(name, id);
    }
  }
  assert.equal(new Set(repositories.map(row => row.css)).size, repositories.length);
});

test('the map has a labelled hub for each repository, in a colour of its own', async () => {
  const map = mapMarkup();
  assert.match(map, /class="map-hub hub-sc"[^>]*><b>Semantic<br>Checker<\/b>/);
  assert.equal(catalog.snapshots['semantic-crosscheck'].name, 'Semantic Checker');
  assert.match(map, /class="map-hub hub-ack"[^>]*><b>CLI Kit<\/b>/, 'CLI Kit fits on one line');
  const [tokens, base, styles] = await Promise.all(['tokens', 'base', 'constellation'].map(name => read(`styles/${name}.css`)));
  const token = name => {
    const value = tokens.match(new RegExp(`${name}: ([^;]+);`))[1];
    return value.startsWith('var(') ? token(value.slice(4, -1)) : value;
  };
  const hubs = [...map.matchAll(/<div class="map-hub hub-([\w-]+)" data-plugin="([^"]+)" data-tone="(\d)"[^>]*><b>(.*?)<\/b>/g)];
  assert.deepEqual(hubs.map(([, css, id, tone, name]) => [css, id, Number(tone), name.replaceAll('<br>', ' ')]),
    repositories.map(({ id, css, heading }) => [css, id, pluginTone(id), escapeHTML(heading.join(' '))]));
  for (const { id } of repositories) {
    const tone = pluginTone(id);
    assert.equal(TONES[id], token(`--tone-${tone}`), `${id} on the canvas and in the styles`);
    assert.ok(base.includes(`[data-tone="${tone}"] { --tone: var(--tone-${tone}); }`), id);
  }
  assert.equal(new Set(Object.values(TONES)).size, repositories.length);
  for (const [, css] of styles.matchAll(/\.hub-([\w-]+)/g)) assert.ok(repositories.some(row => row.css === css), `.hub-${css} is the style of no repository`);
  assert.match(styles, /\.hub-bqa b \{[^}]*text-transform: none/, 'BarcodeQA is written with its own capitals');
  assert.match(styles, /\.hub-ack b \{[^}]*text-transform: none/, 'CLI Kit is written with its own capitals');
});

test('the about page counts the repositories and says which version of each was read', () => {
  const [{ id: late }, ...others] = repositories;
  const status = { repositories: Object.fromEntries([[late, { latest: 'v99.0.0', behind: true }], ...others.map(({ id }) => [id, { latest: 'v0.0.1', behind: false }])]) };
  const html = aboutMarkup(catalog, status);
  const counts = [...html.matchAll(/저장소 (\d+)곳/g)].map(match => Number(match[1]));
  assert.ok(counts.length && counts.every(count => count === repositories.length), `${counts}`);
  const rows = html.match(/id="snapshot-rows">([^]*?)<\/tbody>/)[1].match(/<tr>[^]*?<\/tr>/g);
  assert.equal(rows.length, repositories.length);
  for (const [at, { id, label }] of repositories.entries()) {
    const { version, commit, url } = catalog.snapshots[id];
    for (const part of [`href="${repositoryURL(id)}"`, escapeHTML(label), `>${version}<`, `href="${url}"`, commit.slice(0, 7)]) {
      assert.ok(rows[at].includes(part), `${id}: ${part}`);
    }
    assert.equal(rows[at].includes('v99.0.0'), id === late, `${id}: newer version`);
  }
});

test('every page ends with links to the repositories and to the form for mistakes', async t => {
  const page = await read('index.html');
  for (const id of ['footer-repositories', 'footer-report']) assert.ok(page.includes(`id="${id}"`), id);
  await openApp(t, { path: '?view=about', catalog });
  const links = id => [...document.querySelector(`#${id}`).innerHTML.matchAll(/<a [^>]*href="([^"]+)"[^>]*>(.*?) <span/g)].map(match => match.slice(1));
  assert.deepEqual(links('footer-repositories'), repositories.map(({ id, label }) => [repositoryURL(id), escapeHTML(label)]));
  assert.deepEqual(links('footer-report').map(([href]) => href), [SITE, escapeHTML(reportURL())]);
});

test('a repository answers to its name, its address and its former names', () => {
  for (const { id, label, slug, former } of repositories) {
    const address = repositoryURL(id);
    // A repository that another one cites has a card too, and that card comes first.
    const card = catalog.sources.filter(source => source.keys.includes(`github:${OWNER}/${slug}`.toLowerCase()));
    const cited = filterSources(catalog, { plugin: id });
    assert.ok(cited.length, id);
    const addresses = former.filter(name => !name.includes(' ')).map(name => `https://github.com/${OWNER}/${name}`);
    for (const name of [id, label, slug, address, `${address}/tree/main/docs`, ...former, ...addresses]) {
      const found = ids(filterSources(catalog, { query: name }));
      assert.deepEqual(found.slice(0, card.length), ids(card), name);
      assert.deepEqual([...found].sort(), ids([...new Set([...card, ...cited])]).sort(), name);
    }
  }
});

// Written out: a loop over the definitions would not notice that somebody took a name out of them.
test('links made under a name that was public once still open that repository', () => {
  const names = { 'pg-traceability': 'epcis', 'agentic-vault-prompt-router': 'decision-router', 'agentic-vault-decision-router': 'decision-router' };
  for (const [name, id] of Object.entries(names)) {
    const [other] = repositories.filter(row => row.id !== id);
    const cited = ids(filterSources(catalog, { plugin: id }));
    assert.ok(cited.length, id);
    assert.deepEqual(ids(filterSources(catalog, { plugin: name })), cited, name);
    assert.deepEqual(ids(filterSources(catalog, { query: `https://github.com/${OWNER}/${name}` })), ids(filterSources(catalog, { query: repositoryURL(id) })), name);
    assert.deepEqual(ids(filterSources(catalog, { plugin: other.id, compare: name })), ids(filterSources(catalog, { plugin: other.id, compare: id })), name);
  }
});

test('any two repositories can be compared, and the number shown is the number listed', () => {
  const pairs = [...comparisonOptions(catalog.sources).matchAll(/data-pair="([^",]+),([^"]+)"[^]*?<strong>(\d+)/g)].map(match => match.slice(1));
  const wanted = repositories.flatMap(({ id }, at) => repositories.slice(at + 1).map(other => `${id} ${other.id}`));
  assert.deepEqual(pairs.map(([a, b]) => `${a} ${b}`), wanted);
  for (const [a, b, count] of pairs) {
    const both = filterSources(catalog, { plugin: a, compare: b });
    assert.equal(both.length, Number(count), `${a} and ${b}`);
    assert.deepEqual(both, filterSources(catalog, { plugin: a }).filter(cites(b)));
    assert.deepEqual(filterSources(catalog, { plugin: b, compare: a }), both);
  }
});

const folder = new URL('../.github/ISSUE_TEMPLATE/', import.meta.url);
const forms = (await readdir(folder).catch(() => [])).filter(name => name.endsWith('.yml') && name !== 'config.yml');
test('a form that asks for the repository offers all of them', { skip: forms.length ? false : 'there is no issue form' }, async () => {
  for (const name of forms) {
    const text = await readFile(new URL(name, folder), 'utf8');
    const offered = repositories.filter(({ label }) => text.includes(label));
    assert.ok([0, repositories.length].includes(offered.length), `${name} offers only ${offered.map(row => row.label)}`);
  }
});
