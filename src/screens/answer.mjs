import { findMatches, isIdentifier } from '../core/catalog.mjs';
import { nameKey } from '../core/identity.mjs';
import { reasonText } from '../core/labels.mjs';
import { almostSame } from '../core/lookup.mjs';
import { OWNER, repositories } from '../core/plugins.mjs';
import { searchSources } from '../core/search.mjs';
import { dot } from './cards.mjs';
import { breakable, citedPlace, escapeHTML as esc, externalLink, langOf, link, pluginLabel, safeURL, sourceHref } from './util.mjs';

export const EXAMPLES = ['A-MEM', 'arXiv 2502.12110', '10.1145/1111037.1111070', 'github.com/sqlancer/sqlancer', 'RFC 9846'];
export const FORMS = '제목, arXiv 번호, DOI, GitHub 주소, RFC 번호';

export const sourceLink = source =>
  `<a href="${esc(sourceHref(source.id))}" data-nav data-source="${esc(source.id)}"${langOf(source.title)}>${breakable(source.title)}</a>`;

const places = row => row.uses.flatMap(use => (use.evidence ?? []).map(evidence => {
  const { label, url } = citedPlace(evidence);
  const text = `${dot(use.plugin)}${esc(pluginLabel(use.plugin))} ${breakable(label)}`;
  return `<li>${safeURL(url) ? externalLink(url, text) : text}</li>`;
})).join('');

export function citedRow(catalog, row) {
  const card = row.see && catalog.sources.find(source => source.id === row.see);
  return `<li><strong${langOf(row.title)}>${esc(row.title)}</strong> <span>${reasonText(row.reason)}</span>
    <ul class="places">${places(row)}</ul>${card ? `<p>관련 카드: ${sourceLink(card)}</p>` : ''}</li>`;
}

const sourceList = (matches, most = 5) => `<ul class="answer-sources">${matches.slice(0, most).map(source =>
  `<li>${sourceLink(source)} <span>${esc(source.summary)}</span></li>`).join('')}</ul>`;

const POSSIBLE = {
  name: '이름이 같거나 비슷한 자료가 있습니다 — 같은 것인지 확인하세요',
  version: '판만 다른 같은 문서가 있습니다',
  mentioned: '글에 든 주소나 번호는 이미 참고한 자료입니다',
};
const CITED = {
  identifier: '카드는 없지만 저장소 문서에 나온 주소입니다',
  version: '카드는 없지만 같은 문서의 다른 판이 저장소 문서에 나옵니다',
  related: '카드는 없지만 관련 주소가 저장소 문서에 나옵니다',
  mentioned: '카드는 없지만 글에 든 주소나 번호가 저장소 문서에 나옵니다',
};

// The list under the box then holds everything that repository cites.
const ownCard = '<p>아래에는 이 저장소의 카드와, 이 저장소가 참고한 자료가 함께 나옵니다.</p>';
function asksForRepository(query, { status, matches: [first] }) {
  const row = first && repositories.find(({ slug }) => first.keys.includes(`github:${OWNER}/${slug}`.toLowerCase()));
  return Boolean(row) && (status === 'known' || [row.slug, row.label, ...row.former].some(name => nameKey(name) === nameKey(query)));
}

function words(catalog, query, found) {
  const { status, basis, matches, cited } = found;
  if (basis === 'citing') return ['이 목록을 만든 저장소의 주소입니다', '<p>아래는 그 저장소가 참고한 자료입니다.</p>'];
  if (basis === 'partial') return ['이 이름이나 말과 다 맞는 자료는 없습니다', '<p>새로운 자료라는 증거는 아닙니다. 아래는 일부 낱말만 맞는 자료입니다.</p>'];
  const cards = sourceList(matches, basis === 'name' ? 3 : 5) + (asksForRepository(query, found) ? ownCard : '');
  switch (status) {
    case 'known': return ['이미 참고한 자료입니다', cards];
    case 'possible': return [POSSIBLE[basis] ?? '비슷한 자료가 있습니다 — 같은 것인지 확인하세요', cards];
    case 'cited': return [CITED[basis] ?? '카드는 없지만 저장소 문서에 나온 자료입니다', `<ul class="cited-list">${cited.map(row => citedRow(catalog, row)).join('')}</ul>`];
    case 'invalid': return ['알아볼 수 없는 주소입니다', `<p>이런 꼴로 넣어 주세요: ${EXAMPLES.map(text =>
      `<a href="${esc(link({ view: 'sources', q: text }))}" data-nav>${esc(text)}</a>`).join(' · ')}</p>`];
    default: return ['이 목록에는 없습니다', '<p>새로운 자료라는 증거는 아닙니다. 제목의 일부로도 찾아보세요.</p>'];
  }
}

const wordsOf = text => new Set(nameKey(text).split(' '));

// "python" is a repository's name and a word in many cards. Whoever types it alone looks for the subject.
const texts = new WeakMap();
function isCommon(catalog, name) {
  if (!texts.has(catalog)) texts.set(catalog, catalog.sources.map(({ title, summary, uses }) => ` ${nameKey([title, summary, ...uses.map(use => use.purpose)].join(' '))}`));
  return texts.get(catalog).filter(text => text.includes(` ${nameKey(name)}`)).length > 3;
}

// A name is asked for when all of it stands in the words typed, or when nearly all words of the two are the same.
// In a long name one wrong letter in a word does not matter. A short one may then be another name.
function isLike(name, query) {
  const [typed, own] = [wordsOf(query), wordsOf(name)];
  const same = [...own].filter(word => typed.has(word) || (typed.size > 2 && [...typed].some(other => almostSame(other, word)))).length;
  return (nameKey(name).length > 4 && ` ${nameKey(query)} `.includes(` ${nameKey(name)} `)) || 2 * same / (typed.size + own.size) > 0.8;
}

function isNamed(catalog, { title, aliases = [], keys }, query) {
  const others = [...aliases, ...keys.map(key => key.match(/^(?:name:|github:[^/]+\/)(.+)$/)?.[1]).filter(Boolean)];
  return [title, title.split(':')[0]].some(name => isLike(name, query)) || others.some(name => isLike(name, query) && !isCommon(catalog, name));
}

/** What words without an address or a number ask for: a name, or null for a plain search. */
function askedByName(catalog, query, found, partial) {
  if (found.status === 'not_found') return partial ? { ...found, basis: 'partial' } : null;
  const [matches, cited] = [found.matches, found.cited].map(rows => rows.filter(row => isNamed(catalog, row, query)));
  if (matches.length || cited.length) return { ...found, matches, cited };
  const { scores, partial: incomplete } = searchSources(catalog, query);
  return scores.size && !incomplete ? null : found;
}

/** The answer to "is this already here?", or null when the words are a plain search. `partial`: no card holds all of them. */
export function answerFor(catalog, query, { partial = false } = {}) {
  if (!query.trim()) return null;
  let found = findMatches(catalog, query);
  const byName = found.basis === 'name' || (found.status === 'not_found' && !found.basis);
  if (byName && !isIdentifier(query)) found = askedByName(catalog, query, found, partial);
  if (!found) return null;
  const [title, body] = words(catalog, query, found);
  return { status: found.basis === 'citing' ? 'citing' : found.status, title, body, cited: found.cited };
}
