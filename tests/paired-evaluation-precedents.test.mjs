import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const read = file => readFileSync(new URL('../' + file, import.meta.url));
const catalog = JSON.parse(read('data/catalog.json'));
const manifest = JSON.parse(read('docs/card-artwork-unique-prompts.json'));
const cmm = 'arxiv:2610.07907';
const plastic = 'github:sakanaai/plastic-rnns';
const eon = 'url:https://eon.systems/updates/embodied-brain-emulation';

test('evaluation precedents identify the two Sakana works and the Eon article across the published plugins', () => {
  const expected = [
    [cmm, 'reference', 369, true],
    [plastic, 'reference', 368, true],
    [eon, 'background', 370, false],
  ];
  const code = catalog.sources.filter(source => source.keys.includes('github:sakanaai/continuous-memory-machines'));
  assert.deepEqual(code.map(source => source.id), [cmm]);
  const anchors = new Set();
  for (const [id, role, index, hasVaultUse] of expected) {
    const source = catalog.sources.find(row => row.id === id);
    const card = manifest.assets.find(row => row.sourceId === id);
    assert.ok(source && card, id);
    assert.equal(card.index, index);
    if (hasVaultUse || catalog.snapshots['agentic-vault'].version === 'v0.66.0') {
      assert.equal(source.uses.some(use => use.plugin === 'agentic-vault'), hasVaultUse);
    }
    for (const [plugin, version, file] of [
      ['semantic-crosscheck', 'v0.41.0', 'docs/releases/v0.41.0.md'],
      ['node-pg-defense', 'v0.8.0', 'docs/references.md'],
    ]) {
      const use = source.uses.find(row => row.plugin === plugin);
      assert.equal(use?.role, role, plugin + ' ' + id);
      if (catalog.snapshots[plugin].version === version) {
        const row = use.evidence.find(ev => ev.file === file);
        assert.ok(row);
        assert.ok(row.url.endsWith('/' + catalog.snapshots[plugin].commit + '/' + file + '#L' + row.line));
        assert.ok(!anchors.has(row.url), 'Each work has its own citation line');
        anchors.add(row.url);
      }
    }
    assert.deepEqual(card.currentEvidenceUrls, source.uses.flatMap(use => use.evidence.map(ev => ev.url)));
  }
  const fly = manifest.assets.find(row => row.sourceId === eon);
  assert.deepEqual(fly.generationReferenceUrls, [catalog.sources.find(row => row.id === eon).url]);
  assert.deepEqual(fly.generationEvidenceUrls, [
    'https://github.com/Technoetic/node-pg-defense/blob/951418e196c1d4fde93c3b01ec857fbd0ff04baf/docs/references.md#L11',
  ]);
  assert.deepEqual(fly.dimensions, [960, 640]);
  assert.deepEqual(fly.delivery.sourceDimensions, [1536, 1024]);
  assert.equal(fly.sha256, createHash('sha256').update(read(fly.output)).digest('hex'));
  assert.ok(!manifest.assets.slice(0, 369).some(row => row.delivery?.sourceSha256 === fly.delivery.sourceSha256));
});
