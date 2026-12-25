import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { Site, sampleCatalog } from './build-fixture.mjs';

test('the catalog is published unchanged and the index only drops the quotations', async t => {
  const site = await Site.create(t);
  await site.build();
  for (const file of ['data/catalog.json', 'data/catalog.csv']) {
    assert.deepEqual(await site.published(file), await readFile(path.join(site.root, file)));
  }
  const text = await site.published('data/index.json', 'utf8');
  const expected = sampleCatalog();
  for (const source of expected.sources) {
    source.uses = source.uses.map(({ evidence, ...use }) => ({ ...use, count: evidence.length }));
  }
  assert.deepEqual(JSON.parse(text), expected);
  assert.equal(text, JSON.stringify(expected), 'no spare whitespace');
});

test('the entry page and version.json name the same build and data', async t => {
  const site = await Site.create(t);
  await site.build();
  const { buildId, dataId } = JSON.parse(await site.published('version.json', 'utf8'));
  const html = await site.published('index.html', 'utf8');
  assert.ok(html.includes(`name="build-id" content="${buildId}"`));
  assert.ok(html.includes(`name="data-id" content="${dataId}"`));
  assert.match(html, /href="\.\/assets\/styles\/main\.[a-f0-9]{12}\.css"/);
  assert.match(html, /src="\.\/assets\/src\/app\.[a-f0-9]{12}\.mjs"/);
});

test('a data change is a new build with new data; a code change keeps the data id', async t => {
  const site = await Site.create(t);
  const version = async () => {
    await site.build();
    return JSON.parse(await site.published('version.json', 'utf8'));
  };
  const first = await version();
  const catalog = sampleCatalog();
  catalog.sources[0].uses[0].evidence[0].excerpt = 'another quotation';
  await site.writeCatalog(catalog);
  const second = await version();
  assert.notEqual(second.dataId, first.dataId, 'quotations count although the index leaves them out');
  assert.notEqual(second.buildId, first.buildId);
  await site.write('src/app.mjs', 'export const version = 2;\n');
  const third = await version();
  assert.equal(third.dataId, second.dataId);
  assert.notEqual(third.buildId, second.buildId);
});

test('an entry page without a place for the ids stops the build', async t => {
  const site = await Site.create(t);
  await site.write('index.html', '<meta name="build-id" content="__BUILD_ID__">');
  await assert.rejects(site.build(), /index\.html has no __DATA_ID__/);
});

test('building twice gives the same bytes', async t => {
  const site = await Site.create(t);
  await site.build();
  const first = await site.everything();
  await site.build();
  assert.deepEqual(await site.everything(), first);
});

const STATUS = {
  checkedAt: '2026-12-25T00:00:00Z',
  repositories: { 'agentic-vault': { pinned: 'v0.85.0', latest: 'v0.86.0', behind: true } },
};

test('a sound status file is published and does not count as a new build', async t => {
  const site = await Site.create(t);
  const before = await site.build();
  await site.write('status.json', JSON.stringify({ ...STATUS, note: 'dropped' }));
  const after = await site.build('--status', path.join(site.root, 'status.json'));
  assert.deepEqual(JSON.parse(await site.published('status.json', 'utf8')), STATUS);
  assert.equal(after.buildId, before.buildId);
});

test('a missing or damaged status file never stops the build', async t => {
  const site = await Site.create(t);
  const row = STATUS.repositories['agentic-vault'];
  const damaged = [
    '{', 'null',
    JSON.stringify({ ...STATUS, checkedAt: 'yesterday' }),
    JSON.stringify({ ...STATUS, repositories: { unknown: row } }),
    JSON.stringify({ ...STATUS, repositories: { 'agentic-vault': { ...row, behind: 'yes' } } }),
  ];
  for (const text of [null, ...damaged]) {
    if (text) await site.write('status.json', text);
    await site.build('--status', path.join(site.root, 'status.json'));
    await assert.rejects(site.published('status.json'), { code: 'ENOENT' }, String(text));
  }
});
