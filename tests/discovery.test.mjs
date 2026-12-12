import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {PAGE_SIZE, filterSources, findMatches, releaseId, sourcePage} from '../src/core/catalog.mjs';
import {releases} from '../src/core/release-index.mjs';
import {validateCatalog} from '../src/core/validation.mjs';
import {canonicalKey} from '../src/core/identity.mjs';
import {filterDefaults, pagination, evidenceGroups} from '../src/screens/library.mjs';
import {routeURL} from '../src/screens/util.mjs';

const catalog=validateCatalog(JSON.parse(await readFile(new URL('../data/catalog.json',import.meta.url),'utf8')));
test('each displayed key finds its own record including old RFC addresses',()=>{
  for (const source of catalog.sources) for (const key of [source.id,...source.keys]) {
    const result=findMatches(catalog,key);
    assert.equal(result.status,key.startsWith('name:')?'possible':'known',key);
    assert.ok(result.matches.includes(source),key);
    assert.ok(filterSources(catalog,{query:key}).includes(source),key);
  }
});
test('malformed prefixed keys remain invalid',()=>{
  for(const key of ['url:javascript:bad','url:file:///bad','url:foo','github:../foo','github:a/b/tree','github:@/foo','name:']) {
    assert.equal(canonicalKey(key),null,key);
  }
});
test('citation-only link points to the named work tentatively, not the project',()=>{
  const source=catalog.sources.find(row=>row.sourceLinkType==='citation');
  assert.ok(source);
  assert.equal(findMatches(catalog,source.url).status,'possible');
  assert.deepEqual(filterSources(catalog,{query:source.url}),[source]);
});
test('all is literal search input and a full reset clears tag, comparisons, batch, page and source',()=>{
  const url=routeURL({q:'all'},'https://example.org/?view=sources&plugin=shared&release=recent&tag=SQL&source=x&page=2&compare=foo');
  assert.equal(url.searchParams.get('q'),'all');
  assert.deepEqual(filterSources(catalog,{query:'all'}),filterSources(catalog,{query:'ALL'}));
  assert.equal(routeURL(filterDefaults,url).search,'?view=sources');
});
test('paginated sorted results are lossless and bounds are clamped',()=>{
  const rows=filterSources(catalog,{sort:'recent'});
  const {pages}=sourcePage(rows,'1');
  assert.deepEqual(Array.from({length:pages},(_,i)=>sourcePage(rows,i+1).rows).flat(),rows);
  assert.equal(sourcePage(rows,'-3').rows.length,PAGE_SIZE);
  assert.equal(sourcePage(rows,900).page,pages);
  assert.equal(sourcePage([],1).pages,1);
  assert.equal(pagination(1,1),'');
  assert.equal((pagination(1,20).match(/aria-current=/g)||[]).length,1);
});
test('a release link shows only that batch, from the current public roster',()=>{
  assert.equal(new Set(releases.map(releaseId)).size,releases.length);
  assert.equal(releases[0].total,catalog.sources.length);
  for(const entry of releases) {
    const expected=catalog.sources.filter(row=>entry.added.includes(row.id));
    assert.equal(filterSources(catalog,{release:releaseId(entry)}).length,expected.length);
  }
});
test('pair comparison is symmetric and shows evidence for both uses first',()=>{
  const a='semantic-crosscheck', b='node-pg-defense';
  const sources=filterSources(catalog,{plugin:a,compare:b});
  assert.ok(sources.length>0);
  assert.deepEqual(sources,filterSources(catalog,{plugin:b,compare:a}));
  for(const source of sources){
    assert.ok([a,b].every(p=>source.uses.some(use=>use.plugin===p)));
    const html=evidenceGroups(source,{plugin:b,compare:a});
    assert.ok(html.indexOf('Node PG Defense')<html.indexOf('Semantic Crosscheck'));
    assert.equal((html.match(/class="evidence-item"/g)||[]).length,source.uses.flatMap(u=>u.evidence).length);
  }
});
test('historical citations must bind to the precise plugin, version, tree and SHA',()=>{
  const copy=structuredClone(catalog);
  const row=copy.sources.flatMap(s=>s.uses).flatMap(u=>u.evidence).find(e=>e.historical);
  assert.ok(row);
  const original=row.version;
  row.version='v99.0.0';
  assert.throws(()=>validateCatalog(copy));
  row.version=original;
  validateCatalog(copy);
  const future=structuredClone(copy);
  future.historicalSnapshots['agentic-vault'][0].version='v99.99.99';
  for (const evidence of future.sources.flatMap(s=>s.uses).flatMap(u=>u.evidence)) {
    if (evidence.historical) evidence.version='v99.99.99';
  }
  assert.throws(()=>validateCatalog(future));
  delete copy.historicalSnapshots;
  assert.throws(()=>validateCatalog(copy));
  delete row.historical;
  assert.throws(()=>validateCatalog(copy));
});
