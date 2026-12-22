import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { filterSources, findMatches, releaseId, sourcePage } from '../src/core/catalog.mjs';
import { PLUGINS } from '../src/core/plugins.mjs';
import { releases } from '../src/core/release-index.mjs';
import { validateCatalog } from '../src/core/validation.mjs';
import { comparisonOptions, evidenceGroups } from '../src/screens/library.mjs';
import { mapMarkup } from '../src/screens/atlas.mjs';
import { catalogStats, routeURL } from '../src/screens/util.mjs';
import { Constellation } from '../src/visuals/constellation.mjs';
import { TONES } from '../src/visuals/orbits.mjs';

const catalog = validateCatalog(JSON.parse(await readFile(new URL('../data/catalog.json', import.meta.url))));
const plugin = 'epcis';
const repository = 'https://github.com/Technoetic/EPCIS-CBV';
const paper = 'doi:10.1016/s0268-4012(03)00066-5';
const items = filterSources(catalog, { plugin });
const current = catalog.snapshots[plugin].version === 'v0.7.0';

test('the six map hubs, colours, legend links and registry agree', () => {
  const axes = Object.keys(PLUGINS);
  assert.equal(axes.length, 6);
  assert.deepEqual(Object.keys(catalog.snapshots), axes);
  assert.deepEqual(Object.keys(TONES), axes);
  assert.equal(new Set(Object.values(TONES)).size, axes.length);
  const html = mapMarkup();
  for (const id of axes) {
    assert.ok(html.includes(`data-plugin="${id}"`));
    assert.ok(html.includes(`href="?view=sources&plugin=${id}"`));
  }
  assert.ok(html.includes('href="?view=sources&plugin=shared"'));
  // Even when more shared sources exist than there are slots on a phone,
  // each axis with non-shared sources keeps its own colour in the sample.
  const select = cap => Constellation.prototype.selectSources.call(Constellation.prototype, catalog.sources, cap);
  for (const cap of [6, 30, 300]) {
    const sample = select(cap);
    assert.equal(new Set(sample.map(s => s.id)).size, cap);
    for (const id of axes) assert.ok(sample.some(s => s.uses.length === 1 && s.uses[0].plugin === id));
  }
});

test('repository name or URL browses both pages without inventing an external reference', () => {
  for (const query of [plugin, 'EPCIS', 'PG Traceability', 'pg-traceability', repository,
    repository + '/tree/v0.6.0', repository + '/tree/v0.7.0', 'https://github.com/Technoetic/epcis',
    'https://github.com/Technoetic/epcis/tree/v0.4.0',
    'https://github.com/Technoetic/pg-traceability/tree/v0.2.0']) {
    assert.deepEqual(filterSources(catalog, { query }), items);
  }
  assert.equal(findMatches(catalog, repository).status, 'not_found');
  const paperList = filterSources(catalog, { query: repository, kind: 'paper' });
  assert.ok(paperList.every(item => item.kind === 'paper'));
  assert.ok(paperList.some(item => item.id === paper));
  if (current) {
    const shared = 5
      + (catalog.snapshots['node-pg-defense'].version === 'v0.19.0' ? 0 : 1)
      + (catalog.snapshots['semantic-crosscheck'].version === 'v0.52.0' ? 0 : 1);
    assert.deepEqual(catalogStats(catalog, plugin), { total: 57, papers: 11, projects: 29, articles: 17, shared });
    const a = sourcePage(items, 1), b = sourcePage(items, 2), c = sourcePage(items, 3), d = sourcePage(items, 4);
    assert.equal(a.pages, 4);
    assert.equal(d.rows.length, 3);
    assert.deepEqual([...a.rows, ...b.rows, ...c.rows, ...d.rows], items);
  }
});

test('collection names cover all axes while exact GitHub sources retain priority', () => {
  for (const [id, { label }] of Object.entries(PLUGINS)) {
    const collection = filterSources(catalog, { plugin: id });
    for (const query of [id, label]) assert.deepEqual(filterSources(catalog, { query }), collection);
    const query = `https://github.com/Technoetic/${id}`;
    const { matches } = findMatches(catalog, query);
    assert.deepEqual(filterSources(catalog, { query }), matches.length ? matches : collection);
  }
  assert.deepEqual(filterSources(catalog, { query: repository }), filterSources(catalog, { plugin }));
  const query = 'https://github.com/Technoetic/agentic-vault';
  assert.deepEqual(filterSources(catalog, { query }).map(s => s.id), ['github:technoetic/agentic-vault']);
});

test('pinned projects, encoded DOI and dated additions retain their actual identities', () => {
  const url = 'https://doi.org/10.1016/S0268-4012%2803%2900066-5';
  assert.deepEqual(filterSources(catalog, { plugin, query: url }).map(s => s.id), [paper]);
  const link = routeURL({ view: 'sources', plugin, source: paper }, 'https://example.org/atlas/');
  assert.equal(new URL(link.href).searchParams.get('source'), paper);
  const schema = 'https://github.com/gs1/EPCIS/blob/6f71468231838e424bb5dfa836e006e8dc69615c/EPCIS-JSON-Schema.json';
  assert.equal(findMatches(catalog, schema).matches[0].id, 'github:gs1/epcis');
  assert.equal(findMatches(catalog, 'https://ref.gs1.org/standards/epcis/2.0.1/').matches[0].kind, 'format');
  const launch = releases.find(r => r.versions[plugin]?.[0] === null);
  if (launch) {
    const additions = filterSources(catalog, { plugin, release: releaseId(launch) });
    assert.equal(additions.length, 30);
    assert.ok(additions.some(item => item.id === paper));
    assert.ok(!additions.some(item => item.id === 'github:hypothesisworks/hypothesis'));
  }
});

test('all fifteen comparisons exist, including a zero intersection and a three-way comparison', () => {
  const html = comparisonOptions(catalog.sources);
  assert.equal(new Set([...html.matchAll(/data-pair="([^"]+)"/g)].map(match => match[1])).size, 15);
  const npdShared = catalog.snapshots['node-pg-defense'].version === 'v0.19.0' ? 4 : 5;
  const sxcShared = catalog.snapshots['semantic-crosscheck'].version === 'v0.52.0' ? 4 : 5;
  const counts = { 'agentic-vault': 1, 'semantic-crosscheck': sxcShared, 'node-pg-defense': npdShared, 'decision-router': 0 };
  for (const [compare, count] of Object.entries(counts)) {
    assert.ok(html.includes(`data-pair="${compare},${plugin}"`));
    const references = filterSources(catalog, { plugin, compare });
    assert.deepEqual(filterSources(catalog, { plugin: compare, compare: plugin }), references);
    if (current) assert.equal(references.length, count);
  }
  const source = items.find(s => s.id === 'github:hypothesisworks/hypothesis');
  const groups = evidenceGroups(source, { plugin, compare: 'semantic-crosscheck' });
  assert.ok(groups.includes('EPCIS &amp; CBV') && groups.indexOf('EPCIS &amp; CBV') < groups.indexOf('Semantic Crosscheck'));
  assert.ok(groups.indexOf('Semantic Crosscheck') < groups.indexOf('Agentic Vault'));
  assert.ok(groups.includes(`${repository}/blob/${catalog.snapshots[plugin].commit}/`));
});

test('previous EPCIS links preserve filters, either side of comparisons, and exact GS1 references', () => {
  for (const key of ['plugin', 'compare']) {
    const url = routeURL({}, 'https://example.org/?view=sources&' + key + '=pg-traceability&kind=paper&page=2');
    assert.equal(url.searchParams.get(key), plugin);
    assert.equal(url.searchParams.get('page'), '2');
    assert.equal(url.searchParams.get('kind'), 'paper');
  }
  assert.deepEqual(filterSources(catalog, { plugin: 'pg-traceability' }), items);
  assert.deepEqual(filterSources(catalog, { plugin: 'node-pg-defense', compare: 'pg-traceability' }),
    filterSources(catalog, { plugin, compare: 'node-pg-defense' }));
  assert.deepEqual(filterSources(catalog, { query: 'https://github.com/gs1/EPCIS' }).map(s => s.id), ['github:gs1/epcis']);
  assert.equal(findMatches(catalog, 'https://github.com/Technoetic/pg-traceability').status, 'not_found');
});
