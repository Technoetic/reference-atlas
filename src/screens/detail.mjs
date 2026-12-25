import { addedIn, findMatches } from '../core/catalog.mjs';
import { plainExcerpt } from '../core/excerpt.mjs';
import { STATUSES, kindCaption, kindLabel, statusLabel, yearNote } from '../core/labels.mjs';
import { sourcePath } from '../core/slug.mjs';
import { sourceLink } from './answer.mjs';
import { artworkCover } from './art.mjs';
import { dot } from './cards.mjs';
import { AI_NOTE, breakable, cautionNote, citationCount, citedPlace, escapeHTML as esc, externalLink, langOf, link, pluginLabel, reportURL, safeURL, shownKey } from './util.mjs';

const OPEN_QUOTES = 2;

// Old links may carry an identifier the catalog has since folded into another.
export function findSource(catalog, id) {
  const own = catalog.sources.find(source => source.id === id || source.keys.includes(id));
  if (own) return own;
  const found = findMatches(catalog, id);
  return found.status === 'known' ? found.matches[0] : null;
}

const authors = ({ firstAuthor, authorCount }) =>
  (firstAuthor ? `${esc(firstAuthor)}${authorCount > 1 ? ` 외 ${authorCount - 1}명` : ''}` : '');

const quotation = row => {
  const { label, url } = citedPlace(row);
  const text = plainExcerpt(row.excerpt);
  return `<li>${row.historical ? `<span class="archive-stamp">이전 판 ${esc(row.version)}</span> ` : ''}${safeURL(url) ? externalLink(url, breakable(label)) : breakable(label)}
    <blockquote${langOf(text)}>${esc(text)}</blockquote></li>`;
};

export function evidenceMarkup(use, { failed = false } = {}) {
  if (!use.evidence) {
    return failed
      ? '<p class="evidence-wait" role="alert">인용문을 불러오지 못했습니다. <button type="button" data-retry-evidence>다시 시도</button></p>'
      : '<p class="evidence-wait">인용문을 불러오는 중입니다.</p>';
  }
  const list = rows => `<ul class="quotes">${rows.map(quotation).join('')}</ul>`;
  const rest = use.evidence.slice(OPEN_QUOTES);
  return list(use.evidence.slice(0, OPEN_QUOTES))
    + (rest.length ? `<details><summary>인용 ${rest.length}곳 더 보기</summary>${list(rest)}</details>` : '');
}

// The two repositories being compared come first, in the order chosen.
function orderedUses(source, { plugin, compare }) {
  const rank = use => { const at = [plugin, compare].indexOf(use.plugin); return at < 0 ? 2 : at; };
  return [...source.uses].sort((a, b) => rank(a) - rank(b));
}

export function useGroups(source, state) {
  const explained = new Set();
  return orderedUses(source, state).map(use => {
    const meaning = explained.has(use.status) ? '' : STATUSES[use.status]?.text ?? '';
    explained.add(use.status);
    return `<section class="use"><h4>${dot(use.plugin)}${esc(pluginLabel(use.plugin))} <span class="status">${statusLabel(use.status)}</span></h4>
      ${meaning ? `<p class="status-meaning">${statusLabel(use.status)}: ${esc(meaning)}</p>` : ''}
      ${use.purpose ? `<p class="purpose">${esc(use.purpose)}</p>` : ''}
      ${cautionNote(use)}
      <h5>저장소에 적힌 글 ${citationCount(use)}곳</h5>
      <div data-evidence="${esc(use.plugin)}">${evidenceMarkup(use)}</div></section>`;
  }).join('');
}

function facts(catalog, source) {
  const related = (source.related ?? []).map(id => catalog.sources.find(row => row.id === id)).filter(Boolean);
  const topics = source.tags.map(tag => `<a class="chip" href="${esc(link({ view: 'sources', tag }))}" data-nav>${esc(tag)}</a>`);
  const added = addedIn(source.id);
  const rows = [
    ['짝 자료', related.length && `<ul>${related.map(row => `<li>${sourceLink(row)}</li>`).join('')}</ul>`],
    ['주제', topics.length && `<div class="chips">${topics.join('')}</div>`],
    ['식별자', `<ul class="keys">${source.keys.map(key => `<li><code>${breakable(shownKey(key))}</code></li>`).join('')}</ul>`],
    ['등록', added && `<time>${esc(added.date)}</time>`],
  ];
  return `<dl>${rows.filter(([, value]) => value).map(([name, value]) => `<dt>${name}</dt><dd>${value}</dd>`).join('')}</dl>`;
}

const closeButton = '<button class="detail-close" type="button" data-close-detail aria-label="상세 닫기">×</button>';

export function detailMarkup(catalog, source, state) {
  const url = safeURL(source.url);
  const original = url ? externalLink(url, '원문 열기', 'button button-lime') : '';
  const about = [
    kindLabel(source.kind),
    source.year && `${source.year}년${yearNote(source) ? ` (${yearNote(source)})` : ''}`,
    authors(source),
  ].filter(Boolean).map(text => `<li>${text}</li>`).join('');
  return `${closeButton}<article class="detail-body">
    <header><p class="eyebrow" lang="en">${kindCaption(source.kind)} / SOURCE DETAIL</p>
      <h2 id="detail-title" tabindex="-1"${langOf(source.title)}>${breakable(source.title)}</h2>
      <p class="detail-summary">${esc(source.summary)}</p><ul class="detail-about">${about}</ul>${original && `\n      <p class="detail-open">${original}</p>`}</header>
    <section class="detail-uses"><h3>어디에 썼나</h3>${useGroups(source, state)}</section>
    <aside class="detail-side" aria-label="자료 정보">
      <div class="detail-actions">${original}
        <button type="button" class="button button-line" data-copy="${esc(sourcePath(source.id))}">이 카드 주소 복사</button>
        <p id="copy-result" role="status"></p></div>
      ${facts(catalog, source)}
      ${externalLink(reportURL(source), '틀린 내용 알리기', 'text-link')}
      ${artworkCover(source, { detail: true })}</aside>
    <p class="scope-note">저장소 문서가 이 자료를 인용한 기록입니다. 코드를 가져왔거나 논문의 결과를 재현했다는 증거는 아닙니다.<br>${AI_NOTE} 그림은 설명을 돕는 생성 그림이고, 자료에 실린 것이 아닙니다.</p>
  </article>`;
}

const missingMarkup = id => `${closeButton}<article class="detail-body detail-missing">
  <h2 id="detail-title" tabindex="-1">이 목록에 없는 자료입니다.</h2>
  <p>주소에 적힌 식별자를 찾지 못했습니다: <code>${esc(id)}</code></p>
  <p><a class="button button-lime" href="${esc(link({ view: 'sources', q: id }))}" data-nav>이 말로 찾아보기</a></p></article>`;

// One dialog serves every screen, so the page behind it keeps its place.
export class DetailDialog {
  constructor(dialog, { onClose, onNeedEvidence, baseURL = document.baseURI }) {
    Object.assign(this, { dialog, onClose, onNeedEvidence, baseURL });
    this.id = null;
    this.abort = new AbortController();
    const options = { signal: this.abort.signal };
    dialog.addEventListener('cancel', event => { event.preventDefault(); this.requestClose(); }, options);
    // Browsers may close without asking on a second Esc; the address must follow.
    dialog.addEventListener('close', () => { if (this.id) this.requestClose(); }, options);
    dialog.addEventListener('click', event => this.click(event), options);
  }

  click({ target }) {
    if (target === this.dialog || target.closest('[data-close-detail]')) this.requestClose();
    else if (target.closest('[data-retry-evidence]')) this.requestEvidence();
    else if (target.closest('[data-copy]')) this.copy(target.closest('[data-copy]').dataset.copy);
  }

  // The address changes a moment later. Asking twice would go back twice.
  requestClose() {
    if (this.closing) return;
    this.closing = true;
    this.onClose();
  }

  // Draws what the address asks for. Returns the id of a source it just closed.
  update(catalog, state) {
    if (!state.source) return this.close();
    if (state.source === this.id) { this.fillEvidence(catalog); return null; }
    this.closing = false;
    this.id = state.source;
    this.source = findSource(catalog, state.source);
    this.dialog.innerHTML = this.source ? detailMarkup(catalog, this.source, state) : missingMarkup(state.source);
    if (!this.dialog.open) this.dialog.showModal();
    this.dialog.scrollTop = 0;
    this.dialog.querySelector('#detail-title').focus({ preventScroll: true });
    if (this.source && this.source.uses.some(use => !use.evidence)) this.requestEvidence();
    return null;
  }

  requestEvidence() {
    this.drawEvidence();
    this.onNeedEvidence().catch(() => this.drawEvidence({ failed: true }));
  }

  fillEvidence(catalog) {
    if (!this.source || this.source.uses.every(use => use.evidence)) return;
    this.source = findSource(catalog, this.id);
    this.drawEvidence();
  }

  drawEvidence(options) {
    for (const place of this.dialog.querySelectorAll('[data-evidence]')) {
      const use = this.source.uses.find(row => row.plugin === place.dataset.evidence);
      place.innerHTML = evidenceMarkup(use, options);
    }
  }

  async copy(path) {
    const address = new URL(path, this.baseURL).href.replace(/[?#].*$/, '');
    const result = this.dialog.querySelector('#copy-result');
    try {
      await navigator.clipboard.writeText(address);
      result.textContent = '주소를 복사했습니다.';
    } catch {
      result.textContent = `복사하지 못했습니다. 주소: ${address}`;
    }
  }

  close() {
    const { id } = this;
    if (!id) return null;
    this.closing = false;
    this.id = this.source = null;
    this.dialog.close();
    this.dialog.innerHTML = '';
    return id;
  }

  destroy() { this.abort.abort(); }
}
