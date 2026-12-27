// The questions a screen asks of the catalogue: which cards, in what order, on which page.
import { canonicalKey, nameKey } from './identity.mjs';
import { findMatches, isIdentifier } from './lookup.mjs';
import { OWNER, PLUGINS, canonicalPlugin, repository } from './plugins.mjs';
import { releases } from './release-index.mjs';
import { searchSources } from './search.mjs';

export { citedMatches, findMatches, isIdentifier } from './lookup.mjs';
export { explainMatch } from './search.mjs';

export const releaseId = row => row.date + '-' + row.total + '-' + Object.values(row.versions).map(v => v[1]).join('-');
const added = new Map();
for (const row of releases) for (const id of row.added) if (!added.has(id)) added.set(id, row);
export const addedIn = id => added.get(id);

/** The current name of a topic; links made with the old names keep working. */
export const canonicalTag = ({ tagAliases = {} }, tag) => (Object.hasOwn(tagAliases, tag) ? tagAliases[tag] : tag);

const lines = source => source.uses.reduce((sum, use) => sum + (use.count ?? use.evidence?.length ?? 0), 0);
const byTitle = (a, b) => a.title.localeCompare(b.title, 'ko', { sensitivity: 'base' });
const place = source => releases.indexOf(added.get(source.id)) >>> 0;
const byYear = direction => (a, b) => {
  if (a.year == null || b.year == null) return (a.year == null) - (b.year == null);
  return direction * (a.year - b.year);
};
const ORDERS = {
  title: () => 0,
  recent: (a, b) => place(a) - place(b),
  'year-desc': byYear(-1),
  'year-asc': byYear(1),
  connections: (a, b) => b.uses.length - a.uses.length,
  citations: (a, b) => lines(b) - lines(a),
};

const OWNED = `${OWNER.toLowerCase()}/`;

/** One of the seven repositories, when the text is its name or its address. */
function citingRepository(query) {
  const text = query.trim().toLowerCase();
  const address = canonicalKey(query)?.key.toLowerCase().replace(/^github:/, '') ?? '';
  const name = [text, address].find(value => value.startsWith(OWNED))?.slice(OWNED.length) ?? text;
  return Object.keys(PLUGINS).find(id => name === repository(id) || canonicalPlugin(name) === id || name === PLUGINS[id].label.toLowerCase());
}

/** What a repository cites. "EPCIS" is also the name of a standard, so the cards called so come first. */
function citedBy(all, citing) {
  const cites = all.filter(source => source.uses.some(use => use.plugin === citing)).sort(byTitle);
  const heads = new Map(cites.map(source => [{ id: '', keys: [], tags: [], uses: [], title: source.title, aliases: source.aliases, summary: source.summary }, source]));
  // The id is the shorter name: few cards hold both words of "EPCIS & CBV".
  const named = [PLUGINS[citing].label, citing].flatMap(text => {
    const { scores, partial } = searchSources({ sources: [...heads.keys()] }, nameKey(text));
    return partial ? [] : [...scores.keys()].sort((a, b) => scores.get(b) - scores.get(a)).map(head => heads.get(head));
  });
  // One repository may cite another, which then has a card of its own.
  const own = all.filter(source => source.keys.includes(`github:${OWNED}${repository(citing)}`));
  return { rows: [...new Set([...own, ...named, ...cites])], ranked: true, citing: { id: citing, own, named: named.filter(source => !own.includes(source)) } };
}

/** What the words in the search box select: a repository's cards, one known source, or cards rated by fit. */
function select(catalog, query) {
  const all = catalog.sources ?? [];
  const citing = citingRepository(query);
  if (citing) return citedBy(all, citing);
  const { matches, basis } = isIdentifier(query) ? findMatches(catalog, query) : { matches: [] };
  if (matches.length && basis !== 'mentioned') return { rows: matches, ranked: true };
  const { scores, partial } = searchSources(catalog, query);
  if (matches.length) {
    // Words around a number: the cards that hold all of them follow the card the number names.
    const others = partial ? [] : [...scores.keys()].sort((a, b) => scores.get(b) - scores.get(a));
    return { rows: [...new Set([...matches, ...others])], ranked: true };
  }
  if (scores.size && !partial) return { rows: [...scores.keys()], scores };
  // A misspelt title says more than a card that holds one of its words.
  const near = findMatches(catalog, query);
  if (near.matches.length) return { rows: near.matches, ranked: true };
  return { rows: [...scores.keys()], scores, partial };
}

/**
 * Cards after every filter, in order. The list carries `partial: true` when no card
 * holds all the words and the nearest ones are shown instead, and `citing` when the
 * words name one of the seven repositories: its id, whether its own card is in the list,
 * and whether cards called by that name come first.
 */
export function filterSources(catalog, { query = '', plugin = 'all', compare = '', kind = 'all', status = 'all', tag = 'all', release = '', sort = '' } = {}) {
  const only = canonicalPlugin(plugin) || 'all';
  const also = canonicalPlugin(compare);
  const topic = canonicalTag(catalog, tag);
  const batch = release && release !== 'recent' ? new Set(releases.find(row => releaseId(row) === release)?.added ?? []) : null;
  const words = query.trim();
  const found = words ? select(catalog, words) : { rows: catalog.sources ?? [] };
  const rows = found.rows.filter(source => {
    const cites = id => source.uses.some(use => use.plugin === id);
    if (only === 'shared' ? new Set(source.uses.map(use => use.plugin)).size < 2 : only !== 'all' && !cites(only)) return false;
    if (also && !cites(also)) return false;
    if (kind && kind !== 'all' && source.kind !== kind) return false;
    if (status && status !== 'all') {
      // With one repository chosen, the reader asks how that repository used it.
      const uses = only === 'all' || only === 'shared' ? source.uses : source.uses.filter(use => use.plugin === only);
      if (!uses.some(use => use.status === status)) return false;
    }
    if (topic && topic !== 'all' && !source.tags.includes(topic)) return false;
    if (release === 'recent') return added.has(source.id);
    return !batch || batch.has(source.id);
  });
  const order = Object.hasOwn(ORDERS, sort) && ORDERS[sort];
  if (order) rows.sort((a, b) => order(a, b) || byTitle(a, b));
  else if (found.scores) rows.sort((a, b) => found.scores.get(b) - found.scores.get(a) || b.uses.length - a.uses.length || byTitle(a, b));
  else if (!found.ranked) rows.sort(byTitle);
  if (found.partial) rows.partial = true;
  if (found.citing) {
    const { id, own, named } = found.citing;
    rows.citing = { id, own: rows.some(row => own.includes(row)), named: !order && rows.some(row => named.includes(row)) };
  }
  return rows;
}

export const PAGE_SIZE = 24;
export const LIST_SIZE = 50;
export function sourcePage(sources, requested, size = PAGE_SIZE) {
  const pages = Math.max(1, Math.ceil(sources.length / size));
  const page = Math.min(pages, Math.max(1, Number.isSafeInteger(Number(requested)) ? Number(requested) : 1));
  const start = (page - 1) * size;
  return { page, pages, start, rows: sources.slice(start, start + size) };
}
