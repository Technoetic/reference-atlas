// The list of releases is made from the history of the data and must fit the data of today.
// tests/test_release_history.py checks how it is made.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { addedIn, filterSources, releaseId } from '../src/core/catalog.mjs';
import { repositories } from '../src/core/plugins.mjs';
import { releases } from '../src/core/release-index.mjs';
import { detailMarkup } from '../src/screens/detail.mjs';
import { releaseHistory } from '../src/screens/library.mjs';
import { readState } from '../src/screens/util.mjs';

const catalog = JSON.parse(await readFile(new URL('../data/catalog.json', import.meta.url), 'utf8'));
const cards = new Map(catalog.sources.map(source => [source.id, source]));
const ids = rows => rows.map(row => row.id);
const state = search => readState(new URL(search.replaceAll('&amp;', '&'), 'https://example.org/'));

test('the newest row describes the data of today', () => {
  assert.equal(releases[0].total, catalog.sources.length, 'run scripts/registry.py build');
  for (const { id } of repositories) {
    const row = releases.find(({ versions }) => versions[id]);
    if (row) assert.equal(row.versions[id][1], catalog.snapshots[id].version, id);
  }
});

test('the rows run from the newest to the oldest and their numbers add up', () => {
  for (const [at, older] of releases.slice(1).entries()) {
    const row = releases[at];
    assert.ok(row.date >= older.date, releaseId(row));
    // Cards that came in this row and have left the list since are counted, but no longer named.
    const change = row.added.length - row.removed;
    assert.ok(change <= row.total - older.total, releaseId(row));
    if (at === 0) assert.equal(change, row.total - older.total);
  }
  assert.equal(new Set(releases.map(releaseId)).size, releases.length, 'two rows share one address');
});

test('a row names cards that exist, each of them once', () => {
  for (const row of releases) {
    assert.deepEqual(row.added.filter(id => !cards.has(id)), [], releaseId(row));
    assert.equal(new Set(row.added).size, row.added.length, releaseId(row));
  }
});

test('each row with additions links to exactly these cards', () => {
  const links = [...releaseHistory().matchAll(/<a href="([^"]+)" data-nav>추가 (\d+)건 보기<\/a>/g)].map(match => match.slice(1));
  const rows = releases.filter(row => row.added.length);
  assert.ok(rows.length);
  assert.equal(links.length, rows.length);
  for (const [at, [href, count]] of links.entries()) {
    const shown = ids(filterSources(catalog, state(href)));
    assert.deepEqual(shown.sort(), [...rows[at].added].sort(), href);
    assert.equal(shown.length, Number(count), href);
  }
});

test('a card shows the day of the newest row that names it, and older cards show none', () => {
  const shown = source => detailMarkup(catalog, source, state('?view=sources')).match(/<dt>등록<\/dt><dd>(.*?)<\/dd>/)?.[1];
  for (const source of cards.values()) {
    const row = releases.find(({ added }) => added.includes(source.id));
    assert.equal(addedIn(source.id), row, source.id);
  }
  for (const source of [cards.get(releases.find(row => row.added.length).added[0]), catalog.sources.find(({ id }) => !addedIn(id))]) {
    const row = addedIn(source.id);
    assert.equal(shown(source), row && `<time>${row.date}</time>`, source.id);
  }
});
