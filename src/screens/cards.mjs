import { kindCaption, kindLabel, statusLabel } from '../core/labels.mjs';
import { artworkCover } from './art.mjs';
import { breakable, citationCount, escapeHTML as esc, langOf, pluginLabel, pluginTone, shownKey, sourceHref } from './util.mjs';

export const dot = plugin => `<i class="dot" data-tone="${pluginTone(plugin)}" aria-hidden="true"></i>`;

export const useBadges = source => `<ul class="use-badges">${source.uses.map(use =>
  `<li>${dot(use.plugin)}${esc(pluginLabel(use.plugin))} <b>${statusLabel(use.status)}</b></li>`).join('')}</ul>`;

// A result found somewhere the card does not show says where it was found.
const matchHint = match => (match
  ? `<p class="match-hint"><b>${esc(match.field)}에서 찾음</b> <span${langOf(match.text)}>${breakable(shownKey(match.text))}</span></p>`
  : '');

const titleLink = source =>
  `<h3><a href="${esc(sourceHref(source.id))}" data-nav data-source="${esc(source.id)}"${langOf(source.title)}>${breakable(source.title)}</a></h3>`;

export function sourceCard(source, { match = null, stagger = null } = {}) {
  const reveal = stagger === null ? '' : ` data-reveal${stagger ? ` data-reveal-stagger="${Math.min(5, stagger)}"` : ''}`;
  const citations = source.uses.reduce((sum, use) => sum + citationCount(use), 0);
  return `<li class="source-card kind-${esc(source.kind)}"${reveal}>${artworkCover(source)}<div class="card-body">
    <p class="card-top"><span class="kind-label" lang="en">${kindCaption(source.kind)}</span> <span>${kindLabel(source.kind)}</span>${source.year ? ` <time>${source.year}</time>` : ''}</p>
    ${titleLink(source)}
    <p class="card-summary">${esc(source.summary)}</p>${matchHint(match)}
    <div class="card-bottom">${useBadges(source)}<span class="card-count">인용 ${citations}곳</span></div>
  </div></li>`;
}

export function sourceRow(source, { match = null } = {}) {
  return `<li class="source-row kind-${esc(source.kind)}">
    <div>${titleLink(source)}<p class="card-summary">${esc(source.summary)}</p>${matchHint(match)}</div>
    <p class="row-meta"><span class="kind-label">${kindLabel(source.kind)}</span>${source.year ? ` <time>${source.year}</time>` : ''}</p>
    ${useBadges(source)}
  </li>`;
}
