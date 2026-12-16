import { canonicalKey, nameKey } from './identity.mjs';
import { releases } from './release-index.mjs';
import { PLUGINS, canonicalPlugin } from './plugins.mjs';

export function findMatches(catalog, input) {
  const identity = canonicalKey(input);
  if (!identity) return { status: 'invalid', key: null, matches: [] };
  const { key } = identity, sources = catalog.sources ?? [];
  const direct = sources.find(s => s.id === input.trim());
  if (direct && !direct.id.startsWith('name:')) return { status:'known', key:direct.id, matches:[direct] };
  if (key.startsWith('github:') && input.includes('/blob/')) {
    const cited = sources.filter(s => s.sourceLinkType === 'citation' && [s.url, ...s.aliases].includes(input.trim()));
    if (cited.length) return { status: 'possible', key: cited[0].id, matches: cited };
  }
  if (!key.startsWith('name:')) {
    const matches = sources.filter(s => s.id === key || s.keys?.includes(key));
    return { status: matches.length ? 'known' : 'not_found', key, matches };
  }
  const needle = key.slice(5);
  const matches = sources.filter(s => s.keys?.includes(key) || [s.title, ...(s.aliases ?? [])]
    .filter(x => typeof x === 'string').map(nameKey)
    .some(name => name === needle || (needle.length >= 5 && name.includes(needle))));
  return { status: matches.length ? 'possible' : 'not_found', key, matches };
}

export const releaseId = row => row.date + '-' + row.total + '-' + Object.values(row.versions).map(v => v[1]).join('-');
const added = new Map();
for (const row of releases) for (const id of row.added) if (!added.has(id)) added.set(id, row);
export const addedIn = id => added.get(id);

export function filterSources(catalog, {plugin='all', compare='', kind='all', query='', sort='title', tag='all', release=''}={}) {
  plugin = canonicalPlugin(plugin);
  compare = canonicalPlugin(compare);
  const q = query.trim().toLocaleLowerCase();
  const identity = q ? canonicalKey(query) : null;
  const exact = identity && !identity.key.startsWith('name:') ? new Set(findMatches(catalog, query).matches) : null;
  // A repository URL browses its references. Never treat the citing repository
  // itself as a known external work in the identity registry.
  const owner = 'github:technoetic/';
  const candidate = identity?.key.startsWith(owner) ? identity.key.slice(owner.length) : q;
  const repository = q && !exact?.size && Object.keys(PLUGINS).find(id =>
    canonicalPlugin(candidate) === id || q === PLUGINS[id].label.toLowerCase());
  const batch = release && release !== 'recent' ? new Set(releases.find(row => releaseId(row) === release)?.added ?? []) : null;
  const result = (catalog.sources ?? []).filter(source => {
    const plugins = new Set(source.uses.map(use => use.plugin));
    if (plugin === 'shared' && plugins.size < 2) return false;
    if (!['all','shared'].includes(plugin) && !plugins.has(plugin)) return false;
    if (compare && !plugins.has(compare)) return false;
    if (kind !== 'all' && source.kind !== kind) return false;
    if (tag && tag !== 'all' && !source.tags.includes(tag)) return false;
    if (batch && !batch.has(source.id)) return false;
    if (release === 'recent' && !added.has(source.id)) return false;
    if (!q) return true;
    if (exact?.size) return exact.has(source);
    if (repository) return plugins.has(repository);
    const text = [source.id, source.title, ...(source.aliases ?? []), ...(source.tags ?? []), ...(source.keys ?? [])].join(' ').toLocaleLowerCase();
    return text.includes(q) || (identity?.key.startsWith('name:') && source.keys?.includes(identity.key));
  });
  const title = (a,b) => a.title.localeCompare(b.title,'ko',{sensitivity:'base'});
  result.sort((a,b) => {
    if (sort === 'recent') return (releases.indexOf(added.get(a.id)) >>> 0) - (releases.indexOf(added.get(b.id)) >>> 0) || title(a,b);
    if (sort === 'year-desc' || sort === 'year-asc') {
      if (a.year == null) return b.year == null ? title(a,b) : 1;
      if (b.year == null) return -1;
      return (sort === 'year-desc' ? b.year-a.year : a.year-b.year) || title(a,b);
    }
    if (sort === 'connections') return b.uses.length-a.uses.length || title(a,b);
    return title(a,b);
  });
  return result;
}

export const PAGE_SIZE = 18;
export function sourcePage(sources, requested) {
  const pages = Math.max(1, Math.ceil(sources.length / PAGE_SIZE));
  const page = Math.min(pages, Math.max(1, Number.isSafeInteger(Number(requested)) ? Number(requested) : 1));
  const start = (page - 1) * PAGE_SIZE;
  return {page, pages, start, rows: sources.slice(start, start + PAGE_SIZE)};
}
