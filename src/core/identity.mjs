// Turns the many ways people write down one source into one key.
// The rules live in identity-rules.mjs; scripts/reference_identity.py reads the
// same table, and tests/fixtures/identity-cases.json holds both to the same answers.
import rules from './identity-rules.mjs';

const compile = rows => rows.map(([from, to]) => [new RegExp(`^(?:${from})$`, 'is'), to]);
const RULES = Object.fromEntries(['unwrap', 'links', 'texts', 'keys', 'editions'].map(name => [name, compile(rules[name])]));
const DROPS = rules.drops.map(([from, to]) => [new RegExp(from, 'gi'), to]);
const TRACKING = new RegExp(`^(?:${rules.tracking.join('|')})$`, 'i');
// A Korean ending belongs to the noun before it only when that noun is written in ASCII or stands in quotes.
const PARTICLES = `(?:${rules.particles.join('|')})`;
const LAST_ENDING = new RegExp(`(?<=[a-z0-9/)\\]>"'”’」』_=-])${PARTICLES}$`, 'i');
const ENDINGS = new RegExp(`(?<=[a-z0-9)\\]>"'”’」』])${PARTICLES}(?![\\p{L}\\p{N}])`, 'giu');

const URL_PARTS = /^(https?):\/\/([^/?#]*)([^?#]*)(?:\?([^#]*))?(?:#.*)?$/i;
const AUTHORITY = /^[^\s:@[\]/\\]+(?::\d{1,5})?$/;
const BARE_HOST = /^(?:[a-z0-9-]+\.)+[a-z]{2,24}(?::\d{1,5})?\/\S*$/i;
const BARE_DOI = /^(?:doi[: ] ?)?10\.\d{4,9}(?:\/|%2f)/i;
// Only the start of a run is tried, or a long run in the middle of a text would take a second.
const TRAILING = /(?<![\s.,;:!?])[\s.,;:!?]+$/;
const BRACKETS = [['(', ')'], ['[', ']'], ['{', '}'], ['<', '>']];
const NIST_STATUS = /^(?:final|draft|archive|errata.*|(?:\d|i|f|ir)?p(?:r)?d(?:-.*)?|upd\d*|download)$/;

const FILTERS = {
  lower: text => text.toLowerCase(),
  upper: text => text.toUpperCase(),
  pad3: text => text.padStart(3, '0'),
  pad4: text => text.padStart(4, '0'),
  // Google writes www.example-site.org as www-example--site-org.
  host: text => text.replace(/-/g, '.').replace(/\.\./g, '-'),
  package: text => text.toLowerCase().replace(/[-_.]+/g, '-'),
  doi: text => trimEnd(text.toLowerCase()),
  // 800/63/b/4/final, 800-57-part-1/rev-5/final and 800-63b-4.pdf -> 800-63b-4 and the like
  nist(text) {
    const parts = text.toLowerCase().replace(/\.pdf$/, '').replace(/-part-/g, 'pt').replace(/rev-/g, 'r')
      .replace(/[.-](?:draft|ipd|iprd|fpd|\dpd|upd\d+)$/, '').split('/').filter(Boolean);
    let out = parts.shift() ?? '';
    for (const part of parts) {
      if (NIST_STATUS.test(part)) continue;
      if (/^\d+$/.test(part)) out += `-${part}`;
      else if (/^(?:[a-z]|(?:pt|r|v)\d+[a-z]?)$/.test(part)) out += part;
    }
    return out;
  },
};

const fill = (to, groups) => to.replace(/\{(\d)(?:\|(\w+))?\}/g, (_all, group, filter) => {
  const value = groups[group] ?? '';
  return filter ? FILTERS[filter](value) : value;
});

function apply(rows, text) {
  for (const [from, to] of rows) {
    const match = from.exec(text);
    if (match) return to && fill(to, match);
  }
  return undefined;
}

function decode(text) {
  try { return decodeURIComponent(text); } catch { return text; }
}

/** Drop sentence punctuation and a closing bracket that was never opened. */
function trimEnd(text) {
  const stray = new Map(BRACKETS.map(([open, close]) => [close, text.split(close).length - text.split(open).length]));
  let end = text.length;
  for (; end; end -= 1) {
    const last = text[end - 1];
    if (stray.get(last) > 0) stray.set(last, stray.get(last) - 1);
    else if (!/[.,;:!?'"`*]/.test(last)) break;
  }
  return text.slice(0, end);
}

export function nameKey(value) {
  return String(value).normalize('NFKC').toLowerCase().replace(ENDINGS, ' ').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
}

function unquote(text) {
  let inner = text;
  for (const [open, close] of ['()', '[]', '<>', '""', "''", '``', '“”', '‘’', '「」', '『』']) {
    const body = inner.replace(TRAILING, '');
    if (body.length > 2 && body.startsWith(open) && body.endsWith(close)) inner = body.slice(1, -1).trim();
  }
  return inner;
}

/** Remove what surrounds an identifier when it is copied out of a page or a sentence. */
export function tidy(input) {
  const line = input.replace(/[\u200b-\u200f\u2060\ufeff\u00ad]/g, '').replace(/[\t\r\n]+/g, ' ').trim();
  const markdown = line.match(/^!?\[[^\]]*\]\((https?:\/\/[^\s()]+(?:\([^\s()]*\)[^\s()]*)*)(?:\s+"[^"]*")?\)$/i);
  if (markdown) return markdown[1];
  const text = unquote(line);
  const bare = text.replace(TRAILING, '');
  const noun = bare.replace(LAST_ENDING, '');
  return noun === bare ? text : unquote(noun);
}

/** Split an address by hand so that JavaScript and Python cannot disagree about it. */
function parseURL(text) {
  const match = URL_PARTS.exec(text);
  if (!match || /\s/.test(text) || !AUTHORITY.test(match[2])) return null;
  const scheme = match[1].toLowerCase();
  const host = match[2].toLowerCase().replace(scheme === 'https' ? /:443$/ : /:80$/, '');
  const query = (match[4] ?? '').split('&').filter(pair => pair && !TRACKING.test(pair.split('=')[0])).sort().join('&');
  const path = match[3].replace(/\/+$/, '');
  if (path.split('/').some(part => part === '.' || part === '..')) return null;
  return { scheme, host, path, query: query && `?${query}` };
}

const linkText = ({ host, path, query }, read = decode) => host.replace(/^www\./, '') + read(path) + read(query);

function asURL(text) {
  const ssh = text.match(/^(?:(?:git\+)?ssh:\/\/)?git@([\w.-]+)[:/](.+)$/i);
  if (ssh) return `https://${ssh[1]}/${ssh[2]}`;
  if (/^(?:git\+)?https?:\/\//i.test(text)) return text.replace(/^git\+/i, '');
  if (/^git:\/\//i.test(text)) return text.replace(/^git/i, 'https');
  if (/^\/\//.test(text)) return `https:${text}`;
  return BARE_HOST.test(text) || /^www\.\S+$/i.test(text) ? `https://${text}` : null;
}

function identity(key, original) {
  const at = key.indexOf(':');
  const [type, value] = [key.slice(0, at), key.slice(at + 1)];
  const make = (kind, canonicalUrl) => ({ key, kind, canonicalUrl });
  if (type === 'arxiv') return make('paper', `https://arxiv.org/abs/${value}`);
  if (type === 'doi') return make('paper', `https://doi.org/${value}`);
  if (type === 'github') return make('project', `https://github.com/${value}`);
  if (type === 'cve') return make('reference', `https://www.cve.org/CVERecord?id=${value}`);
  if (type === 'ghsa') return make('reference', `https://github.com/advisories/${value}`);
  if (type === 'iso') return make('reference', `https://www.iso.org/search.html?q=${value}`);
  return make('reference', original ?? value);
}

function fromURL(text, depth = 0) {
  const url = parseURL(trimEnd(text));
  if (!url) return null;
  const link = linkText(url);
  // An archive keeps the address as it was; a redirect escapes it once more.
  const inner = depth < 3 ? apply(RULES.unwrap, linkText(url, String)) ?? apply(RULES.unwrap, link) : undefined;
  if (inner) return fromURL(inner.replace(/^(https?):\/+/i, '$1://').replace(/\s/g, space => encodeURIComponent(space)), depth + 1);
  const found = apply(RULES.links, link);
  if (found === null) return null;
  const clean = `${url.scheme}://${url.host}${url.path || '/'}${url.query}`;
  if (!found) return identity(`url:${clean}`, clean);
  return fromKey(found, clean);
}

const fromKey = (key, original) => identity(apply(RULES.keys, key) ?? key, original);

/** The single key for a source, or null when the text cannot name one. */
export function canonicalKey(input) {
  if (typeof input !== 'string' || !input.trim() || input.length > 8192) return null;
  const text = tidy(input);
  if (!text || /[\u0000-\u001f]/.test(text) || /^(?:javascript|data|file|vbscript):/i.test(text)) return null;
  if (/^name:/i.test(text)) return named(text.slice(5));
  if (/^url:/i.test(text)) return /^https?:\/\//i.test(text.slice(4)) ? fromURL(text.slice(4)) : null;
  // Before addresses: math.GT/0309136 looks like one.
  const plain = trimEnd(text.normalize('NFKC').replace(/\s+/g, ' ').trim());
  const found = text.includes('://') ? undefined : apply(RULES.texts, BARE_DOI.test(plain) ? decode(plain) : plain);
  if (found) return fromKey(found);
  const url = found === null ? null : asURL(text);
  if (url) return fromURL(url);
  return found === null || text.includes('://') ? null : named(text);
}

function named(text) {
  const key = nameKey(text);
  return key ? { key: `name:${key}`, kind: 'research-name', canonicalUrl: null } : null;
}

/** What two keys must share to be the same source: no scheme, no www, no letter case. */
export function foldKey(key) {
  if (!key.startsWith('url:')) return key.toLowerCase();
  return `url:${decode(key.slice(4)).toLowerCase().replace(/^https?:\/\/(?:www\.)?/, '')
    .replace(/\/(?:index\.(?:html?|php))?(?=\?|$)/, '')}`;
}

/** The document behind one edition of it: another version, another language, another file type. */
export function editionKey(folded) {
  const [whole, query] = folded.split(/\?(.*)/s);
  const base = whole.replace(/\.(?:html?|md|txt|pdf|php)$/, '');
  let found = apply(RULES.editions, base);
  if (!found && base.startsWith('url:')) {
    const [, host, path] = base.match(/^url:([^/]*)(.*)$/s);
    found = host + DROPS.reduce((text, [from, to]) => text.replace(from, (...groups) => fill(to, groups)), path);
  }
  return found ? found + (query ? `?${query}` : '') : null;
}
