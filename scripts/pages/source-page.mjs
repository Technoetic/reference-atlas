import { plainExcerpt } from '../../src/core/excerpt.mjs';
import { STATUSES, kindLabel, statusLabel, yearNote } from '../../src/core/labels.mjs';
import { PLUGINS } from '../../src/core/plugins.mjs';
import { sourcePath } from '../../src/core/slug.mjs';
import { SITE as REPOSITORY, cautionNote, citedPlace, reportURL, shownKey } from '../../src/screens/util.mjs';
import { breakable, escapeHTML, jsonLD, langOf, page, webLink } from './html.mjs';
import { SITE, SITE_NAME } from './site.mjs';
import { structuredData } from './source-jsonld.mjs';

const HOME = '../../';
const VISIBLE_QUOTES = 3;

const appLink = parameters => escapeHTML(`${HOME}?${new URLSearchParams({ view: 'sources', ...parameters })}`);
const section = (id, title, body) => `    <section aria-labelledby="${id}">
      <h2 id="${id}">${title}</h2>
${body}
    </section>`;
const list = (name, items) => `      <ul class="${name}">
${items.map(item => `        <li>${item}</li>`).join('\n')}
      </ul>`;

function authors({ firstAuthor, authorCount }) {
  if (!firstAuthor) return '';
  return authorCount > 1 ? `${firstAuthor} 외 ${authorCount - 1}명` : firstAuthor;
}

function facts(source) {
  const note = yearNote(source);
  const rows = [
    ['종류', kindLabel(source.kind)],
    ['연도', source.year == null ? '적지 않음 (계속 바뀌는 문서이거나 확인하지 못함)' : `${source.year}년${note ? ` (${note})` : ''}`],
    ['저자', authors(source)],
  ].filter(([, value]) => value);
  const items = rows.map(([name, value]) => `<div><dt>${name}</dt><dd>${escapeHTML(value)}</dd></div>`);
  return `    <dl class="facts">\n      ${items.join('\n      ')}\n    </dl>`;
}

function quotation(row) {
  const text = plainExcerpt(row.excerpt);
  const quote = text ? `<blockquote${langOf(text)}>${escapeHTML(text)}</blockquote>` : '';
  const older = row.historical ? ` <span class="older">이전 판 ${escapeHTML(row.version)}</span>` : '';
  const { label, url } = citedPlace(row);
  return `${quote}<p class="place">${webLink(url, label)}${older}</p>`;
}

function quotations(evidence) {
  const first = list('quotes', evidence.slice(0, VISIBLE_QUOTES).map(quotation));
  const rest = evidence.slice(VISIBLE_QUOTES);
  if (!rest.length) return first;
  return `${first}
      <details>
      <summary>인용 ${rest.length}곳 더 보기</summary>
${list('quotes', rest.map(quotation))}
      </details>`;
}

function usage(use, snapshots) {
  const snapshot = snapshots?.[use.plugin];
  const name = escapeHTML(PLUGINS[use.plugin]?.label ?? use.plugin);
  const version = snapshot ? ` ${webLink(snapshot.url, snapshot.version, ' class="version"')}` : '';
  return `      <article class="use">
      <h3>${name}${version}</h3>
      <p class="purpose"><b class="status">${escapeHTML(statusLabel(use.status))}</b> ${escapeHTML(use.purpose)}</p>${cautionNote(use)}
${quotations(use.evidence)}
      </article>`;
}

function usages(source, snapshots) {
  const statuses = Object.keys(STATUSES).filter(status => source.uses.some(use => use.status === status));
  const meanings = statuses.map(status => `<b>${statusLabel(status)}</b> ${escapeHTML(STATUSES[status].text)}`);
  return section('uses', '어디에 썼나', `${source.uses.map(use => usage(use, snapshots)).join('\n')}
${list('meanings', meanings)}
      <p class="note">인용은 코드 도입이나 성능 재현의 증거가 아닙니다.</p>`);
}

function pairs(source, byID) {
  const items = (source.related ?? []).map(id => byID.get(id)).filter(Boolean).map(other => {
    const link = `<a href="${HOME}${sourcePath(other.id)}"${langOf(other.title)}>${breakable(other.title)}</a>`;
    return `${link} <span class="kind">${escapeHTML(kindLabel(other.kind))}</span>`;
  });
  return items.length ? section('pairs', '짝 자료', list('plain', items)) : '';
}

function topics(source) {
  const items = source.tags.map(tag => `<a href="${appLink({ tag })}">${escapeHTML(tag)}</a>`);
  return items.length ? section('topics', '주제', list('chips', items)) : '';
}

// The aliases also hold numbers and addresses to search by. A reader finds those among the identifiers.
function names(source) {
  const keys = source.keys.filter(key => !key.startsWith('name:'));
  const isKey = name => keys.some(key => `:${key}`.toLowerCase().endsWith(`:${name}`.toLowerCase()));
  const isAddress = name => /^https?:/i.test(name);
  const others = source.aliases.filter(name => name !== source.title && !isKey(name));
  const aliases = others.filter(name => !isAddress(name)).map(name => `<span${langOf(name)}>${escapeHTML(name)}</span>`);
  const identifiers = [...keys.map(shownKey), ...others.filter(isAddress)].map(key => `<code>${breakable(key)}</code>`);
  return [
    aliases.length && section('aliases', '다른 이름', list('plain', aliases)),
    identifiers.length && section('keys', '식별자', list('plain', identifiers)),
  ].filter(Boolean).join('\n');
}

function cover(image) {
  if (!image) return '';
  return `    <figure>
      <img src="${HOME}${image}" alt="설명을 돕는 생성 그림" width="960" height="640" decoding="async">
      <figcaption>설명을 돕는 생성 그림입니다. 자료에 실린 그림이 아닙니다.</figcaption>
    </figure>`;
}

function metadata(source, address, image) {
  const metas = [
    ['description', source.summary],
    ['og:type', 'article'],
    ['og:locale', 'ko_KR'],
    ['og:site_name', SITE_NAME],
    ['og:url', address],
    ['og:title', source.title],
    ['og:description', source.summary],
  ];
  if (!image) return [...metas, ['twitter:card', 'summary']];
  return [
    ...metas,
    ['og:image', image],
    ['og:image:type', image.endsWith('.png') ? 'image/png' : 'image/webp'],
    ['og:image:width', '960'],
    ['og:image:height', '640'],
    ['og:image:alt', '설명을 돕는 생성 그림'],
    ['twitter:card', 'summary_large_image'],
  ];
}

/** `image` is the published path of the source's own picture, or undefined. */
export function sourcePage(source, { catalog, byID, image, stylesheet }) {
  if (!source.title.trim() || !source.summary.trim()) throw new Error(`No title or summary: ${source.id}`);
  const address = SITE + sourcePath(source.id);
  const imageURL = image && SITE + image;
  const data = structuredData(source, { address, image: imageURL, updatedAt: catalog.updatedAt });
  const body = [
    cover(image),
    `    <h1${langOf(source.title)}>${breakable(source.title)}</h1>
    <p class="summary">${escapeHTML(source.summary)}</p>`,
    facts(source),
    `    <p class="actions">
      ${webLink(source.url, '원문 열기', ' class="button"')}
      <a class="button button-quiet" href="${appLink({ source: source.id })}">앱에서 보기</a>
    </p>`,
    usages(source, catalog.snapshots),
    pairs(source, byID),
    topics(source),
    names(source),
    `    <footer>
      <p>${webLink(reportURL(source), '틀린 내용 알리기')} · <a href="../">모든 자료 목록</a></p>
      <p>요약과 쓰임 설명은 AI 모델이 썼고 틀릴 수 있으니 인용문과 원문을 먼저 믿으세요. 요약, 쓰임 설명, 그림은 MIT 조건으로 쓸 수 있습니다. 제목과 인용문은 원저작자의 것입니다. ${webLink(`${REPOSITORY}/blob/main/LICENSE`, '이용 조건')}</p>
    </footer>`,
  ].filter(Boolean).join('\n');
  return page({
    title: `${source.title} · ${SITE_NAME}`,
    metas: metadata(source, address, imageURL),
    head: [
      `<link rel="canonical" href="${escapeHTML(address)}">`,
      `<script type="application/ld+json">${jsonLD(data)}</script>`,
    ],
    stylesheet,
    home: HOME,
    body,
  });
}
