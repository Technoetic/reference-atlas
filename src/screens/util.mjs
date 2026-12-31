import { PLUGINS, canonicalPlugin, pluginRoute, repositories, repositoryURL } from '../core/plugins.mjs';

const ENTITIES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
export const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, char => ENTITIES[char]);
// Repository names, paths and addresses hold no spaces. Where one does not fit, it breaks after a slash.
export const breakable = value => escapeHTML(value).replace(/([^/])\/(?=[^/\s])/g, '$1/<wbr>');

// Screen readers switch voice for a text that holds no Korean at all.
export const langOf = text => (/[a-z]/i.test(text) && !/[^\u0000-\u024f\u2000-\u22ff]/.test(text) ? ' lang="en"' : '');

export function safeURL(value) {
  try {
    const url = new URL(value);
    return ['https:', 'http:'].includes(url.protocol) ? url.href : null;
  } catch {
    return null;
  }
}

// Every filter is a query parameter; these are the values that mean "not set".
export const STATE_DEFAULTS = Object.freeze({
  view: 'atlas', q: '', plugin: 'all', compare: '', kind: 'all', status: 'all', tag: '',
  release: '', sort: '', page: '1', layout: 'cards', source: null,
});
export const FILTERS_CLEARED = Object.freeze(
  Object.fromEntries(Object.keys(STATE_DEFAULTS).filter(key => !['view', 'layout'].includes(key)).map(key => [key, null])),
);

const PLUGIN_FILTERS = ['plugin', 'compare'];

function publicFilters(params) {
  for (const key of PLUGIN_FILTERS) {
    const value = params.get(key);
    if (value === null) continue;
    const route = pluginRoute(value);
    if (route !== value) params.set(key, route);
  }
  return params;
}

export function routeURL(patch = {}, base = globalThis.location?.href || 'https://example.com/') {
  const url = new URL(base);
  const params = url.searchParams;
  for (const [key, value] of Object.entries(patch)) {
    const unset = value == null || value === '' || (key !== 'q' && key !== 'view' && String(value) === STATE_DEFAULTS[key]);
    if (unset) params.delete(key);
    else params.set(key, String(value));
  }
  // Only there to get past a cached page; see VersionService.leave.
  params.delete('_build');
  if (params.get('view') === 'check') params.set('view', 'sources');
  if (params.get('kind') === 'research-name') params.delete('kind');
  publicFilters(params);
  return url;
}

export function readState(url) {
  const params = routeURL({}, url).searchParams;
  const state = Object.fromEntries(Object.entries(STATE_DEFAULTS).map(([key, value]) => [key, params.get(key) || value]));
  for (const key of PLUGIN_FILTERS) state[key] = canonicalPlugin(state[key]);
  return state;
}

// Addresses written into links stay relative, so a copied page works anywhere.
export const link = params => `?${publicFilters(new URLSearchParams(params))}`;
export const linkFrom = patch => routeURL({ page: null, source: null, ...patch }).search || '?';
export const sourceHref = id => routeURL({ source: id }).search;

export const pluginLabel = plugin => PLUGINS[plugin]?.label ?? String(plugin ?? '');
// Colours are assigned by position, so a new repository gets one without new CSS.
export const pluginTone = plugin => Math.max(0, Object.keys(PLUGINS).indexOf(plugin)) % 8 + 1;

export const citationCount = use => use.count ?? use.evidence?.length ?? 0;

// The data keeps the address of a quotation's first line; one that spans lines also names its last.
// GitHub shows a Markdown file as a page and opens it at the top. ?plain=1 asks for the lines.
export function citedPlace({ file, line, lineEnd, url }) {
  const [label, last] = lineEnd ? [`${file}:${line}–${lineEnd}`, `-L${lineEnd}`] : [`${file}:${line}`, ''];
  return { label, url: `${url.replace('#', '?plain=1#')}${last}` };
}

// "url:" tells the data what kind of key follows. A reader needs only the address.
export const shownKey = key => key.replace(/^url:/, '');

// Said on the page of a source and in the app, because a reader may take a summary for the author's words.
export const AI_NOTE = '요약과 쓰임 설명은 AI 모델이 썼고 틀릴 수 있으니 인용문과 원문을 먼저 믿으세요.';

// Where the repository's own document gives the source a wrong title or number.
export const cautionNote = ({ caution }) =>
  (caution ? `<p class="caution"><b>확인할 점</b> ${escapeHTML(caution)}</p>` : '');

export const isShared = source => new Set(source.uses.map(use => use.plugin)).size > 1;

export function catalogStats(catalog, plugin = 'all') {
  const sources = catalog.sources.filter(source => plugin === 'all' || source.uses.some(use => use.plugin === plugin));
  const count = (...kinds) => sources.filter(source => kinds.includes(source.kind)).length;
  return {
    total: sources.length,
    papers: count('paper'),
    projects: count('project', 'format'),
    articles: count('article'),
    shared: sources.filter(isShared).length,
  };
}

export function catalogKindCounts(catalog, plugin = 'all') {
  const sources = catalog.sources.filter(source => plugin === 'all' || source.uses.some(use => use.plugin === plugin));
  const count = kind => sources.filter(source => source.kind === kind).length;
  return {
    papers: count('paper'),
    openSource: count('project'),
    formats: count('format'),
    articles: count('article'),
  };
}

export const SITE = 'https://github.com/Technoetic/reference-atlas';
// The form is .github/ISSUE_TEMPLATE/wrong-card.yml, and `source` is the id of its first field.
export function reportURL(source) {
  if (!source) return `${SITE}/issues/new/choose`;
  const url = new URL(`${SITE}/issues/new`);
  url.search = new URLSearchParams({ template: 'wrong-card.yml', title: `틀린 내용: ${source.title}`, source: source.id });
  return url.href;
}
export const externalLink = (href, text, className = '') =>
  `<a${className ? ` class="${className}"` : ''} href="${escapeHTML(href)}" target="_blank" rel="noopener noreferrer">${text} <span aria-hidden="true">↗</span><span class="sr-only">(새 탭)</span></a>`;

/** Links at the foot of every screen. The build writes them into index.html, so they are there without scripts too. */
export const footerLinks = () => ({
  'footer-repositories': repositories.map(({ id, label }) => `<li>${externalLink(repositoryURL(id), escapeHTML(label))}</li>`).join(''),
  'footer-report': `${externalLink(SITE, '이 앱의 저장소')}${externalLink(reportURL(), '틀린 내용 알리기')}`,
});
