// Just enough of a browser to run the real app class: elements remember what
// was written into them, and history behaves like history (go() is asynchronous).
import { ReferenceAtlasApp } from '../../src/app.mjs';

export const BASE = 'https://technoetic.github.io/reference-atlas/';

class Element extends EventTarget {
  constructor() {
    super();
    Object.assign(this, { innerHTML: '', textContent: '', value: '', hidden: false, dataset: {}, children: new Map(), attributes: new Map(), open: false, isConnected: true });
    this.classList = { add() {}, remove() {}, toggle() {}, contains: () => false };
    this.style = { setProperty() {} };
  }

  querySelector(selector) {
    if (selector === 'canvas') return Object.assign(new Element(), { getContext: () => null });
    if (!this.children.has(selector)) this.children.set(selector, new Element());
    return this.children.get(selector);
  }

  markup() { return this.innerHTML + [...this.children.values()].map(child => child.markup()).join(''); }

  querySelectorAll(selector) {
    if (!selector.includes('[data-source]')) return [];
    const ids = [...this.markup().matchAll(/data-source="([^"]+)"/g)].map(match => match[1]);
    return ids.map(id => Object.assign(new Element(), { dataset: { source: id } }));
  }

  contains() { return false; }
  closest() { return null; }
  setAttribute(name, value) { this.attributes.set(name, String(value)); }
  getAttribute(name) { return this.attributes.get(name) ?? null; }
  removeAttribute(name) { this.attributes.delete(name); }
  toggleAttribute(name, on) { if (on) this.attributes.set(name, ''); else this.attributes.delete(name); }
  getBoundingClientRect() { return { top: 0, bottom: 0, left: 0, width: 0, height: 0 }; }
  scrollIntoView() {}
  focus() { document.activeElement = this; }
  showModal() { this.open = true; }
  close() { this.open = false; document.activeElement = document.body; }
}

// An event as a listener further up sees it.
function sentFrom(target, type, properties = {}) {
  const event = new Event(type, { bubbles: true, cancelable: true });
  for (const [name, value] of Object.entries({ target, ...properties })) Object.defineProperty(event, name, { value });
  return event;
}

const settle = () => new Promise(resolve => setTimeout(resolve, 5));

export async function openApp(t, { path = '', catalog, pending = null, services = {} }) {
  const names = ['location', 'history', 'document', 'window', 'matchMedia'];
  const before = names.map(name => [name, Object.getOwnPropertyDescriptor(globalThis, name)]);
  const entries = [{ url: new URL(path, BASE), state: null }];
  let at = 0;
  const window = Object.assign(new EventTarget(), { scrollY: 0, scrollTo({ top }) { this.scrollY = top; } });
  const put = (index, state, url) => { entries[index] = { url: new URL(url ?? entries[at].url, BASE), state }; at = index; };
  const values = {
    window,
    history: {
      get state() { return entries[at].state; },
      replaceState(state, _title, url) { put(at, state, url); },
      pushState(state, _title, url) { entries.length = at + 1; put(at + 1, state, url); },
      go(delta) { setTimeout(() => { at += delta; window.dispatchEvent(new Event('popstate')); }); },
    },
    document: Object.assign(new Element(), { baseURI: BASE, body: new Element(), title: '', getElementById: () => null }),
    matchMedia: () => ({ matches: true, addEventListener() {} }),
  };
  Object.defineProperty(globalThis, 'location', { configurable: true, get: () => entries[at].url });
  for (const [name, value] of Object.entries(values)) Object.defineProperty(globalThis, name, { configurable: true, writable: true, value });
  document.activeElement = document.body;

  const app = new ReferenceAtlasApp();
  const documents = [];
  app.version.go = (url, replace) => documents.push({ url: new URL(url), replace });
  app.version.pending = pending;
  app.version.attach = () => {};
  app.catalogService = { load: async () => catalog, details: async () => catalog, status: async () => null, destroy() {}, ...services };
  app.prefetchDetails = () => {};
  t.after(async () => {
    app.destroy();
    await settle();
    for (const [name, descriptor] of before) {
      if (descriptor) Object.defineProperty(globalThis, name, descriptor);
      else delete globalThis[name];
    }
  });
  await app.start();
  const inside = selector => app.main.querySelector(selector);
  return {
    app, documents, entries, window, inside,
    dialog: document.querySelector('#source-detail'),
    length: () => entries.length,
    settle,
    // Events go through the listeners the app has added, as in a browser.
    follow(href, keys = {}) {
      const anchor = { href: new URL(href, location.href).href };
      const event = sentFrom({ closest: () => anchor }, 'click', { button: 0, ...keys });
      document.dispatchEvent(event);
      return event;
    },
    choose(filter, value) { inside('#filters').dispatchEvent(sentFrom({ dataset: { filter }, value }, 'change')); },
    async back() { history.go(-1); await settle(); },
    type(text) { inside('#source-search').value = text; inside('#source-search').dispatchEvent(new Event('input')); },
  };
}

const commit = 'a'.repeat(40);
const cite = (plugin, file, line, excerpt, extra) => ({ file, line, excerpt, url: `https://github.com/Technoetic/${plugin}/blob/${commit}/${file}#L${line}`, ...extra });
const source = (id, title, extra) => ({
  id, title, kind: 'paper', year: 2025, yearBasis: 'first-version', url: `https://example.org/${title}`, summary: `${title} 요약`,
  keys: [id], aliases: [], tags: ['데이터베이스 보안'], related: [],
  uses: [{ plugin: 'agentic-vault', role: 'reference', status: 'applied', purpose: '점검에 넣었습니다.', evidence: [cite('agentic-vault', 'docs/x.md', 3, `**${title}** 인용`)] }],
  ...extra,
});

export function sampleCatalog() {
  return {
    schemaVersion: 1, updatedAt: '2026-12-24T00:00:00Z', snapshots: {}, tagAliases: { SQL: '데이터베이스 보안' },
    topics: [{ name: '데이터베이스 보안', text: '' }, { name: '모델 평가', text: '' }],
    cited: [{ keys: ['github:example/tool'], title: 'Example Tool', reason: 'tool', see: 'arxiv:2502.12110',
      uses: [{ plugin: 'epcis', evidence: [cite('epcis-cbv', 'README.md', 7, '', { lineEnd: 9 })] }] }],
    sources: [
      source('arxiv:2502.12110', 'A-MEM', {
        firstAuthor: 'Wujiang Xu', authorCount: 4, related: ['github:wujiangxu/a-mem'],
        uses: [
          { plugin: 'agentic-vault', role: 'reference', status: 'applied', purpose: '메모 잇기에 썼습니다.', evidence: [1, 2, 3].map(n => cite('agentic-vault', 'docs/m.md', n, `인용 ${n}`)) },
          { plugin: 'bqa', role: 'background', status: 'background', purpose: '배경 설명에 썼습니다.', caution: '문서는 제목을 <i>다르게</i> 적었습니다.', evidence: [cite('bqa', 'docs/r.md', 9, '배경', { lineEnd: 12 })] },
        ],
      }),
      source('github:wujiangxu/a-mem', 'A-mem code', { kind: 'project' }),
      source('url:https://datatracker.ietf.org/doc/html/rfc9846', 'TLS 1.3 <draft>', { kind: 'format', tags: ['모델 평가'], year: null }),
      ...Array.from({ length: 60 }, (_, i) => source(`arxiv:2601.${String(10000 + i)}`, `Paper ${String(i).padStart(2, '0')}`)),
    ],
  };
}

export function lightCatalog(catalog) {
  const copy = structuredClone(catalog);
  for (const use of copy.sources.flatMap(row => row.uses)) {
    use.count = use.evidence.length;
    delete use.evidence;
  }
  return copy;
}
