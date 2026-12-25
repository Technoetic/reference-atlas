// Answers one question: is this source already in the catalogue?
// scripts/reference_identity.py gives the same answers from the same steps.
import { canonicalKey, editionKey, foldKey, nameKey, tidy } from './identity.mjs';
import rules from './identity-rules.mjs';
import { OWNER, repositories } from './plugins.mjs';

const STOP = new Set('a an and are as at by for from in into is it of on or the to via with'.split(' '));
const ORDINARY = new RegExp(`^(?:${rules.ordinary.join('|')})$`);
const MOST_ORDINARY = 8;
// Addresses and numbers inside a sentence or a citation.
const ADDRESS = /https?:\/\/[^\s<>"'`]+/gi;
const STANDARD = /\b(?:iso|iec)(?:[/ -](?:iso|iec|ieee|astm|cie|ts|tr|pas|dis|fdis|cd)){0,3}[ :-]{0,2}\d{3,5}(?:-\d{1,4})*(?::\d{4})?\b/gi;
const MENTION = new RegExp([ADDRESS.source, /\b10\.\d{4,9}\/[^\s"'`]+/, /\bgithub\.com\/[\w.-]+\/[\w.-]+/, /\barxiv[: ]*\d{4}\.\d{4,5}/, /\b\d{4}\.\d{4,5}\b/,
  /\brfc[ -]?\d{3,5}\b/, /\bdraft-[a-z0-9]+-[a-z0-9-]+/, /\bfips(?: pub)?[ -]?\d{2,3}(?:-\d)?\b/, /\b(?:nist[ -]sp|nist|sp)[ -]?(?:800|1800)-\d+[a-z]?(?:-\d+)?\b(?: part \d\b)?(?: rev\.? ?\d\b)?/,
  /\bcve-\d{4}-\d{4,}/, /\bghsa(?:-[a-z0-9]{4}){3}/, STANDARD.source].map(part => part.source ?? part).join('|'), 'gi');
const LABELLED = new RegExp(`(?:(?:url|link|doi|see|source|available|from|via|at|출처|링크|참고|주소|원문)[\\s:=]*){0,5}${ADDRESS.source}`, 'gi');
const REPOSITORY = /(?<![\w./-])[\w.-]+\/[\w.-]+(?![\w/-])/g;
const VULNERABILITY = /\bcve-\d{4}-\d{4,}|\bghsa(?:-[a-z0-9]{4}){3}/gi;
// A name somebody made up, like A-MEM or AgentDojo. A repository called "position" has nothing to do with "Position: ...".
const COINED = /^(?=[^\s:]{4,}:)[^\s:]*(?:[^A-Za-z\s:]|[a-z][A-Z])/;
// The catalogue describes what these repositories cite, not the repositories themselves.
const CITING = new Set(repositories.flatMap(({ slug, former }) => [slug, ...former.filter(name => !/[ &]/.test(name))])
  .map(name => `github:${OWNER}/${name}`.toLowerCase()));
const MAX_MATCHES = 20;
const SURE = 890000;
const indexes = new WeakMap();

const strongKey = text => {
  const found = typeof text === 'string' ? canonicalKey(text) : null;
  return found && !found.key.startsWith('name:') ? foldKey(found.key) : null;
};
const words = key => {
  const all = key.split(' ');
  const kept = all.filter(word => !STOP.has(word));
  return kept.length ? kept : all;
};
const push = (map, key, value) => {
  const list = map.get(key);
  if (!list) map.set(key, [value]);
  else if (!list.includes(value)) list.push(value);
};

/** "post quantum" and "postquantum" are one name; the numbers of "1 10" and "11 0" stay apart. */
const joinedName = key => key.replace(/(?<![0-9]) | (?![0-9])/g, '');

/** A test for joined names: does the text hold this one from the start of a word to the end of one? A PDF breaks words ("Sys- tems"). */
function holding(wanted) {
  const [joined, starts, ends] = [joinedName(wanted), [], new Set()];
  let at = 0;
  for (const word of wanted.split(' ')) {
    if (joined[at] === ' ') at += 1; // Between two numbers the space is still there.
    starts.push(at);
    ends.add(at += word.length);
  }
  return name => joined.includes(name) && starts.some(start => joined.startsWith(name, start) && ends.has(start + name.length));
}

/** "A-MEM: Agentic Memory for LLM Agents" is called A-MEM. */
const shortName = title => nameKey(title.split(/:|\s[-–—]\s/)[0]);

/** Cards that bear the name of a repository nobody cited, usually the paper it belongs to. */
function relatedPapers(index, folded) {
  const repo = folded.match(/^github:[^/]+\/(.+)$/);
  return repo ? (index.called.get(joinedName(nameKey(repo[1]))) ?? []).filter(source => COINED.test(source.title)) : [];
}

/** The identifiers a text mentions, each once, in order. */
function mentionsIn(text) {
  const keys = new Map();
  for (const part of text.match(MENTION) ?? []) {
    const found = canonicalKey(part);
    if (found && !found.key.startsWith('name:') && !keys.has(foldKey(found.key))) keys.set(foldKey(found.key), found.key);
  }
  return [...keys.values()];
}

/** What a text is about: a vulnerability, or a standard whatever its part and year. */
const subjects = text => [...(text.match(VULNERABILITY) ?? []).map(id => id.toLowerCase()),
  ...(text.match(STANDARD) ?? []).flatMap(part => strongKey(part)?.match(/^iso:\d+/) ?? [])];

/** Looser ties between addresses: a fork, a project page, a package, a publisher's number, a page about the same subject. */
function relations(folded, text) {
  const out = [];
  const repo = folded.match(/^github:([^/]+)\/(.+)$/);
  if (repo) out.push(`pages:${repo[1]}/${repo[2]}`, `project:${repo[2]}`);
  const pages = folded.match(/^url:([a-z0-9-]+)\.github\.io\/([^/?]+)/);
  if (pages) out.push(`pages:${pages[1]}/${pages[2]}`);
  const packaged = folded.match(/^url:(?:npmjs\.com\/package|pypi\.org\/project)\/(?:@([^/]+)\/)?([^/?]+)/);
  if (packaged) out.push(`project:${packaged[2]}`);
  if (packaged?.[1]) out.push(`project:${packaged[1]}-${packaged[2]}`);
  const numbered = folded.match(/^(?:doi:10\.1109\/.+\.|url:ieeexplore\.ieee\.org\/document\/)(\d{6,})$/);
  if (numbered) out.push(`ieee:${numbered[1]}`);
  const article = folded.match(/^(?:doi:10\.1609\/([a-z]+)\..+\.|url:ojs\.aaai\.org\/index\.php\/([a-z]+)\/article\/(?:view|download)\/)(\d+)(?:\/\d+)?$/);
  if (article) out.push(`aaai:${article[1] ?? article[2]}/${article[3]}`);
  return [...out, ...subjects(text)];
}

function buildIndex(catalog) {
  const index = { ids: new Map(), strong: new Map(), cited: new Map(), nearRows: new Map(), editions: new Map(), related: new Map(), owners: new Map(), names: [], words: new Map(), called: new Map(), rows: catalog.cited ?? [] };
  const sources = catalog.sources ?? [];
  for (const source of sources) if (!source.id.startsWith('name:')) index.ids.set(source.id, source);
  const keep = (key, source) => { if (key && !index.strong.has(key)) index.strong.set(key, source); };
  for (const source of sources) for (const key of [source.id, ...(source.keys ?? [])]) keep(strongKey(key), source);
  for (const source of sources) {
    for (const text of [source.url, ...(source.aliases ?? [])]) keep(strongKey(text), source);
    push(index.called, joinedName(shortName(source.title ?? '')), source);
    const names = new Set([source.title, ...(source.aliases ?? [])].filter(text => typeof text === 'string').map(nameKey));
    for (const key of [source.id, ...(source.keys ?? [])]) {
      const folded = strongKey(key);
      if (!folded) { if (key.startsWith('name:')) names.add(nameKey(key.slice(5))); continue; }
      push(index.editions, editionKey(folded), source);
      for (const tie of relations(folded, `${folded} ${source.title}`)) push(index.related, tie, source);
      const repo = folded.match(/^github:([^/]+)\/(.+)$/);
      if (repo) { names.add(nameKey(repo[2])); push(index.owners, repo[1], source); }
    }
    names.delete('');
    for (const key of names) index.names.push({ key, joined: joinedName(key), source, words: [...new Set(words(key))] });
  }
  index.names.forEach((name, at) => { for (const word of name.words) push(index.words, word, at); });
  for (const name of index.names) name.weight = name.words.reduce((sum, word) => sum + rarity(index, word), 0);
  for (const row of index.rows) for (const key of row.keys) {
    const folded = strongKey(key);
    if (folded) index.cited.set(folded, row);
    for (const near of folded ? [editionKey(folded), ...subjects(folded)] : subjects(row.title)) push(index.nearRows, near, row);
  }
  const titles = [...sources.flatMap(source => [source.title, ...(source.aliases ?? [])]), ...index.rows.map(row => row.title)].filter(text => typeof text === 'string');
  index.known = new Set([...index.names.map(name => name.key), ...titles.flatMap(title => [nameKey(title), shortName(title)])].flatMap(name => [name, joinedName(name)]));
  index.known.delete('');
  // Identifiers without editions share nothing.
  index.editions.delete(null);
  index.nearRows.delete(null);
  return index;
}

export function indexOf(catalog) {
  if (!indexes.has(catalog)) indexes.set(catalog, buildIndex(catalog));
  return indexes.get(catalog);
}

const rarity = (index, word) => Math.log((index.names.length + 1) / ((index.words.get(word)?.length ?? 0) + 0.5));

/** One letter added, dropped, changed or swapped. */
export function almostSame(a, b) {
  if (a === b) return true;
  if (Math.abs(a.length - b.length) > 1 || Math.min(a.length, b.length) < 5) return false;
  let start = 0;
  while (start < a.length && a[start] === b[start]) start += 1;
  let end = 0;
  while (end < Math.min(a.length, b.length) - start && a[a.length - 1 - end] === b[b.length - 1 - end]) end += 1;
  const [left, right] = [a.slice(start, a.length - end), b.slice(start, b.length - end)];
  return left.length <= 1 && right.length <= 1
    || (left.length === 2 && right.length === 2 && left[0] === right[1] && left[1] === right[0]);
}

/** Cards whose name fits, best first, as [card, score]. Cards that the text mentions by number score at least `floor`. */
function byName(index, wanted, mentioned = [], floor = 0) {
  const best = new Map();
  // Rounded so that the last digits of a logarithm never decide the order.
  const offer = (source, raw) => { const score = Math.floor(raw * 1e6 + 0.5); if (score > (best.get(source) ?? 0)) best.set(source, score); };
  const [padded, joined, holds] = [` ${wanted} `, joinedName(wanted), holding(wanted)];
  const list = [...new Set(words(wanted))];
  const wantedWeight = list.reduce((sum, word) => sum + rarity(index, word), 0);
  const shared = new Map();
  for (const word of list) {
    const close = index.words.has(word) ? [word] : [...index.words.keys()].filter(known => almostSame(word, known));
    const hit = new Set(close.flatMap(known => index.words.get(known)));
    for (const at of hit) shared.set(at, (shared.get(at) ?? 0) + rarity(index, close[0]));
  }
  index.names.forEach((name, at) => {
    const known = ` ${name.key} `;
    if (name.joined === joined) return offer(name.source, 1);
    if (known.includes(padded) && (wanted.length > 2 || /[^\u0000-\u024f]/.test(wanted))) return offer(name.source, known.startsWith(padded) ? 0.95 : 0.9);
    // Of two names inside one text, the longer one says what the text is about.
    if (name.key.length > 4 && name.weight >= 7.5 && holds(name.joined)) return offer(name.source, 0.85 + 0.04 * Math.min(1, name.weight / wantedWeight));
    if (wanted.length > 4 && name.key.includes(wanted)) return offer(name.source, 0.7);
    const overlap = 2 * (shared.get(at) ?? 0) / (wantedWeight + name.weight);
    if (overlap >= 0.72 && list.length > 1) offer(name.source, overlap * 0.8);
    return undefined;
  });
  for (const source of index.called.get(joined) ?? []) offer(source, 0.95);
  for (const source of mentioned) best.set(source, Math.max(floor, (best.get(source) ?? 0) + 50000));
  const order = (a, b) => (a === b ? 0 : a < b ? -1 : 1);
  return [...best].sort((a, b) => b[1] - a[1] || order(a[0].title, b[0].title));
}

function answer(status, key, basis, matches = [], cited = []) {
  const unique = [...new Set(matches)];
  return { status, key, basis, matches: unique.slice(0, MAX_MATCHES), matchCount: unique.length, cited };
}

/** What the catalogue holds for one identifier: the same source, another version of it, a related page, or null. */
function lookUp(index, key, text) {
  const folded = foldKey(key);
  const known = index.strong.get(folded);
  if (known) return answer('known', key, 'identifier', [known]);
  if (index.cited.has(folded)) return answer('cited', key, 'identifier', [], [index.cited.get(folded)]);
  if (CITING.has(folded)) return answer('not_found', key, 'citing');
  const edition = editionKey(folded);
  const page = edition?.split('?')[0];
  const editions = index.editions.get(edition) ?? (page?.includes('/') && index.editions.get(page));
  if (editions) return answer('possible', key, 'version', editions);
  const ties = relations(folded, text).flatMap(tie => index.related.get(tie) ?? []);
  const owner = folded.match(/^url:github\.com\/([^/?]+)$/);
  if (owner) ties.push(...(index.owners.get(owner[1]) ?? []));
  if (ties.length) return answer('possible', key, 'related', ties);
  const rows = index.nearRows.get(edition);
  if (rows) return answer('cited', key, 'version', [], rows);
  const about = subjects(folded).flatMap(id => index.nearRows.get(id) ?? []);
  if (about.length) return answer('cited', key, 'related', [], about);
  const papers = relatedPapers(index, folded);
  return papers.length ? answer('possible', key, 'related', papers) : null;
}

/** status: known, possible, cited (named in a repository but has no card), not_found or invalid. */
export function findMatches(catalog, input) {
  const found = canonicalKey(input);
  const text = typeof input === 'string' ? tidy(input) : '';
  const index = indexOf(catalog);
  const own = index.ids.get(text);
  if (own) return answer('known', own.id, 'identifier', [own]);
  if (!found) return findMentioned(index, text);
  const { key } = found;
  if (key.startsWith('name:')) return findName(index, text.replace(/^name:/i, ''), key);
  // Without a scheme the text may be a name with dots and slashes in it.
  return lookUp(index, key, text) ?? (/^[a-z+]+:/i.test(text) ? answer('not_found', key, null) : findName(index, text, key));
}

/** A text that is no name either: an address with spaces in it, or one with words around it. */
function findMentioned(index, text) {
  const whole = /^https?:\/\/\S+\s/i.test(text) && index.strong.get(strongKey(text.replace(/\s/g, '%20')));
  if (whole) return answer('known', whole.id, 'identifier', [whole]);
  const [first] = mentionsIn(text);
  return first ? findName(index, text, first) : answer('invalid', null, null);
}

/** The names left when ordinary words before and after are dropped, as few as possible first: "the a mem paper" -> "a mem". */
function* bareNames(key) {
  const all = key.split(' ');
  const first = all.findIndex(word => !ORDINARY.test(word));
  if (first < 0) return;
  const after = all.length - 1 - all.findLastIndex(word => !ORDINARY.test(word));
  const [most, last] = [Math.min(first, MOST_ORDINARY), Math.min(after, MOST_ORDINARY)];
  for (let dropped = 1; dropped <= most + last; dropped += 1) {
    for (let head = Math.max(0, dropped - last); head <= Math.min(most, dropped); head += 1) yield all.slice(head, all.length - dropped + head).join(' ');
  }
}

/** "owner/repository" inside a text counts only when the catalogue knows it: "and/or" looks the same. */
const repositoriesIn = (index, text) => (text.match(REPOSITORY) ?? []).map(pair => strongKey(`github:${pair}`))
  .filter(folded => index.strong.has(folded) || index.cited.has(folded));

function findName(index, text, key) {
  // "owner/repository" and "example.org" are identifiers only when the catalogue knows them.
  for (const guess of [`github:${text}`, `https://${text}`]) {
    if (!/^[\w.-]+(?:\/[\w.-]+)?$/.test(text)) break;
    const folded = strongKey(guess);
    if (folded && (index.strong.has(folded) || index.cited.has(folded) || CITING.has(folded))) return lookUp(index, canonicalKey(guess).key, text);
  }
  const answers = [...mentionsIn(text), ...repositoriesIn(index, text)].map(mention => lookUp(index, mention, mention)).filter(Boolean);
  const wanted = nameKey(text);
  if (!answers.length && !index.known.has(joinedName(wanted))) {
    const name = [...bareNames(wanted)].find(bare => index.known.has(joinedName(bare)));
    if (name) return findName(index, name, `name:${name}`);
  }
  const pick = status => answers.filter(row => row.status === status);
  const mentioned = pick('known').flatMap(row => row.matches);
  // An address decides. A number ranks above a name inside the text and below a name that is the whole text.
  const named = byName(index, nameKey(text.replace(LABELLED, ' ')), mentioned, /https?:\/\//i.test(text) ? 1000001 : SURE);
  // A number in the title of the card found is a part of that name.
  const inside = new Set(named.slice(0, 1).flatMap(([source]) => mentionsIn(source.title)).map(foldKey));
  const rows = pick('cited').filter(row => row.basis === 'identifier' && !inside.has(foldKey(row.key))).flatMap(row => row.cited);
  if (rows.length && !(named[0]?.[1] >= SURE)) return answer('cited', key, 'mentioned', [], [...new Set(rows)]);
  if (named.length) return answer('possible', key, mentioned.length ? 'mentioned' : 'name', named.map(([source]) => source));
  const near = pick('possible').flatMap(row => row.matches);
  if (near.length) return answer('possible', key, 'related', near);
  const short = shortName(text);
  const cited = [...pick('cited').flatMap(row => row.cited), ...index.rows.filter(row => {
    const name = nameKey(row.title);
    return wanted.length > 3 && (name.includes(wanted) || name === short || joinedName(name) === joinedName(wanted));
  })];
  return cited.length ? answer('cited', key, 'name', [], [...new Set(cited)]) : answer('not_found', key, null);
}

/** True when the text is or holds an address or a number, rather than words to search for. */
export function isIdentifier(text) {
  const found = canonicalKey(text);
  if (found && !found.key.startsWith('name:')) return true;
  return /^(?:https?:|arxiv:|doi:|github:)/i.test(String(text).trim()) || mentionsIn(String(text)).length > 0;
}

/** Rows without a card that fit the words typed into the search box. */
export function citedMatches(catalog, query) {
  const folded = strongKey(query);
  const wanted = nameKey(query);
  return (catalog.cited ?? []).filter(row => (folded && row.keys.some(key => strongKey(key) === folded))
    || (wanted.length > 2 && nameKey(`${row.title} ${row.keys.join(' ')}`).includes(wanted)));
}
