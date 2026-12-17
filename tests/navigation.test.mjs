import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { ReferenceAtlasApp } from '../src/app.mjs';
import { AtlasScreen } from '../src/screens/atlas.mjs';
import { SourcesScreen } from '../src/screens/sources.mjs';
import { Constellation } from '../src/visuals/constellation.mjs';
import { routeURL } from '../src/screens/util.mjs';

const base = 'https://technoetic.github.io/reference-atlas/';
const legacy = `${base}?view=check&q=memory&plugin=agentic-vault&kind=paper&source=arxiv%3A2502.12110&_build=A#source-detail`;
const canonical = legacy.replace('view=check', 'view=sources');

function environment(t, href = legacy) {
  const previous = new Map(['location', 'history', 'document', 'window', 'matchMedia'].map(key => [key, Object.getOwnPropertyDescriptor(globalThis, key)]));
  const changes = [];
  globalThis.location = new URL(href);
  globalThis.history = Object.fromEntries(['pushState', 'replaceState'].map(method => [method, (_state, _title, target) => { changes.push({ method, url: String(target) }); globalThis.location = new URL(target, base); }]));
  globalThis.document = { baseURI: base, querySelectorAll: () => [] };
  globalThis.window = { scrollTo() {} };
  globalThis.matchMedia = () => ({ matches: true });
  t.after(() => { for (const [key, descriptor] of previous) { if (descriptor) Object.defineProperty(globalThis, key, descriptor); else delete globalThis[key]; } });
  return changes;
}

test('legacy check URLs resolve to the source library without losing filters or source links', () => {
  assert.equal(routeURL({}, legacy).href, canonical);
  assert.equal(routeURL({ view: 'check' }, `${base}?q=memory`).href, `${base}?q=memory&view=sources`);
  assert.equal(routeURL({}, `${base}?view=unknown`).searchParams.get('view'), 'unknown');
});

test('retired name-only filters clear only the obsolete kind on bookmarked library URLs', () => {
  const target = routeURL({}, `${base}?view=sources&kind=research-name&plugin=shared&q=memory&sort=connections&tag=tools&source=name%3Aold#source-detail`);
  assert.equal(target.searchParams.has('kind'), false);
  assert.deepEqual(Object.fromEntries(target.searchParams), {
    view: 'sources', plugin: 'shared', q: 'memory', sort: 'connections', tag: 'tools', source: 'name:old',
  });
  assert.equal(target.hash, '#source-detail');
});

test('rendering a legacy check deep link replaces its history entry and restores source state', t => {
  const changes = environment(t);
  let state;
  const app = Object.assign(Object.create(ReferenceAtlasApp.prototype), { catalog: { sources: [] }, view: 'sources', screen: { update(value) { state = value; } } });
  assert.equal(app.state().view, 'sources');
  app.render();
  assert.deepEqual(changes, [{ method: 'replaceState', url: canonical }]);
  assert.equal(state.view, 'sources');
  assert.equal(state.q, 'memory');
  assert.equal(state.plugin, 'agentic-vault');
  assert.equal(state.source, 'arxiv:2502.12110');
  assert.equal(app.renderedURL, canonical);
});

for (const pop of [false, true]) {
  test(`legacy check ${pop ? 'history restoration' : 'navigation'} uses the canonical source URL without adding an entry`, async t => {
    const changes = environment(t, pop ? legacy : `${base}?view=atlas`);
    let transition;
    const app = Object.assign(Object.create(ReferenceAtlasApp.prototype), {
      navigationSequence: 0, view: 'sources', main: { focus() {} },
      version: { async transition(target, options) { transition = { url: target.href, replace: options.replace }; return { mode: 'internal' }; } },
      render() { this.renderedURL = location.href; this.view = this.state().view; }
    });
    await app.navigate(new URL(legacy), { pop });
    assert.deepEqual(transition, { url: canonical, replace: true });
    assert.deepEqual(changes, [{ method: 'replaceState', url: canonical }]);
    assert.equal(app.view, 'sources');
  });
}

test('an available build update receives the canonical source destination for a legacy link', async t => {
  const changes = environment(t, `${base}?view=atlas`);
  let transition;
  const app = Object.assign(Object.create(ReferenceAtlasApp.prototype), {
    navigationSequence: 0,
    version: { async transition(target, options) { transition = { url: target.href, replace: options.replace }; return { mode: 'document' }; } }
  });
  await app.navigate(new URL(legacy));
  assert.deepEqual(transition, { url: canonical, replace: true });
  assert.deepEqual(changes, []);
});

test('public header and home expose research exploration without the removed check feature', async t => {
  environment(t, base);
  const header = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  const graph = { querySelector(selector) { return selector === 'canvas' ? { getContext: () => null } : {}; } };
  const element = { innerHTML: '', querySelector: () => graph, addEventListener() {}, removeEventListener() {} };
  new AtlasScreen({ element, catalog: { sources: [] }, onSource() {} }).mount();
  for (const html of [header, element.innerHTML]) assert.doesNotMatch(html, /view=check|기존 참조 확인|이미 참고한 자료일까|check-callout|로컬 중복 확인|다음 참고 자료의 중복/);
  assert.match(header, /Technoetic\/node-pg-defense/);
  assert.match(header, /view=sources/);
  assert.match(header, /data\/catalog\.json/);
  assert.match(header, /data\/catalog\.csv/);
  const descriptions = header.match(/<meta (?:name|property)="(?:og:|twitter:)?description"[^>]*>/g);
  assert.equal(descriptions.length, 3);
  for (const description of descriptions) assert.match(description, /EPCIS/);
  assert.match(element.innerHTML, /FIVE SYSTEMS\. ONE KNOWLEDGE GRAPH\./);
  assert.match(element.innerHTML, /hero-map/);
  assert.match(element.innerHTML, /hub-npd/);
  assert.match(element.innerHTML, /system-npd/);
  assert.match(element.innerHTML, /view=sources&plugin=node-pg-defense/);
  assert.match(header, /href="https:\/\/github\.com\/Technoetic\/decision-router"/);
  assert.match(element.innerHTML, /class="map-hub hub-avdr" data-plugin="decision-router"/);
  assert.match(element.innerHTML, /class="system-panel system-avdr" href="\?view=sources&plugin=decision-router"/);
  assert.equal((element.innerHTML.match(/class="map-hub /g) || []).length, 5);
  assert.equal((element.innerHTML.match(/class="system-panel /g) || []).length, 5);
  assert.match(header, /href="https:\/\/github\.com\/Technoetic\/EPCIS-CBV"/);
  assert.match(element.innerHTML, /class="map-hub hub-pgt" data-plugin="epcis"/);
  assert.match(element.innerHTML, /class="system-panel system-pgt" href="\?view=sources&plugin=epcis"/);
  assert.match(element.innerHTML, /id="systems"/);
  assert.match(element.innerHTML, /id="three-systems"/);
  assert.match(element.innerHTML, /연구 탐색하기/);
  assert.match(element.innerHTML, /featured-section/);
  assert.doesNotMatch(element.innerHTML, /이름만 기록된 자료|kind=research-name/);
});

test('empty project snapshots and filtered-out sources show distinct library states', () => {
  const plugin = 'decision-router';
  const catalog = { snapshots: { [plugin]: { url: `https://github.com/Technoetic/${plugin}/tree/${'a'.repeat(40)}` } }, sources: [] };
  const screen = new SourcesScreen({ catalog });
  assert.match(screen.emptyState({ plugin }), /등록된 연구 출처는 0개/);
  assert.ok(screen.emptyState({ plugin }).includes(catalog.snapshots[plugin].url));
  catalog.sources.push({ uses: [{ plugin }] });
  assert.match(screen.emptyState({ plugin }), /검색어나 필터/);
});

test('legacy prompt-router and agentic-vault-decision-router plugin filter URLs canonicalize to decision-router', () => {
  for (const legacy of ['agentic-vault-prompt-router', 'agentic-vault-decision-router']) {
    const target = routeURL({}, `${base}?view=sources&plugin=${legacy}&q=jev`);
    assert.equal(target.searchParams.get('plugin'), 'decision-router');
    assert.equal(target.searchParams.get('q'), 'jev');
    const compared = routeURL({}, `${base}?view=sources&plugin=agentic-vault&compare=${legacy}`);
    assert.equal(compared.searchParams.get('compare'), 'decision-router');
  }
});

test('a sampled map retains an actual reference for every represented plugin', () => {
  const common = Array.from({ length: 301 }, (_, i) => ({
    id: `shared-${i}`, uses: [{ plugin: 'semantic-crosscheck' }, { plugin: 'agentic-vault' }],
  }));
  const rare = ['decision-router', 'node-pg-defense', 'epcis'].map(plugin => ({ id: plugin, uses: [{ plugin }] }));
  const selected = Constellation.prototype.selectSources.call(Constellation.prototype, [...common, ...rare]);
  assert.equal(selected.length, 300);
  for (const source of rare) assert.ok(selected.includes(source));
});
