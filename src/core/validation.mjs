// What a well-formed catalogue looks like, checked before anything is drawn.
// scripts/catalog_rules.py applies the same rules before anything is published.
import { canonicalKey } from './identity.mjs';
import { OWNER, PLUGINS, repository } from './plugins.mjs';
import WORDS from './words.mjs';

const KINDS = new Set([...Object.keys(WORDS.kinds), 'research-name']);
const ROLES = new Set(['reference', 'background', 'unresolved']);
const STATUSES = new Set(Object.keys(WORDS.statuses));
const YEAR_BASES = new Set(Object.keys(WORDS.years));
const REASONS = new Set(Object.keys(WORDS.reasons));
const VERSION = /^v(\d+)\.(\d+)\.(\d+)$/;
const COMMIT = /^[0-9a-f]{40}$/;

const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const isText = value => typeof value === 'string' && value.trim() !== '';
const areTexts = value => Array.isArray(value) && value.every(isText);
const isCount = value => Number.isInteger(value) && value > 0;
const isVersion = value => typeof value === 'string' && VERSION.test(value);

export class CatalogError extends Error {
  constructor(where, problem) {
    super('출처 목록의 형식 또는 인용 근거가 올바르지 않습니다.', { cause: `${where}: ${problem}` });
  }
}
const need = (fine, where, problem) => { if (!fine) throw new CatalogError(where, problem); };

function isOlder(left, right) {
  const [a, b] = [left, right].map(text => text.match(VERSION).slice(1).map(BigInt));
  const at = a.findIndex((part, i) => part !== b[i]);
  return at !== -1 && a[at] < b[at];
}

function historicalPins({ snapshots = {}, historicalSnapshots: history = {} }) {
  need(isObject(snapshots) && isObject(history), 'snapshots', 'must be objects');
  for (const [plugin, row] of Object.entries(snapshots)) need(isObject(row) && isVersion(row.version), `snapshots.${plugin}`, 'needs a version');
  const pins = new Map();
  for (const [plugin, entries] of Object.entries(history)) {
    const where = `historicalSnapshots.${plugin}`;
    need(Object.hasOwn(PLUGINS, plugin) && Array.isArray(entries), where, 'unknown repository');
    const current = snapshots[plugin];
    for (const entry of entries) {
      need(isObject(entry) && isObject(current), where, 'needs a current snapshot beside it');
      const { commit, version, url } = entry;
      need(typeof commit === 'string' && COMMIT.test(commit) && isVersion(version), where, 'needs a commit and a version');
      need(isVersion(current.version) && isOlder(version, current.version) && commit !== current.commit && !pins.has(`${plugin} ${version}`),
        where, 'must be older than the current snapshot');
      need(String(url).toLowerCase() === `https://github.com/${OWNER}/${repository(plugin)}/tree/${commit}`.toLowerCase(), where, 'wrong address');
      pins.set(`${plugin} ${version}`, commit);
    }
  }
  return pins;
}

function checkEvidence(row, plugin, where, catalog, pins, quoted) {
  need(isObject(row) && isText(row.file), where, 'needs a file');
  const { file, line, url } = row;
  need(!/[\\:]|^\//.test(file) && !file.split('/').some(part => part === '.' || part === '..'), where, 'unsafe file');
  need(isCount(line), where, 'needs a line number');
  need(!Object.hasOwn(row, 'lineEnd') || (isCount(row.lineEnd) && row.lineEnd > line), where, 'lineEnd must follow line');
  need(!quoted || isText(row.excerpt), where, 'needs a quotation');
  const before = `https://github.com/${OWNER}/${repository(plugin)}/blob/`;
  const after = `/${file}#L${line}`;
  need(typeof url === 'string' && url.slice(0, before.length).toLowerCase() === before.toLowerCase() && url.endsWith(after),
    where, 'address does not match file and line');
  const commit = url.slice(before.length, -after.length);
  need(COMMIT.test(commit), where, 'address must pin a commit');
  const current = catalog.snapshots?.[plugin];
  if (Object.hasOwn(row, 'historical')) {
    need(row.historical === true && current && current.commit !== commit && pins.get(`${plugin} ${row.version}`) === commit, where, 'unknown historical snapshot');
  } else need(!current || current.commit === commit, where, 'differs from the current snapshot');
}

function checkUses(row, where, catalog, pins, quoted = true) {
  need(Array.isArray(row.uses) && row.uses.length, where, 'needs a use');
  const seen = new Set();
  for (const use of row.uses) {
    need(isObject(use) && typeof use.plugin === 'string' && Object.hasOwn(PLUGINS, use.plugin) && !seen.has(use.plugin), where, 'unknown or repeated repository');
    seen.add(use.plugin);
    if (quoted) {
      need(ROLES.has(use.role) && (!Object.hasOwn(use, 'status') || STATUSES.has(use.status)), where, 'unknown role or status');
      need(['purpose', 'caution'].every(field => !Object.hasOwn(use, field) || isText(use[field])), where, 'empty purpose or caution');
    }
    // The light index the app draws lists from carries the number of quotations instead of the quotations.
    if (quoted && !Object.hasOwn(use, 'evidence') && isCount(use.count)) continue;
    need(Array.isArray(use.evidence) && use.evidence.length, where, 'needs evidence');
    for (const line of use.evidence) checkEvidence(line, use.plugin, `${where} ${use.plugin}`, catalog, pins, quoted);
  }
}

function checkSource(source, topics, strong) {
  const { id: where, year, url, tags, aliases, keys } = source;
  need(KINDS.has(source.kind) && isText(source.title), where, 'unknown kind or empty title');
  need(year == null || (Number.isInteger(year) && year >= 1000 && year <= 3000), where, 'impossible year');
  need(!Object.hasOwn(source, 'yearBasis') || (year != null && YEAR_BASES.has(source.yearBasis)), where, 'unknown yearBasis');
  need(areTexts(tags) && areTexts(aliases), where, 'tags and aliases must be lists of words');
  need(!topics.size || (tags.length >= 1 && tags.length <= 3 && new Set(tags).size === tags.length && tags.every(tag => topics.has(tag))),
    where, 'needs one to three known topics');
  need(['summary', 'firstAuthor'].every(field => !Object.hasOwn(source, field) || isText(source[field])), where, 'empty summary or author');
  need(!Object.hasOwn(source, 'authorCount') || isCount(source.authorCount), where, 'impossible number of authors');
  need(url == null || (typeof url === 'string' && /^https?:\/\//i.test(url) && canonicalKey(url)?.canonicalUrl), where, 'unusable address');
  need(areTexts(keys) && keys.length, where, 'needs a key');
  for (const key of keys) {
    if (key.startsWith('name:')) continue;
    need(!strong.has(key), where, `${key} already belongs to ${strong.get(key)}`);
    strong.set(key, where);
  }
}

/**
 * A tab left open can be older than the catalogue it reads next. It leaves out the uses it cannot show, those of
 * a repository it does not know or with an empty quotation, and what has no use left. All else must still be valid.
 */
export function leaveOutUnknown(catalog) {
  if (!isObject(catalog) || !Array.isArray(catalog.sources)) return catalog;
  const isKnown = plugin => Object.hasOwn(PLUGINS, plugin);
  const isQuoted = use => !Array.isArray(use.evidence) || use.evidence.every(row => isText(row?.excerpt));
  const pins = rows => (isObject(rows) ? Object.fromEntries(Object.entries(rows).filter(([plugin]) => isKnown(plugin))) : rows);
  const usable = (rows, fits) => rows.flatMap(row => {
    if (!Array.isArray(row?.uses) || !row.uses.length) return [row];
    const uses = row.uses.filter(use => !isText(use?.plugin) || (isKnown(use.plugin) && fits(use)));
    return uses.length ? [{ ...row, uses }] : [];
  });
  const sources = usable(catalog.sources, isQuoted);
  const left = new Set(sources.map(row => row?.id));
  const gone = new Set(catalog.sources.map(row => row?.id).filter(id => !left.has(id)));
  return {
    ...catalog,
    snapshots: pins(catalog.snapshots),
    historicalSnapshots: pins(catalog.historicalSnapshots),
    sources: sources.map(row => (Array.isArray(row?.related) ? { ...row, related: row.related.filter(id => !gone.has(id)) } : row)),
    cited: Array.isArray(catalog.cited) ? usable(catalog.cited, () => true).map(row => (gone.has(row?.see) ? { ...row, see: null } : row)) : catalog.cited,
  };
}

/** Returns the catalogue, or throws at the first thing the app could not show. */
export function validateCatalog(catalog) {
  need(isObject(catalog) && catalog.schemaVersion === 1 && Array.isArray(catalog.sources), 'catalog', 'needs schemaVersion 1 and sources');
  const pins = historicalPins(catalog);
  const { topics: listed = [], tagAliases: renamed = {}, cited = [] } = catalog;
  need(Array.isArray(listed) && listed.every(row => isObject(row) && isText(row.name) && isText(row.text)), 'topics', 'need a name and a text');
  const topics = new Set(listed.map(row => row.name));
  need(topics.size === listed.length, 'topics', 'repeated name');
  need(isObject(renamed) && Object.values(renamed).every(name => topics.has(name)), 'tagAliases', 'must lead to a topic');
  const ids = new Set();
  const strong = new Map();
  catalog.sources.forEach((source, at) => {
    need(isObject(source) && isText(source.id) && !ids.has(source.id), `sources[${at}]`, 'missing or repeated id');
    ids.add(source.id);
    checkSource(source, topics, strong);
    checkUses(source, source.id, catalog, pins);
  });
  for (const { id, related = [] } of catalog.sources) {
    need(areTexts(related) && related.every(other => ids.has(other) && other !== id), id, 'related must name other cards');
  }
  need(Array.isArray(cited), 'cited', 'must be a list');
  for (const row of cited) {
    need(isObject(row) && areTexts(row.keys) && row.keys.length && isText(row.title), 'cited', 'needs keys and a title');
    const where = `cited ${row.keys[0]}`;
    need(REASONS.has(row.reason) && (row.see == null || ids.has(row.see)), where, 'unknown reason or card');
    for (const key of row.keys) {
      need(!strong.has(key), where, `${key} already belongs to ${strong.get(key)}`);
      strong.set(key, where);
    }
    checkUses(row, where, catalog, pins, false);
  }
  return catalog;
}
