import { LIST_SIZE, PAGE_SIZE, canonicalTag, citedMatches, explainMatch, filterSources, isIdentifier, sourcePage } from '../core/catalog.mjs';
import { EXAMPLES, FORMS, answerFor, citedRow } from './answer.mjs';
import { sourceCard, sourceRow } from './cards.mjs';
import { activeFilters, comparisonOptions, filterChips, filterFields, isPastRelease, pagination, releaseHistory, repositoryNote } from './library.mjs';
import { FILTERS_CLEARED, escapeHTML as esc, link, linkFrom } from './util.mjs';

const TYPING_MS = 120;
const ANNOUNCE_MS = 700;
const REFRESHED = {
  current: '지금 보는 목록이 최신 판입니다.',
  pending: '새 판이 있습니다. 위쪽 알림에서 열 수 있습니다.',
  unavailable: '새 판이 있는지 확인하지 못했습니다. 지금 목록은 계속 쓸 수 있습니다.',
  source: '배포하지 않은 화면이라 확인할 판이 없습니다.',
};
const PARTIAL = '모든 낱말이 든 자료는 없습니다. 일부 낱말이 맞는 자료를 보여 줍니다.';
const READING = '인용문을 읽는 중입니다. 더 나올 수 있습니다.';
const UNREAD = '인용문을 읽지 못해 제목, 요약, 쓰임에서만 찾았습니다.';
const RECENT = link({ view: 'sources', release: 'recent', sort: 'recent' });
const day = value => (value ? new Date(value).toLocaleDateString('ko-KR', { timeZone: 'Asia/Seoul' }) : '');

export class SourcesScreen {
  constructor({ element, catalog, state, onState, onCheck, loadQuotations }) {
    Object.assign(this, { element, catalog, state, onState, onCheck, loadQuotations });
    // 'none', then 'reading', then 'read' or 'failed'.
    this.quotations = catalog.sources.some(source => source.uses.some(use => !use.evidence)) ? 'none' : 'read';
    this.abort = new AbortController();
  }

  mount() {
    this.element.innerHTML = `<section class="library-page">
      <div class="page-heading">
        <div><p class="eyebrow"><span lang="en">REFERENCE LIBRARY</span> / 출처 탐색</p><h1><span class="sr-only">출처 탐색</span> <span lang="en">IDEAS HAVE <span>ORIGINS.</span></span></h1></div>
        <div class="sync-tools"><time>${esc(day(this.catalog.updatedAt))} 기준</time>
          <button type="button" id="check-version">새 판 확인 <span aria-hidden="true">↻</span></button>
          <span id="check-result" role="status"></span></div>
      </div>
      <form class="search-form" role="search">
        <label class="search-field"><span class="search-icon" aria-hidden="true">⌕</span><span class="sr-only">출처 찾기</span>
          <input id="source-search" type="search" enterkeyhint="search" autocomplete="off" spellcheck="false" placeholder="예: ${EXAMPLES[1]}" aria-describedby="search-help"></label>
        <p id="search-help">${FORMS}를 넣으면 이미 참고한 자료인지 알려 줍니다.</p>
      </form>
      <nav class="shelves" aria-label="목록 고르기">
        <a href="${link({ view: 'sources' })}" data-nav data-shelf="all">전체</a>
        <a href="${RECENT}" data-nav data-shelf="recent">최근 등록</a>
        <a href="${link({ view: 'sources', plugin: 'shared' })}" data-nav data-shelf="shared">두 곳 이상이 참고</a>
        <button type="button" id="history-toggle" aria-controls="catalog-history" aria-expanded="false">변경 이력 <span aria-hidden="true">＋</span></button>
      </nav>
      <ol id="catalog-history" hidden>${releaseHistory()}</ol>
      <button type="button" id="filter-toggle" aria-controls="filters" aria-expanded="false">필터·정렬 <b></b></button>
      <div class="filter-row" id="filters">${filterFields(this.catalog)}</div>
      <div id="comparison"></div>
      <p class="library-note" id="repository-note"></p>
      <ul class="chips" id="filter-chips" aria-label="적용한 필터"></ul>
      <div id="answer"></div>
      <div class="result-meta" id="result-meta" tabindex="-1">
        <h2><span id="result-label"></span><b id="result-count">0</b>건 <span id="result-context"></span></h2>
        <div class="layout-toggle" role="group" aria-label="보기 방식">
          <button type="button" data-layout="cards">카드</button><button type="button" data-layout="list">목록</button></div>
      </div>
      <p class="sr-only" id="result-status" role="status"></p>
      <div id="source-results"></div>
      <nav class="source-pages" aria-label="쪽 고르기"></nav>
      <section class="cited-group" id="cited-group"></section>
    </section>`;
    this.listen();
    this.update(this.state);
  }

  $(selector) { return this.element.querySelector(selector); }

  listen() {
    const options = { signal: this.abort.signal };
    const search = this.$('#source-search');
    search.addEventListener('input', () => {
      clearTimeout(this.typing);
      this.typing = setTimeout(() => this.flush(), TYPING_MS);
    }, options);
    this.$('.search-form').addEventListener('submit', event => {
      event.preventDefault();
      this.flush();
      if (this.quotations === 'failed') { this.readQuotations(); this.drawResults(); }
    }, options);
    this.$('#filters').addEventListener('change', ({ target }) => {
      const patch = { [target.dataset.filter]: target.value };
      if (target.dataset.filter === 'plugin') patch.compare = null;
      this.change(patch);
    }, options);
    for (const button of this.element.querySelectorAll('[data-layout]')) {
      button.addEventListener('click', () => this.change({ layout: button.dataset.layout }), options);
    }
    const toggle = (button, panel, attribute) => button.addEventListener('click', () => {
      const open = button.getAttribute('aria-expanded') !== 'true';
      button.setAttribute('aria-expanded', String(open));
      panel.toggleAttribute(attribute, attribute === 'hidden' ? !open : open);
    }, options);
    toggle(this.$('#history-toggle'), this.$('#catalog-history'), 'hidden');
    toggle(this.$('#filter-toggle'), this.$('#filters'), 'data-open');
    this.$('#check-version').addEventListener('click', async ({ currentTarget }) => {
      currentTarget.disabled = true;
      this.$('#check-result').textContent = '확인하는 중입니다.';
      const result = await this.onCheck();
      if (this.abort.signal.aborted) return;
      this.$('#check-result').textContent = REFRESHED[result];
      currentTarget.disabled = false;
    }, options);
  }

  // Typing is gathered briefly; whoever moves on first must not lose the rest.
  flush() {
    clearTimeout(this.typing);
    const q = this.$('#source-search').value;
    if (q !== this.state.q) this.onState({ q, page: null }, { replace: true });
  }

  change(patch) {
    this.flush();
    this.onState({ page: null, ...patch });
  }

  // Quotations arrive after the first drawing and make more of them findable.
  setCatalog(catalog) {
    this.catalog = catalog;
    this.quotations = 'read';
    if (this.state.q) this.drawResults();
  }

  // The app hands them over through setCatalog().
  readQuotations() {
    if (!this.state.q.trim() || ['reading', 'read'].includes(this.quotations)) return;
    this.quotations = 'reading';
    this.loadQuotations().catch(() => {
      if (this.abort.signal.aborted) return;
      this.quotations = 'failed';
      this.drawResults();
    });
  }

  update(state, { pop = false } = {}) {
    const key = JSON.stringify({ ...state, source: null });
    const paged = !pop && key !== this.drawn && JSON.stringify({ ...state, source: null, page: this.state.page }) === this.drawn;
    this.state = state;
    if (key === this.drawn) return;
    this.drawn = key;
    const search = this.$('#source-search');
    if (search.value !== state.q) search.value = state.q;
    this.drawControls();
    this.said = null;
    this.readQuotations();
    this.drawResults();
    if (paged) {
      this.$('#result-meta').scrollIntoView({ block: 'start', behavior: 'instant' });
      this.$('#result-meta').focus({ preventScroll: true });
    }
  }

  drawControls() {
    const { state } = this;
    const shared = state.plugin === 'shared' || Boolean(state.compare);
    const shelf = shared ? 'shared' : state.release ? 'recent' : 'all';
    for (const anchor of this.element.querySelectorAll('[data-shelf]')) {
      if (anchor.dataset.shelf === shelf) anchor.setAttribute('aria-current', 'true');
      else anchor.removeAttribute('aria-current');
    }
    for (const button of this.element.querySelectorAll('[data-layout]')) {
      button.setAttribute('aria-pressed', String(button.dataset.layout === state.layout));
    }
    const sort = this.$('#sort-filter');
    sort.querySelector('[value="relevance"]').disabled = !state.q;
    const values = { ...state, tag: canonicalTag(this.catalog, state.tag), sort: this.sort() };
    for (const field of this.element.querySelectorAll('[data-filter]')) field.value = values[field.dataset.filter];

    const active = activeFilters(this.catalog, state);
    const chips = this.$('#filter-chips');
    const focused = chips.contains(document.activeElement);
    chips.innerHTML = filterChips(active, state);
    chips.hidden = !active.length;
    if (focused) (chips.querySelector('a') ?? this.$('#result-meta')).focus();
    const total = active.length;
    this.$('#filter-toggle b').textContent = total ? `${total}개 적용` : '';

    const comparison = this.$('#comparison');
    if (shared && !comparison.innerHTML) comparison.innerHTML = comparisonOptions(this.catalog.sources);
    comparison.hidden = !shared;
    for (const anchor of comparison.querySelectorAll('[data-pair]')) {
      const pair = anchor.dataset.pair.split(',');
      anchor.toggleAttribute('data-on', pair.includes(state.plugin) && pair.includes(state.compare));
    }
    const note = repositoryNote(state);
    this.$('#repository-note').innerHTML = note;
    this.$('#repository-note').hidden = !note;
  }

  sort() {
    const { q, sort } = this.state;
    if (sort && (q || sort !== 'relevance')) return sort;
    return q ? 'relevance' : 'title';
  }

  drawResults() {
    const { catalog, state } = this;
    const { q, plugin, compare, kind, status, tag, release } = state;
    const list = state.layout === 'list';
    const sources = filterSources(catalog, { query: q, plugin, compare, kind, status, tag, release, sort: this.sort() });
    const { page, pages, rows } = sourcePage(sources, state.page, list ? LIST_SIZE : PAGE_SIZE);
    const partial = Boolean(sources.partial && sources.length);
    // Only words are looked for in quotations; an address, a number or a repository's name is settled without them.
    const waits = q.trim() && !isIdentifier(q) && !sources.citing && this.quotations !== 'read' ? this.quotations : '';
    const found = answerFor(catalog, q, { partial, citing: sources.citing });
    const answer = waits && found?.status === 'not_found' ? null : found;
    // Rows that stand in the box are not repeated below the cards.
    const cited = isIdentifier(q) ? [] : citedMatches(catalog, q).filter(row => !answer?.cited.includes(row));
    const draw = list ? sourceRow : sourceCard;
    const focused = document.activeElement?.dataset?.source;

    this.$('#answer').innerHTML = answer
      ? `<section class="answer" data-status="${answer.status}"><h2>${esc(answer.title)}</h2>${answer.body}</section>` : '';
    this.$('#result-label').textContent = partial ? '일부 낱말이 맞는 자료 ' : '';
    this.$('#result-count').textContent = sources.length.toLocaleString('ko-KR');
    this.$('#result-context').textContent = [
      q.trim() && !partial && `‘${q.trim()}’ 찾은 결과`,
      pages > 1 && `${page}/${pages}쪽`,
      waits && (waits === 'failed' ? UNREAD : READING),
    ].filter(Boolean).join(' · ');
    this.$('#source-results').innerHTML = rows.length
      ? `<ul class="${list ? 'source-rows' : 'source-grid'}">${rows.map(source => draw(source, { match: q ? explainMatch(source, q) : null })).join('')}</ul>`
      : this.emptyState(answer, waits);
    this.$('.source-pages').innerHTML = pagination(page, pages);
    this.$('.source-pages').hidden = pages < 2;
    this.$('#cited-group').innerHTML = cited.length
      ? `<h2>카드는 없지만 저장소 문서에 나온 것 ${cited.length}건</h2><ul class="cited-list">${cited.map(row => citedRow(catalog, row)).join('')}</ul>` : '';
    this.$('#cited-group').hidden = !cited.length;
    if (focused) this.focusSource(focused);
    const missed = partial && answer?.status === 'not_found';
    this.announce(waits === 'reading' ? null : [
      answer && !missed && `${answer.title}.`, partial && (waits ? '일부 낱말이 맞는 자료를 보여 줍니다.' : PARTIAL), `자료 ${sources.length}건`, waits && UNREAD,
    ].filter(Boolean).join(' '));
  }

  // Each search is announced once. While quotations are being read there is nothing to say yet.
  announce(text) {
    if (text && text === this.said) return;
    clearTimeout(this.announcing);
    this.said = text;
    if (!text) return;
    this.announcing = setTimeout(() => { this.$('#result-status').textContent = text; }, ANNOUNCE_MS);
  }

  emptyState(answer, waits) {
    const filtered = activeFilters(this.catalog, this.state).length > 0;
    const past = isPastRelease(this.state.release);
    const actions = [
      filtered && this.state.q && `<a class="button button-lime" href="${esc(linkFrom({ ...FILTERS_CLEARED, q: this.state.q }))}" data-nav>필터를 지우고 다시 찾기</a>`,
      past && `<a class="button button-line" href="${RECENT}" data-nav>최근 등록</a>`,
      `<a class="text-link" href="${link({ view: 'sources' })}" data-nav>전체 목록 보기</a>`,
    ].filter(Boolean).join('');
    if (past) return `<div class="empty-state"><h3>이 회차의 기록은 더 이상 남아 있지 않습니다.</h3><div>${actions}</div></div>`;
    if (waits) {
      const [title, advice] = waits === 'failed' ? ['제목, 요약, 쓰임에서는 찾지 못했습니다.', '인용문은 읽지 못했습니다. 연결을 확인하고 다시 찾아보세요.'] : ['인용문을 읽는 중입니다.', '더 나올 수 있습니다.'];
      return `<div class="empty-state"><h3>${title}</h3><p>${advice}</p><div>${actions}</div></div>`;
    }
    const title = answer?.status === 'cited' ? '카드로 만든 자료는 없습니다.' : '조건에 맞는 자료가 없습니다.';
    const advice = answer ? '' : '<p>제목의 일부나 다른 말로 찾아보세요.<br>여기에 없다는 것이 새로운 자료라는 뜻은 아닙니다.</p>';
    return `<div class="empty-state"><h3>${title}</h3>${advice}<div>${actions}</div></div>`;
  }

  focusSource(id) {
    const anchor = [...this.element.querySelectorAll('#source-results [data-source]')].find(node => node.dataset.source === id);
    (anchor ?? this.$('#result-meta')).focus({ preventScroll: true });
  }

  destroy() {
    clearTimeout(this.typing);
    clearTimeout(this.announcing);
    this.abort.abort();
  }
}
