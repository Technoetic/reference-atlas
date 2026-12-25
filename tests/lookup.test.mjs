// "Have we already cited this?", as the web app answers it.
// tests/test_lookup.py asks the command line the same questions from the same fixtures.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { canonicalKey, editionKey, foldKey, nameKey } from '../src/core/identity.mjs';
import { canonicalTag, filterSources } from '../src/core/catalog.mjs';
import { almostSame, citedMatches, findMatches, isIdentifier } from '../src/core/lookup.mjs';
import { sourcePath, sourceSlug } from '../src/core/slug.mjs';
import { answerFor } from '../src/screens/answer.mjs';
import { findSource } from '../src/screens/detail.mjs';

const read = async path => JSON.parse(await readFile(new URL(path, import.meta.url), 'utf8'));
const catalog = await read('../data/catalog.json');
const cases = await read('./fixtures/identity-cases.json');
const editions = await read('./fixtures/lookup-editions.json');
const groups = await read('./fixtures/lookup-real-texts.json');
const old = await read('./fixtures/lookup-regression.json');
const names = await read('./fixtures/lookup-names.json');
const nasty = await read('./fixtures/lookup-nasty.json');
const small = await read('./fixtures/lookup-small.json');
const strangers = await read('./fixtures/lookup-strangers.json');

const PARTICLE = /[a-z0-9](?:을|를|에서)$/i;
const holder = new Map(catalog.sources.flatMap(source => [source.id, ...source.keys].map(key => [key, source])));
const isName = key => key.startsWith('name:');
const keyOf = text => canonicalKey(text)?.key ?? null;
const editionOf = text => editionKey(foldKey(keyOf(text)));
const found = ({ status }) => status === 'known' || status === 'possible';
const show = ({ status, basis, matches, cited }) => [status, basis, ...matches.slice(0, 3).map(row => row.id), ...cited.map(row => row.title)].join(' ');

/** Reports every wrong row at once, so that one mistake does not hide the next. */
function allRight(wrong, asked) {
  assert.ok(asked > 0, 'nothing was asked');
  assert.equal(wrong.length, 0, `${wrong.length} of ${asked} are wrong:\n  ${wrong.slice(0, 25).join('\n  ')}`);
}

/** Asks one question for each card and gathers the cards whose answer does not fit. */
function askAll(sources, question, fits) {
  const wrong = [];
  for (const source of sources) {
    const text = question(source);
    const answer = findMatches(catalog, text);
    if (!fits(answer, source)) wrong.push(`${JSON.stringify(text)} -> ${show(answer)}, not ${source.id}`);
  }
  allRight(wrong, sources.length);
}

const isKnown = (answer, source) => answer.status === 'known' && answer.matches.length === 1 && answer.matches[0] === source;
const isFound = (answer, source) => found(answer) && answer.matches.includes(source);
// Two cards may share one title; either may come first then.
const isFirst = (answer, source) => isFound(answer, source) && nameKey(answer.matches[0].title) === nameKey(source.title);

const wrongKeys = rows => rows.filter(({ input, key }) => keyOf(input) !== key)
  .map(({ input, key }) => `${JSON.stringify(input)} -> ${keyOf(input)}, not ${key}`);

test('every way of writing an identifier leads to its key, and near misses do not', () => {
  const rows = cases.filter(({ input }) => !PARTICLE.test(input));
  allRight(wrongKeys(rows), rows.length);
});

test('a Korean particle after an identifier is not part of it', () => {
  const rows = cases.filter(({ input }) => PARTICLE.test(input));
  allRight(wrongKeys(rows), rows.length);
});

test('an old arXiv number with a subject class is not taken for a web address', () => {
  assert.equal(keyOf('arXiv:math.GT/0309136'), 'arxiv:math/0309136');
  assert.equal(keyOf('math.GT/0309136'), 'arxiv:math/0309136');
});

test('what is not a text, or far too long, names nothing', () => {
  for (const value of [null, undefined, 25, {}, ['RFC 9846'], 'a'.repeat(8193)]) assert.equal(canonicalKey(value), null);
  assert.equal(keyOf('a'.repeat(8192)), `name:${'a'.repeat(8192)}`);
});

test('a key tells the kind of a work and where it can be read', () => {
  const kinds = [
    ['arXiv:2502.12110v3', 'paper', 'https://arxiv.org/abs/2502.12110'],
    ['10.1145/3654991', 'paper', 'https://doi.org/10.1145/3654991'],
    ['git@github.com:Owner/Repo.git', 'project', 'https://github.com/owner/repo'],
    ['cve-2025-1094', 'reference', 'https://www.cve.org/CVERecord?id=CVE-2025-1094'],
    ['GHSA-w4x8-gwcm-g4xf', 'reference', 'https://github.com/advisories/GHSA-W4X8-GWCM-G4XF'],
    ['https://Example.org/Page/?utm_source=x#top', 'reference', 'https://example.org/Page'],
    ['ISO/IEC 15426-1:2023', 'reference', 'https://www.iso.org/search.html?q=15426-1'],
    ['A-MEM', 'research-name', null],
  ];
  for (const [text, kind, canonicalUrl] of kinds) {
    const { key, ...rest } = canonicalKey(text);
    assert.deepEqual(rest, { kind, canonicalUrl }, text);
  }
});

test('scheme, www, letter case, escapes and index pages do not make another source', () => {
  const same = [
    ['http://example.org/Guide', 'https://www.example.org/guide/'],
    ['https://example.org/guide/index.html', 'https://example.org/guide'],
    ['https://example.org/%EB%85%BC%EB%AC%B8', 'https://example.org/논문'],
    ['https://example.org/guide?b=2&a=1', 'https://example.org/guide?a=1&b=2'],
  ];
  const different = [
    ['https://example.org/guide', 'https://example.org/guides'],
    ['https://example.org/guide?a=1', 'https://example.org/guide?a=2'],
    ['https://docs.example.org/guide', 'https://example.org/guide'],
    ['https://example.org/index-of-terms.html', 'https://example.org/'],
  ];
  for (const [a, b] of same) assert.equal(foldKey(keyOf(a)), foldKey(keyOf(b)), `${a} and ${b}`);
  for (const [a, b] of different) assert.notEqual(foldKey(keyOf(a)), foldKey(keyOf(b)), `${a} and ${b}`);
});

test('versions and languages of one document share an edition, other documents do not', () => {
  for (const { same, other } of editions) {
    const [edition] = same.map(editionOf);
    assert.ok(edition, same[0]);
    for (const text of same) assert.equal(editionOf(text), edition, text);
    for (const text of other) assert.notEqual(editionOf(text), edition, text);
  }
});

test('each kind of answer, on a small catalogue', () => {
  const wrong = [];
  for (const { input, status, basis, matches = [], cited = [] } of small.answers) {
    const answer = findMatches(small.catalog, input);
    const wanted = [status, basis, ...matches, ...cited].join(' ');
    if (show(answer) !== wanted || answer.matchCount !== matches.length) wrong.push(`${JSON.stringify(input)} -> ${show(answer)}, not ${wanted}`);
  }
  allRight(wrong, small.answers.length);
});

test('ordinary words around a name, a repository inside a text and ISO numbers', () => {
  const rows = Object.entries(names.answers).flatMap(([wanted, texts]) => texts.map(text => [text, wanted]));
  const wrong = rows.map(([text, wanted]) => {
    const { status, basis, matches, cited } = findMatches(names.catalog, text);
    return [text, [status, basis ?? '-', matches[0]?.id ?? cited[0]?.keys[0] ?? '-'].join(' '), wanted];
  }).filter(([, got, wanted]) => got !== wanted);
  allRight(wrong.map(([text, got, wanted]) => `${JSON.stringify(text)} -> ${got}, not ${wanted}`), rows.length);
});

test('no text keeps the search busy', () => {
  const { heads, units, tails, sizes } = nasty;
  const texts = units.flatMap((unit, at) => heads.flatMap((head, by) => sizes.map((size, on) =>
    (head + unit.repeat(size / unit.length + 1).slice(0, size)).slice(0, size) + tails[(at + by + on) % tails.length]))).sort((a, b) => a.length - b.length);
  findMatches(catalog, 'the index is built once');
  const slow = [];
  for (const text of texts) {
    const start = process.cpuUsage();
    findMatches(catalog, text);
    // The answer on the screen looks the same text up once more.
    if (text.length < 300) answerFor(catalog, text);
    const { user, system } = process.cpuUsage(start);
    // Processor time, so that a busy computer does not count; it is told in steps of 16 ms on Windows.
    const spent = (user + system) / 1e6;
    if (spent <= (text.length < 300 ? 0.2 : 1)) continue;
    // The next one may take hours: the time can double with every character.
    slow.push(`${JSON.stringify(text.slice(0, 40))} of ${text.length} characters: ${spent} s`);
    break;
  }
  allRight(slow, texts.length);
});

test('a word that JavaScript knows itself is no name of a topic or an order', () => {
  const { tagAliases } = catalog;
  for (const word of ['constructor', 'toString', '__proto__', 'hasOwnProperty']) {
    assert.equal(canonicalTag({ tagAliases }, word), word);
    assert.equal(canonicalTag({}, word), word);
    assert.deepEqual(filterSources(catalog, { sort: word }), filterSources(catalog), word);
  }
});

test('a link with a former topic name still leads to a topic', async () => {
  const { names } = JSON.parse(await readFile(new URL('fixtures/former-topics.json', import.meta.url), 'utf8'));
  const topics = new Set(catalog.topics.map(topic => topic.name));
  assert.deepEqual(names.filter(name => !topics.has(canonicalTag(catalog, name))), []);
});

test('one letter is forgiven in a word, not two, and not in short words', () => {
  for (const [a, b, same] of small.almostSame) {
    assert.equal(almostSame(a, b), same, `${a} ${b}`);
    assert.equal(almostSame(b, a), same, `${b} ${a}`);
  }
});

test('addresses and numbers are identifiers, even broken ones, and names are not', () => {
  for (const text of small.identifiers) assert.equal(isIdentifier(text), true, text);
  for (const text of small.words) assert.equal(isIdentifier(text), false, text);
});

test('of many candidates twenty are listed and all are counted', () => {
  const sources = Array.from({ length: 25 }, (_, at) => ({ id: `github:owner/tool-${at}`, title: `Tool ${at}`, keys: [`github:owner/tool-${at}`], aliases: [], url: `https://github.com/owner/tool-${at}` }));
  const { status, matches, matchCount } = findMatches({ sources }, 'https://github.com/owner');
  assert.deepEqual([status, matches.length, matchCount], ['possible', 20, 25]);
});

test('an empty catalogue answers too', () => {
  assert.equal(findMatches({}, 'A-MEM').status, 'not_found');
  assert.equal(findMatches({ sources: [] }, 'https://arxiv.org/abs/2502.12110').status, 'not_found');
});

test('rows without a card are listed for a word of their title or their number', () => {
  const titles = query => citedMatches(small.catalog, query).map(row => row.title);
  assert.deepEqual(titles('memgpt'), ['MemGPT']);
  assert.deepEqual(titles('github'), ['GitHub CLI']);
  assert.deepEqual(titles('https://nvd.nist.gov/vuln/detail/CVE-2025-2291'), ['CVE-2025-2291']);
  assert.deepEqual(titles('cve-2025'), ['CVE-2025-2291']);
  for (const query of ['', 'gp', 'postgres']) assert.deepEqual(titles(query), [], query);
  assert.deepEqual(citedMatches({ sources: [] }, 'memgpt'), []);
});

// --- every public card ---------------------------------------------------

test('every card is known by its id, its address and each of its keys', () => {
  askAll(catalog.sources, source => source.id, isKnown);
  askAll(catalog.sources, source => source.url, isKnown);
  const rows = catalog.sources.flatMap(source => source.keys.filter(key => !isName(key)).map(key => ({ source, key })));
  const wrong = rows.filter(({ source, key }) => !isKnown(findMatches(catalog, key), source)).map(({ key }) => key);
  allRight(wrong, rows.length);
});

test('a key that is only a name leads to its card, as a possible match', () => {
  const rows = catalog.sources.flatMap(source => source.keys.filter(isName).map(key => ({ source, key })));
  const wrong = rows.map(({ source, key }) => ({ source, key, answer: findMatches(catalog, key) }))
    .filter(({ source, answer }) => answer.status !== 'possible' || !isFound(answer, source));
  allRight(wrong.map(({ key, source, answer }) => `${key} -> ${show(answer)}, not ${source.id}`), rows.length);
});

test('the address of a card is recognized however it was copied', () => {
  const written = [
    url => url.replace(/^https?/, scheme => (scheme === 'https' ? 'http' : 'https')),
    url => url.replace(/^(https?:\/\/)(www\.)?/, (_all, scheme, www) => (www ? scheme : `${scheme}www.`)),
    url => (/[?#]/.test(url) ? url : `${url}/`),
    url => `${url.replace(/#.*/, '')}#section-2`,
    url => `${url.replace(/#.*/, '')}${url.includes('?') ? '&' : '?'}utm_source=mail&utm_medium=x`,
    url => `<${url}>`,
    url => `(${url}).`,
    url => `"${url}",`,
    url => `[원문](${url})`,
    url => url.replace(/^https?:\/\/[^/]+/, start => start.toUpperCase()),
  ];
  for (const write of written) askAll(catalog.sources, source => write(source.url), isKnown);
});

test('the address of a card is recognized with a Korean particle after it', () => {
  for (const particle of ['을', '에서']) askAll(catalog.sources, source => source.url + particle, isFound);
});

test('an archived copy of a page leads to its card', () => {
  askAll(catalog.sources, source => `https://web.archive.org/web/20260101000000/${source.url}`, isKnown);
});

test('the title of a card finds it first, however it was typed', () => {
  const written = [
    title => title,
    title => title.toLowerCase(),
    title => title.toUpperCase(),
    title => `"${title}"`,
    title => `“${title},”`,
    title => `『${title}』`,
    title => `${title}.`,
    title => `  ${title.replaceAll(' ', '  ')} `,
  ];
  for (const write of written) askAll(catalog.sources, source => write(source.title), isFirst);
});

test('a paper is found from the usual forms of a citation', () => {
  const papers = catalog.sources.filter(source => source.kind === 'paper' && source.firstAuthor && source.year);
  askAll(papers, ({ firstAuthor, year, title }) => `${firstAuthor} et al. (${year}). "${title}"`, isFound);
  askAll(papers, ({ firstAuthor, year, title }) => `${firstAuthor}, A., & Other, B. (${year}). ${title}. Journal of Examples, 12(3), 45-67.`, isFound);
});

test('every other name of a card finds it', () => {
  const rows = catalog.sources.flatMap(source => source.aliases.map(alias => ({ source, alias })));
  const wrong = rows.filter(({ source, alias }) => !isFound(findMatches(catalog, alias), source));
  allRight(wrong.map(({ source, alias }) => `${JSON.stringify(alias)} does not find ${source.id}`), rows.length);
});

// --- what is not in the catalogue ----------------------------------------

/** The identifier one step further: the next number, or a longer name. */
function neighbour(key) {
  const number = key.match(/^(arxiv:\d{4}\.|doi:10\.17487\/rfc|cve:CVE-\d{4}-)(\d+)$/);
  if (number) return number[1] + String(Number(number[2]) + 1).padStart(number[2].length, '0');
  return /^(?:github|doi):/.test(key) ? `${key}9` : null;
}

const ownKeys = source => new Set([source.id, source.url, ...source.keys, ...source.aliases].map(text => canonicalKey(text)).filter(Boolean).map(({ key }) => foldKey(key)));

test('an identifier one step away from a card is not known, unless a card holds it too', () => {
  const texts = [...holder.keys()].map(neighbour).filter(Boolean);
  const wrong = texts.map(text => [text, findMatches(catalog, text)])
    .filter(([text, { status, matches }]) => status === 'known' && !ownKeys(matches[0]).has(foldKey(keyOf(text))));
  allRight(wrong.map(([text, answer]) => `${text} -> ${show(answer)}`), texts.length);
  assert.ok(texts.filter(text => findMatches(catalog, text).status === 'not_found').length > texts.length / 2);
});

// A work that gets a card one day leaves this list.
test('works that nobody cited are never called known, and seldom similar', () => {
  const answers = strangers.map(text => [text, findMatches(catalog, text)]);
  allRight(answers.filter(([, answer]) => answer.status === 'known').map(([text, answer]) => `${text} -> ${show(answer)}`), strangers.length);
  const similar = answers.filter(([, answer]) => answer.status !== 'not_found');
  assert.ok(similar.length <= 4, similar.map(([text, answer]) => `${text} -> ${show(answer)}`).join('\n'));
});

// --- the previous version ------------------------------------------------

test('every answer of the previous version still leads to the same card', () => {
  const rows = [
    ...old.ids.map(id => [id, 'known', [id]]),
    ...Object.entries(old.known).flatMap(([id, texts]) => texts.map(text => [text, 'known', [id]])),
    ...Object.entries(old.possible).map(([text, ids]) => [text, 'possible', ids]),
    ...old.notFound.map(text => [text, 'not_found', []]),
  ];
  const wrong = rows.map(([text, status, ids]) => ({ text, status, ids, answer: findMatches(catalog, text) }))
    .filter(({ status, ids, answer }) => answer.status !== status || !ids.every(id => answer.matches.some(source => source.id === id)));
  allRight(wrong.map(({ text, status, ids, answer }) => `${text} -> ${show(answer)}, not ${status} ${ids}`), rows.length);
});

test('answers that changed on purpose are the ones written down', () => {
  const wrong = old.changed.map(row => ({ ...row, answer: findMatches(catalog, row.input) }))
    .filter(({ status, card, answer }) => answer.status !== status || (answer.matches[0]?.id ?? answer.cited[0]?.see ?? null) !== card);
  allRight(wrong.map(({ input, status, card, answer }) => `${input} -> ${show(answer)}, not ${status} ${card ?? ''}`), old.changed.length);
});

test('a link to a card of the previous version still opens a card', () => {
  const moved = new Map(old.changed.map(({ input, card }) => [input, card]));
  const ids = [...old.ids, ...old.changed.map(row => row.before.split(' ')).filter(([status]) => status !== 'not_found').map(([, ...id]) => id.join(' '))];
  const wrong = ids.map(id => [id, findSource(catalog, id)?.id]).filter(([id, now]) => now !== (moved.get(id) ?? id));
  allRight(wrong.map(([id, now]) => `${id} opens ${now ?? 'nothing'}`), ids.length);
});

// --- what people paste ---------------------------------------------------

function wrongAnswers({ known = {}, found: near = {}, cited = {}, citing = [] }) {
  const rows = [];
  const add = (table, fits) => { for (const [name, texts] of Object.entries(table)) for (const text of texts) rows.push([text, name, fits]); };
  add(known, (answer, key) => isKnown(answer, holder.get(key)));
  add(near, (answer, key) => found(answer) && answer.matches[0] === holder.get(key));
  add(cited, (answer, title) => answer.status === 'cited' && answer.cited.some(row => row.title === title));
  add({ 'a citing repository': citing }, answer => answer.status === 'not_found' && answer.basis === 'citing');
  const wrong = rows.map(([text, name, fits]) => ({ text, name, fits, answer: findMatches(catalog, text) })).filter(({ fits, answer, name }) => !fits(answer, name));
  return [wrong.map(({ text, name, answer }) => `${JSON.stringify(text)} -> ${show(answer)}, not ${name}`), rows.length];
}

for (const group of groups) test(`real texts: ${group.about}`, () => allRight(...wrongAnswers(group)));

// --- the page of a card --------------------------------------------------

test('every card has a page address of its own', () => {
  const slugs = catalog.sources.map(({ id }) => sourceSlug(id));
  assert.equal(new Set(slugs).size, catalog.sources.length);
  for (const slug of slugs) assert.match(slug, /^(?![.-])(?!.*\.\.)[a-z0-9._-]{1,90}(?<![.-])$/);
});

test('a page address can be read, and long ones end in a checksum', () => {
  assert.equal(sourceSlug('arxiv:2502.12110'), 'arxiv-2502.12110');
  assert.equal(sourceSlug('url:https://www.example.org/A/b..c/?d=1'), 'example.org-a-b.c-d-1');
  assert.equal(sourcePath('github:owner/repo'), 's/github-owner-repo/');
  assert.equal(sourceSlug('iso:15426-1'), 'iso-15426-1');
  const long = end => sourceSlug(`url:https://example.org/${'x'.repeat(120)}${end}`);
  assert.match(long('1'), /^example\.org-x+-[0-9a-z]{7}$/);
  assert.notEqual(long('1'), long('2'));
});

test('ids that differ only in letters outside ASCII do not share a page', () => {
  assert.notEqual(sourceSlug('url:https://example.org/논문'), sourceSlug('url:https://example.org/문서'));
});
