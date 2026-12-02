import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';

const read = file => readFileSync(new URL('../' + file, import.meta.url));
const verifiedSources = [
  ['url:https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/mehta','qapla','paper','background'],
  ['doi:10.1145/199448.199462','reps','paper','background'],
  ['github:theory/pgtap','pgtap','project','reference'],
  ['github:google/osv-scanner','osv','project','reference'],
  ['github:typescript-eslint/typescript-eslint','tsestree','project','reference'],
  ['url:https://www.postgresql.org/support/security/CVE-2026-6477','libpq','article','reference'],
];

test('Node PG Defense v0.7.0 cards bind each independent original, source role and release citation', () => {
  const catalog = JSON.parse(read('data/catalog.json'));
  const manifest = JSON.parse(read('docs/card-artwork-unique-prompts.json'));
  const originals = new Set(manifest.assets.slice(0, 356).map(row => row.delivery?.sourceSha256));
  const rows = new Set();
  for (const [offset, [id, slug, kind, role]] of verifiedSources.entries()) {
    const card = manifest.assets.find(asset => asset.sourceId === id);
    const source = catalog.sources.find(item => item.id === id);
    assert.ok(card && source, id);
    assert.equal(source.kind, kind);
    const use = source.uses.find(use => use.plugin === 'node-pg-defense');
    assert.equal(use.role, role);
    assert.equal(card.index, 357 + offset);
    assert.equal(card.output, 'media/cards/card-' + card.index + '-' + slug + '.webp');
    assert.deepEqual(card.delivery.sourceDimensions, [1536, 1024]);
    assert.deepEqual(card.dimensions, [960, 640]);
    assert.match(card.delivery.sourceSha256, /^[a-f0-9]{64}$/);
    assert.ok(!originals.has(card.delivery.sourceSha256));
    originals.add(card.delivery.sourceSha256);
    assert.equal(card.sha256, createHash('sha256').update(read(card.output)).digest('hex'));
    assert.deepEqual(card.generationReferenceUrls, [source.url]);
    const urls = source.uses.flatMap(use => use.evidence.map(ev => ev.url));
    assert.deepEqual(card.currentEvidenceUrls, urls);
    assert.deepEqual(card.evidenceUrls, urls);
    assert.equal(card.generationEvidenceUrls.length, 1);
    rows.add(card.generationEvidenceUrls[0]);
    if (catalog.snapshots['node-pg-defense'].version === 'v0.7.0') {
      assert.deepEqual(card.generationEvidenceUrls, use.evidence.map(ev => ev.url));
      assert.equal(use.evidence[0].file, 'docs/references.md');
    }
  }
  assert.equal(rows.size, verifiedSources.length);
});
