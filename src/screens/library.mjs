import { releases } from '../core/release-index.mjs';
import { releaseId } from '../core/catalog.mjs';
import { PLUGINS } from '../core/plugins.mjs';
import { escapeHTML as esc, pluginClass, pluginLabel, safeURL } from './util.mjs';

const shortName = key => key === 'agentic-vault-decision-router' ? 'Decision Router' : pluginLabel(key);
export const filterDefaults = { q: '', kind: 'all', plugin: 'all', compare: '', tag: '', sort: null, release: '', source: null, page: null };

export function releaseHistory() {
  return releases.map(row => {
    const labels = Object.entries(row.versions).map(([key, [old, next]]) =>
      `<span><i class="evidence-dot ${pluginClass(key)}"></i>${esc(shortName(key))} <b>${old ? esc(old)+' → ' : ''}${esc(next)}</b></span>`).join('');
    return `<li><time>${esc(row.date)}</time><div>${labels || '대장 정리'}</div>
      ${row.added.length ? `<button type="button" data-batch="${esc(releaseId(row))}">추가 ${row.added.length}건 ↗</button>` : '<span>추가 없음</span>'}
      ${row.removed ? `<small>이전 식별자 ${row.removed}개 제외</small>` : ''}
    </li>`;
  }).join('');
}

export function comparisonOptions(sources) {
  const keys = Object.keys(PLUGINS);
  const pairs = keys.flatMap((a,i) => keys.slice(i+1).map(b => {
    const count = sources.filter(s => s.uses.some(u => u.plugin === a) && s.uses.some(u => u.plugin === b)).length;
    return `<button type="button" data-pair="${a},${b}" aria-pressed="false">
      <span><i class="evidence-dot ${pluginClass(a)}"></i>${esc(shortName(a))}<br>
      <i class="evidence-dot ${pluginClass(b)}"></i>${esc(shortName(b))}</span><strong>${count}</strong></button>`;
  }));
  return `<p>두 플러그인이 함께 참고한 출처입니다. 아래 숫자는 전체 대장 기준이며 카드를 열면 인용 문맥을 비교할 수 있습니다.</p>
    <div class="pair-list">${pairs.join('')}</div>`;
}

export function pagination(page, pages) {
  if (pages < 2) return '';
  const first = Math.min(Math.max(1, page - 1), Math.max(1, pages - 2));
  const button = (i, label, name) => `<button type="button" data-page="${i}" aria-label="${name}"${i === page && typeof label === 'number' ? ' aria-current="page"' : ''}${i < 1 || i > pages || i === page ? ' disabled' : ''}>${label}</button>`;
  const nums = Array.from({length: Math.min(3,pages)}, (_,i) => first+i);
  return button(1,'«','첫 페이지') + button(page-1,'‹','이전 페이지')
    + nums.map(i => button(i,i,i+'페이지')).join('')
    + button(page+1,'›','다음 페이지') + button(pages,'»','마지막 페이지');
}

export function evidenceGroups(source, state) {
  const pair = state.compare ? [state.plugin, state.compare] : [];
  const rank = u => pair.includes(u.plugin) ? pair.indexOf(u.plugin) : 2;
  const item = evidence => {
    const href = safeURL(evidence.url);
    const label = esc(evidence.file) + ':' + Number(evidence.line);
    return `<div class="evidence-item">${evidence.historical ? `<span class="archive-stamp">이전 버전 ${esc(evidence.version)}</span>` : ''}
      ${href ? `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${label} ↗</a>` : `<span>${label}</span>`}
      <p>${esc(evidence.excerpt || '')}</p></div>`;
  };
  return [...source.uses].sort((a,b) => rank(a)-rank(b)).map(use => {
    const rows = use.evidence || [];
    const role = use.role === 'background' ? '배경 참고' : use.role === 'unresolved' ? '이름 기록 · 식별 미확정' : '참조 기록';
    return `<section class="evidence-group"><h3><i class="evidence-dot ${pluginClass(use.plugin)}"></i>${esc(pluginLabel(use.plugin))} <span>${role} · ${rows.length}건</span></h3>
      ${rows.slice(0,3).map(item).join('')}
      ${rows.length > 3 ? `<details><summary>인용 ${rows.length - 3}건 더 보기</summary>${rows.slice(3).map(item).join('')}</details>` : ''}
    </section>`;
  }).join('');
}
