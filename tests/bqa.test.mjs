import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { filterSources, findMatches } from '../src/core/catalog.mjs';
import { canonicalPlugin, PLUGINS } from '../src/core/plugins.mjs';
import { mapMarkup } from '../src/screens/atlas.mjs';
import { validateCatalog } from '../src/core/validation.mjs';

const catalog = validateCatalog(JSON.parse(await readFile(new URL('../data/catalog.json',import.meta.url))));
test('BarcodeQA links the named public collection to pinned bibliography evidence', () => {
  const expected = filterSources(catalog,{plugin:'bqa'});
  assert.equal(expected.length,15);
  assert.equal(catalog.snapshots.bqa.name,'BarcodeQA');
  assert.equal(PLUGINS.bqa.label,'BarcodeQA');
  assert.equal(canonicalPlugin('BarcodeQA'),'bqa');
  assert.deepEqual(filterSources(catalog,{plugin:'BarcodeQA'}), expected);
  assert.equal(catalog.snapshots.bqa.version,'v0.2.0');
  for (const query of ['BarcodeQA','BQA','mes-barcode-bqa','barcode-bqa','https://github.com/Technoetic/bqa','https://github.com/Technoetic/mes-barcode-bqa']) {
    assert.deepEqual(filterSources(catalog,{query}), expected);
  }
  assert.equal(findMatches(catalog,'https://github.com/Technoetic/bqa').status,'not_found');
  const pin = catalog.snapshots.bqa.commit;
  for(const source of expected){
    const use=source.uses.find(u=>u.plugin==='bqa');
    assert.equal(use.role,'background');
    assert.ok(use.evidence.every(row=>row.url.startsWith('https://github.com/Technoetic/bqa/blob/'+pin+'/docs/references.md#L')));
  }
  assert.match(mapMarkup(),/class="map-hub hub-bqa" data-plugin="bqa"[^>]*><b>BarcodeQA<\/b>/);
  assert.match(mapMarkup(),/view=sources&plugin=bqa/);
});

test('only the BarcodeQA map hub preserves brand capitalization', async () => {
  const styles = await readFile(new URL('../styles/refinements.css', import.meta.url), 'utf8');
  assert.match(styles, /\.hero-map \.map-hub b\s*\{[^}]*text-transform:\s*uppercase;/);
  assert.match(styles, /\.hero-map \.map-hub\.hub-bqa b\s*\{[^}]*text-transform:\s*none;/);
  assert.match(mapMarkup(), /class="map-hub hub-bqa" data-plugin="bqa"[^>]*><b>BarcodeQA<\/b>/);
});
