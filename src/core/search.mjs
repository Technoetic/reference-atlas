// Finds cards from words in Korean or English: any order, every word required.
import { nameKey } from './identity.mjs';
import { plainExcerpt } from './excerpt.mjs';
import { almostSame } from './lookup.mjs';
import { kindLabel } from './labels.mjs';
import { PLUGINS } from './plugins.mjs';
import groups from './search-words.mjs';

const FIELDS = [
  // name shown to the reader, weight, texts of one source
  ['제목', 12, source => [source.title]],
  ['다른 이름', 9, source => source.aliases],
  ['식별자', 9, source => [source.id, source.url, ...source.keys]],
  ['주제', 7, source => source.tags],
  ['요약', 6, source => [source.summary]],
  ['저자', 5, source => [source.firstAuthor]],
  ['종류', 3, source => [kindLabel(source.kind)]],
  ['쓰임', 4, source => source.uses.map(use => use.purpose)],
  ['인용 파일', 2, source => source.uses.flatMap(use => (use.evidence ?? []).map(row => row.file))],
  ['인용문', 1.5, source => source.uses.flatMap(use => (use.evidence ?? []).map(row => plainExcerpt(row.excerpt)))],
];
// Quotations mention many things in passing; they settle nothing on their own when words are missing.
const PASSING = new Set(['인용 파일', '인용문']);
const VISIBLE = new Set(['제목', '주제', '요약', '종류']);
const PARTICLE = /(?<=[가-힣]{2})(?:에서는|에서|으로|에게|까지|부터|처럼|보다|이란|라는|하는|들은|들이|들을|은|는|이|가|을|를|의|에|로|와|과|도|만|란)$/;
const FILLER = new Set(['관련', '관련된', '대한', '대해', '대하여', '있는', '있나', '있나요', '있어', '찾기', '찾아줘', '무엇', '어떤', '어떻게', '그리고', '및',
  '방법', '자료', '것', '이미', '참고', '참고한', '참고했나', '참고했을까', 'the', 'a', 'an', 'of', 'for', 'and', 'or', 'in', 'on', 'to', 'as', 'at', 'by', 'from', 'with', 'about',
  'is', 'are', 'be', 'it', 'its', 'do', 'does', 'can', 'how', 'what', 'when', 'which', 'that', 'this', 'you', 'all']);
const HANGUL = /[가-힣]/;
const SHORT_ENDINGS = ['은', '는', '이', '가', '을', '를', '의', '에', '로', '와', '과', '도', '만', '으로', '에서', '이나'];
// A pasted page is not a question, and every word takes a few milliseconds.
const MOST_WORDS = 40;

/** Korean readers leave out the space between two nouns as they like: "지식 그래프", "지식그래프". */
const closed = text => (HANGUL.test(text) ? text.replace(/ /g, '') : text);

const synonyms = new Map();
for (const group of groups) {
  const words = group.map(nameKey);
  for (const word of words) {
    const known = synonyms.get(closed(word)) ?? new Set();
    for (const other of words) known.add(other).add(closed(other));
    synonyms.set(closed(word), known);
  }
}
const longest = Math.max(...groups.flat().map(word => nameKey(word).split(' ').length));

const singular = word => word.replace(/(?<=[a-z]{2})ies$/, 'y').replace(/(?<=(?:[sc]h|ss|x))es$/, '').replace(/(?<=[a-z]{2}[^su\s])s$/, '');

/** "ML-KEM" reads as "ml kem" and as "mlkem", so either spelling finds the other. */
const spellings = text => {
  const apart = nameKey(text);
  const joined = nameKey(String(text).replace(/(?<=[\p{L}\p{N}])[-_./·](?=[\p{L}\p{N}])/gu, ''));
  return joined === apart ? ` ${apart} ` : ` ${apart} \n ${joined} `;
};

const indexes = new WeakMap();
function indexOf(catalog) {
  if (indexes.has(catalog)) return indexes.get(catalog);
  const vocabulary = new Set();
  const rows = (catalog.sources ?? []).map(source => {
    const fields = FIELDS.map(([, , read]) => (read(source) ?? []).filter(Boolean).map(spellings).join('\n'));
    for (const word of `${fields[0]} ${fields[1]}`.split(/\s+/)) if (word.length > 4) vocabulary.add(word);
    return { source, fields, all: fields.join('\n') };
  });
  // Many words of a question or of the table stand on no card, and asking every card for them takes time.
  const text = rows.map(row => row.all).join('\n');
  const known = new Map();
  const holds = word => {
    if (!known.has(word)) known.set(word, text.includes(HANGUL.test(word) ? word : ` ${word}`));
    return known.get(word);
  };
  const index = { rows, vocabulary: [...vocabulary], text, holds };
  indexes.set(catalog, index);
  return index;
}

/** The row of the table that a word or phrase stands in, with or without a particle or a plural s. */
const meaning = phrase => [phrase, phrase.replace(PARTICLE, ''), singular(phrase)].map(text => synonyms.get(closed(text))).find(Boolean);

/** One entry per idea in the query, each with the ways it may be written. */
function concepts(query) {
  const pieces = String(query).replace(/[·ㆍ・]/g, ' ').normalize('NFKC').toLowerCase().split(/[\s,]+/).map(piece => nameKey(piece)).filter(Boolean).slice(0, MOST_WORDS);
  const out = [];
  for (let at = 0; at < pieces.length;) {
    let size = Math.min(longest, pieces.length - at);
    let phrase = '';
    for (; size > 0; size -= 1) {
      phrase = pieces.slice(at, at + size).join(' ');
      if (meaning(phrase)) break;
    }
    if (!size) { size = 1; phrase = pieces[at]; }
    at += size;
    const plain = phrase.replace(PARTICLE, '');
    const known = [...(meaning(phrase) ?? [])];
    const same = known.filter(word => [phrase, plain].some(own => closed(own) === closed(word)));
    const words = [...new Set([phrase, plain, phrase.replace(/ /g, ''), ...same])];
    const others = [...new Set([singular(phrase), ...known])].filter(word => !words.includes(word));
    out.push({ text: phrase, filler: FILLER.has(phrase) || FILLER.has(plain), words, others });
  }
  const useful = out.filter(item => !item.filler);
  return useful.length ? useful : out;
}

/**
 * 1 for a whole word, less for the beginning of one, 0 when it is not there.
 * A short word from the table must stand alone: "log" is not in "logic", nor "락" in "허락".
 */
function fit(text, word, alone = false) {
  const korean = HANGUL.test(word);
  // Most words are not there at all, so ask that first.
  if (!text.includes(korean ? word : ` ${word}`)) return 0;
  if (text.includes(` ${word} `)) return 1;
  if (korean && alone) return SHORT_ENDINGS.some(ending => text.includes(` ${word}${ending} `)) ? 0.9 : 0;
  if (korean) return text.includes(` ${word}`) ? 0.9 : 0.75;
  if (word.length < 3) return 0;
  return text.includes(` ${word}s `) ? 0.95 : alone ? 0 : 0.7;
}

function best(text, concept) {
  let score = 0;
  for (const word of concept.words) score = Math.max(score, fit(text, word));
  for (const word of concept.others) score = Math.max(score, 0.6 * fit(text, word, word.length < (HANGUL.test(word) ? 2 : 5)));
  for (const word of concept.guesses ?? []) score = Math.max(score, 0.5 * fit(text, word));
  return score;
}

function rate(row, list, whole) {
  let total = 0;
  let found = 0;
  let firm = 0;
  for (const concept of list) {
    if (!best(row.all, concept)) continue;
    let top = 0;
    let rest = 0;
    let passing = true;
    row.fields.forEach((text, at) => {
      const score = text ? FIELDS[at][1] * best(text, concept) : 0;
      if (score && !PASSING.has(FIELDS[at][0])) passing = false;
      rest += score;
      top = Math.max(top, score);
    });
    found += 1;
    if (!passing) firm += 1;
    total += top + 0.15 * (rest - top);
  }
  if (found && whole.length > 2) {
    const [title, alias] = row.fields;
    if (title.split('\n').some(text => text.trim() === whole)) total += 20;
    else if (title.includes(` ${whole} `)) total += title.startsWith(` ${whole} `) ? 14 : 10;
    else if (alias.includes(` ${whole} `)) total += 8;
  }
  return { total, found, firm };
}

/** A Korean word that no card holds may stand there with spaces in it. */
function spaced(text, words) {
  const patterns = words.map(closed).filter(word => word.length > 3).map(word => [...word].join(' ?'));
  if (!patterns.length) return [];
  return [...new Set(Array.from(text.matchAll(new RegExp(` (${patterns.join('|')})`, 'g')), match => match[1]))];
}

/**
 * Cards that hold every word, best first by score. When none does, the cards that
 * hold the most of them come back with `partial: true` so the screen can say so.
 */
export function searchSources(catalog, query) {
  const list = concepts(query);
  const index = indexOf(catalog);
  const scores = new Map();
  if (!list.length) return { scores, partial: false };
  for (const concept of list) {
    const { words, others } = concept;
    concept.words = words.filter(index.holds);
    concept.others = others.filter(index.holds);
    if (concept.words.length || concept.others.length) continue;
    if (HANGUL.test(words[0])) concept.words = spaced(index.text, words);
    else if (words[0].length > 4) concept.guesses = index.vocabulary.filter(word => almostSame(words[0], word));
  }
  const whole = nameKey(query);
  const rated = index.rows.map(row => [row.source, rate(row, list, whole)]);
  for (const [source, { total, found }] of rated) if (found === list.length) scores.set(source, total);
  if (scores.size || list.length < 2) return { scores, partial: false };
  // One word of many says little, and a word in passing says less.
  const most = Math.max(...rated.map(([, { firm }]) => firm));
  if (most < list.length / 2) return { scores, partial: false };
  for (const [source, { total, firm }] of rated) if (firm === most) scores.set(source, total);
  return { scores, partial: true };
}

/** Where a card matched when nothing the reader sees on the card shows it. */
export function explainMatch(source, query) {
  const list = concepts(query);
  if (!list.length) return null;
  const read = at => (FIELDS[at][2](source) ?? []).filter(Boolean);
  const shown = FIELDS.flatMap(([name], at) => (VISIBLE.has(name) ? read(at) : [])).map(spellings).join('\n');
  const hidden = list.filter(concept => !best(shown, concept));
  if (!hidden.length) return null;
  for (const [at, [name]] of FIELDS.entries()) {
    if (VISIBLE.has(name)) continue;
    for (const text of read(at)) {
      const concept = hidden.find(item => best(spellings(text), item));
      if (!concept) continue;
      const use = name === '쓰임' && source.uses.find(item => item.purpose === text);
      return { field: use ? `쓰임 · ${PLUGINS[use.plugin]?.label ?? use.plugin}` : name, text: around(text, concept) };
    }
  }
  return null;
}

/** About ninety characters of the text with the matching word inside them. */
function around(text, concept) {
  const plain = text.replace(/\s+/g, ' ').trim();
  if (plain.length <= 96) return plain;
  const low = plain.toLowerCase();
  const at = [...concept.words, ...concept.others].map(word => low.indexOf(word)).find(place => place >= 0) ?? 0;
  let start = Math.max(0, at - 32);
  if (start) start = plain.indexOf(' ', start) + 1 || start;
  let end = Math.min(plain.length, start + 92);
  if (end < plain.length) end = Math.max(plain.lastIndexOf(' ', end), start + 48);
  return `${start ? '…' : ''}${plain.slice(start, end)}${end < plain.length ? '…' : ''}`;
}
