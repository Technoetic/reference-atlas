import { canonicalTag, releaseId } from '../core/catalog.mjs';
import { KINDS, STATUSES } from '../core/labels.mjs';
import { PLUGINS, repositories } from '../core/plugins.mjs';
import { releases } from '../core/release-index.mjs';
import { dot } from './cards.mjs';
import { FILTERS_CLEARED, escapeHTML as esc, externalLink, link, linkFrom, pluginLabel } from './util.mjs';

const SORTS = {
  relevance: '관련도', title: '이름순', recent: '등록 최신순', 'year-desc': '연도 최신순', 'year-asc': '연도 오래된순',
  connections: '여러 저장소가 쓴 순', citations: '인용 많은 순',
};

export function filterFields(catalog) {
  const options = rows => rows.map(([value, label]) => `<option value="${esc(value)}">${esc(label)}</option>`).join('');
  const field = (key, name, rows) =>
    `<label><span>${name}</span><select id="${key}-filter" data-filter="${key}">${options(rows)}</select></label>`;
  return [
    field('plugin', '저장소', [['all', '전체 저장소'], ...repositories.map(({ id, label }) => [id, label]), ['shared', '두 곳 이상이 참고']]),
    field('kind', '종류', [['all', '전체 종류'], ...Object.entries(KINDS).map(([id, { label }]) => [id, label])]),
    field('status', '쓰임', [['all', '전체 쓰임'], ...Object.entries(STATUSES).map(([id, { label }]) => [id, label])]),
    field('tag', '주제', [['', '전체 주제'], ...(catalog.topics ?? []).map(({ name }) => [name, name])]),
    field('sort', '정렬', Object.entries(SORTS)),
  ].join('');
}

/** Only the last rounds of additions are kept. A link to an older one still says what it was. */
export const isPastRelease = id => Boolean(id) && id !== 'recent' && !releases.some(row => releaseId(row) === id);

// What the reader has narrowed the list by, in words, each removable on its own.
export function activeFilters(catalog, state) {
  const batch = releases.find(row => releaseId(row) === state.release);
  const rows = [
    ['compare', state.compare && `${pluginLabel(state.plugin)}와 ${pluginLabel(state.compare)} 공통`, { compare: null, plugin: 'shared' }],
    ['plugin', !state.compare && state.plugin !== 'all' && (state.plugin === 'shared' ? '두 곳 이상이 참고' : pluginLabel(state.plugin)), { plugin: null }],
    ['kind', state.kind !== 'all' && (KINDS[state.kind]?.label ?? state.kind), { kind: null }],
    ['status', state.status !== 'all' && (STATUSES[state.status]?.label ?? state.status), { status: null }],
    ['tag', state.tag && canonicalTag(catalog, state.tag), { tag: null }],
    ['release', state.release && (state.release === 'recent' ? '최근 등록' : batch ? `${batch.date} 등록` : '지난 회차'), { release: null }],
  ];
  return rows.filter(([, label]) => label).map(([key, label, patch]) => ({ key, label, patch }));
}

export function filterChips(active, state) {
  const chip = (patch, label, className = 'chip') => `<li><a class="${className}" href="${esc(linkFrom(patch))}" data-nav>${label}</a></li>`;
  const chips = active.map(({ label, patch }) =>
    chip(patch, `<span class="sr-only">필터 지우기: </span>${esc(label)} <span aria-hidden="true">×</span>`));
  if (active.length > 1) chips.push(chip({ ...FILTERS_CLEARED, q: state.q, sort: state.sort }, '모두 지우기', 'chip chip-clear'));
  return chips.join('');
}

export function releaseHistory() {
  return releases.map(row => {
    const labels = Object.entries(row.versions).map(([key, [old, next]]) =>
      `<span>${dot(key)}${esc(pluginLabel(key))} <b>${old ? `${esc(old)} → ` : ''}${esc(next)}</b></span>`).join('');
    const added = row.added.length
      ? `<a href="${esc(link({ view: 'sources', release: releaseId(row), sort: 'recent' }))}" data-nav>추가 ${row.added.length}건 보기</a>`
      : '<span>추가 없음</span>';
    return `<li><time>${esc(row.date)}</time><div>${labels || '목록 정리'}</div>${added}${row.removed ? `<small>합치거나 뺀 카드 ${row.removed}장</small>` : ''}</li>`;
  }).join('');
}

export function comparisonOptions(sources) {
  const keys = Object.keys(PLUGINS);
  const uses = (source, plugin) => source.uses.some(use => use.plugin === plugin);
  const pairs = keys.flatMap((a, i) => keys.slice(i + 1).map(b => {
    const count = sources.filter(source => uses(source, a) && uses(source, b)).length;
    return `<li><a href="${esc(linkFrom({ plugin: a, compare: b }))}" data-nav data-pair="${a},${b}">
      <span>${dot(a)}${esc(pluginLabel(a))}<br>${dot(b)}${esc(pluginLabel(b))}</span><strong>${count}<span class="sr-only">건</span></strong></a></li>`;
  }));
  return `<details class="comparison"><summary>두 저장소를 골라 함께 참고한 자료 보기</summary><ul class="pair-list">${pairs.join('')}</ul></details>`;
}

export function pagination(page, pages) {
  if (pages < 2) return '';
  const item = (number, label, name) => {
    if (number === page) return typeof label === 'number' ? `<li><a href="${esc(linkFrom({ page: number }))}" data-nav aria-current="page" aria-label="${name}">${label}</a></li>` : '';
    if (number < 1 || number > pages) return '';
    return `<li><a href="${esc(linkFrom({ page: number }))}" data-nav aria-label="${name}">${label}</a></li>`;
  };
  const first = Math.max(1, Math.min(page - 2, pages - 4));
  const numbers = Array.from({ length: Math.min(5, pages) }, (_, i) => first + i);
  return `<ul>${item(1, '«', '첫 쪽')}${item(page - 1, '‹', '이전 쪽')}${numbers.map(number => item(number, number, `${number}쪽`)).join('')}${item(page + 1, '›', '다음 쪽')}${item(pages, '»', '마지막 쪽')}</ul>`;
}

// Some repositories have a public page of their own worth pointing to.
export function repositoryNote({ plugin, compare }) {
  const row = repositories.find(({ id, link: page }) => page && (id === plugin || id === compare));
  return row ? `${externalLink(row.link.url, esc(row.link.label))} <span>${esc(row.link.note)}</span>` : '';
}
