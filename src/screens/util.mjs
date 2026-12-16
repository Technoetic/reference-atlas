import { artworkCover } from './art.mjs';
import { PLUGINS, canonicalPlugin } from '../core/plugins.mjs';

export const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
export const kindLabel = kind => ({ paper: 'PAPER', project: 'OPEN PROJECT', article: 'ARTICLE', format: 'OPEN FORMAT' }[kind] || 'SOURCE');
export const kindKorean = kind => ({ paper: '논문', project: '프로젝트', article: '공식 문서·기사', format: '규격' }[kind] || '출처');
export const pluginLabel = plugin => Object.hasOwn(PLUGINS, plugin) ? PLUGINS[plugin].label : String(plugin ?? '');
export const pluginClass = plugin => Object.hasOwn(PLUGINS, plugin) ? PLUGINS[plugin].css : 'av';
export const isShared = source => new Set((source.uses || []).map(use => use.plugin)).size > 1;
export function safeURL(value) { try { const url = new URL(value); return ['https:', 'http:'].includes(url.protocol) ? url.href : null; } catch { return null; } }
export function routeURL(patch = {}, base = globalThis.location?.href || 'https://example.com/') {
  const url = new URL(base);
  for (const [key, value] of Object.entries(patch)) {
    if (value == null || value === '' || (value === 'all' && ['kind','plugin','tag','compare','release'].includes(key))) url.searchParams.delete(key);
    else url.searchParams.set(key, String(value));
  }
  if (url.searchParams.get('view') === 'check') url.searchParams.set('view', 'sources');
  if (url.searchParams.get('kind') === 'research-name') url.searchParams.delete('kind');
  for (const key of ['plugin', 'compare']) {
    const value = url.searchParams.get(key);
    const id = canonicalPlugin(value);
    if (id !== value) url.searchParams.set(key, id);
  }
  return url;
}
export function uniqueUses(source) { return [...new Set((source.uses || []).map(use => use.plugin))]; }
export function sourceBadges(source) { return uniqueUses(source).map(plugin => `<span class="plugin-badge ${pluginClass(plugin)}"><i aria-hidden="true"></i>${escapeHTML(pluginLabel(plugin))}</span>`).join(''); }
export function catalogStats(catalog, plugin = 'all') { const sources = catalog.sources.filter(source => plugin === 'all' || (source.uses || []).some(use => use.plugin === plugin)); return { total: sources.length, papers: sources.filter(source => source.kind === 'paper').length, projects: sources.filter(source => ['project', 'format'].includes(source.kind)).length, articles: sources.filter(source => source.kind === 'article').length, shared: sources.filter(isShared).length }; }
export function sourceHint(source) {
  const label = /^arxiv:/i.test(source.title) && source.aliases?.find(alias => alias !== source.title);
  return label ? `<span class="usage-hint">활용 주제 · ${escapeHTML(label)}</span>` : '';
}
export function sourceCard(source, index = 0, { reveal = false, stagger = null } = {}) { const tags = (source.tags || []).slice(0, 2); const revealAttrs = reveal ? ` data-reveal${stagger != null && stagger > 0 ? ` data-reveal-stagger="${Math.min(5, stagger)}"` : ''}` : ''; return `<button type="button" class="source-card source-card--illustrated kind-${escapeHTML(source.kind)}" data-source="${escapeHTML(source.id)}"${revealAttrs}>${artworkCover(source)}<span class="card-body"><span class="card-top"><span class="card-number">${String(index + 1).padStart(2, '0')}</span><span class="kind-label">${kindLabel(source.kind)}</span><span class="card-year">${source.year || '—'}</span></span><span class="card-title">${escapeHTML(source.title)}${sourceHint(source)}</span><span class="card-tags">${tags.map(tag => `<span>${escapeHTML(tag)}</span>`).join('')}</span><span class="card-bottom"><span class="plugin-badges">${sourceBadges(source)}${isShared(source) ? '<span class="shared-marker">공통 참조</span>' : ''}</span><span class="card-arrow" aria-hidden="true">↗</span></span></span></button>`; }
