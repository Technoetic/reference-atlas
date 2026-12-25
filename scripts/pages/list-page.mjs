import { KINDS, kindLabel } from '../../src/core/labels.mjs';
import { repositories } from '../../src/core/plugins.mjs';
import { sourceSlug } from '../../src/core/slug.mjs';
import { breakable, escapeHTML, langOf, page } from './html.mjs';
import { SITE, SITE_NAME } from './site.mjs';

const byTitle = (left, right) => left.title.localeCompare(right.title, 'ko') || (left.id < right.id ? -1 : 1);

function group(kind, rows) {
  const items = rows.map(({ id, title, year, summary }) => {
    const link = `<a href="${sourceSlug(id)}/"${langOf(title)}>${breakable(title)}</a>`;
    return `        <li>${link}${year == null ? '' : ` <span class="kind">${year}</span>`}<br>${escapeHTML(summary)}</li>`;
  });
  return `    <section aria-labelledby="${kind}">
      <h2 id="${kind}">${kindLabel(kind)} ${rows.length}건</h2>
      <ul class="index">
${items.join('\n')}
      </ul>
    </section>`;
}

/** Every source as a plain link: the way in for readers and crawlers without JavaScript. */
export function listPage(sources, stylesheet) {
  const groups = Object.keys(KINDS)
    .map(kind => [kind, sources.filter(source => source.kind === kind).sort(byTitle)])
    .filter(([, rows]) => rows.length);
  const summary = `공개 저장소 ${repositories.length}곳이 참고한 자료 ${sources.length}건을 종류별로 적은 목록입니다.`;
  const jumps = groups.map(([kind, rows]) => `<li><a href="#${kind}">${kindLabel(kind)} ${rows.length}</a></li>`);
  return page({
    title: `모든 자료 목록 · ${SITE_NAME}`,
    metas: [
      ['description', summary],
      ['og:type', 'website'],
      ['og:locale', 'ko_KR'],
      ['og:site_name', SITE_NAME],
      ['og:url', `${SITE}s/`],
      ['og:title', '모든 자료 목록'],
      ['og:description', summary],
      ['twitter:card', 'summary'],
    ],
    head: [`<link rel="canonical" href="${SITE}s/">`],
    stylesheet,
    home: '../',
    body: `    <h1>모든 자료 목록</h1>
    <p class="summary">${summary} 검색과 거르기는 <a href="../?view=sources">출처 탐색</a>에 있습니다.</p>
    <ul class="chips">${jumps.join('')}</ul>
${groups.map(([kind, rows]) => group(kind, rows)).join('\n')}`,
  });
}
