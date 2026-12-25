import { findMatches, isIdentifier } from '../core/catalog.mjs';
import { reasonText } from '../core/labels.mjs';
import { dot } from './cards.mjs';
import { breakable, citedPlace, escapeHTML as esc, externalLink, link, pluginLabel, safeURL, sourceHref } from './util.mjs';

export const EXAMPLES = ['A-MEM', 'arXiv 2502.12110', '10.1145/1111037.1111070', 'github.com/sqlancer/sqlancer', 'RFC 9846'];
export const FORMS = '제목, arXiv 번호, DOI, GitHub 주소, RFC 번호';

export const sourceLink = source =>
  `<a href="${esc(sourceHref(source.id))}" data-nav data-source="${esc(source.id)}">${breakable(source.title)}</a>`;

const places = row => row.uses.flatMap(use => (use.evidence ?? []).map(evidence => {
  const { label, url } = citedPlace(evidence);
  const text = `${dot(use.plugin)}${esc(pluginLabel(use.plugin))} ${breakable(label)}`;
  return `<li>${safeURL(url) ? externalLink(url, text) : text}</li>`;
})).join('');

export function citedRow(catalog, row) {
  const card = row.see && catalog.sources.find(source => source.id === row.see);
  return `<li><strong>${esc(row.title)}</strong> <span>${reasonText(row.reason)}</span>
    <ul class="places">${places(row)}</ul>${card ? `<p>관련 카드: ${sourceLink(card)}</p>` : ''}</li>`;
}

const sourceList = matches => `<ul class="answer-sources">${matches.slice(0, 5).map(source =>
  `<li>${sourceLink(source)} <span>${esc(source.summary)}</span></li>`).join('')}</ul>`;

const POSSIBLE = {
  version: '판만 다른 같은 문서가 있습니다',
  mentioned: '글에 든 주소나 번호는 이미 참고한 자료입니다',
};
const CITED = {
  identifier: '카드는 없지만 저장소 문서에 나온 주소입니다',
  version: '카드는 없지만 같은 문서의 다른 판이 저장소 문서에 나옵니다',
  related: '카드는 없지만 관련 주소가 저장소 문서에 나옵니다',
  mentioned: '카드는 없지만 글에 든 주소나 번호가 저장소 문서에 나옵니다',
};

function words(catalog, { status, basis, matches, cited }) {
  if (basis === 'citing') return ['이 목록을 만든 저장소의 주소입니다', '<p>아래는 그 저장소가 참고한 자료입니다.</p>'];
  switch (status) {
    case 'known': return ['이미 참고한 자료입니다', sourceList(matches)];
    case 'possible': return [POSSIBLE[basis] ?? '비슷한 자료가 있습니다 — 같은 것인지 확인하세요', sourceList(matches)];
    case 'cited': return [CITED[basis] ?? '카드는 없지만 저장소 문서에 나온 자료입니다', `<ul class="cited-list">${cited.map(row => citedRow(catalog, row)).join('')}</ul>`];
    case 'invalid': return ['알아볼 수 없는 주소입니다', `<p>이런 꼴로 넣어 주세요: ${EXAMPLES.map(text =>
      `<a href="${esc(link({ view: 'sources', q: text }))}" data-nav>${esc(text)}</a>`).join(' · ')}</p>`];
    default: return ['이 목록에는 없습니다', '<p>새로운 자료라는 증거는 아닙니다. 제목의 일부로도 찾아보세요.</p>'];
  }
}

// Addresses and numbers get a yes-or-no answer; a plain search is just a search.
export function answerFor(catalog, query) {
  if (!query.trim()) return null;
  const found = findMatches(catalog, query);
  if (found.status !== 'invalid' && !isIdentifier(query)) return null;
  const [title, body] = words(catalog, found);
  return { status: found.basis === 'citing' ? 'citing' : found.status, title, body };
}
