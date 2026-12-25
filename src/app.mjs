import { AboutScreen } from './screens/about.mjs';
import { AtlasScreen } from './screens/atlas.mjs';
import { DetailDialog, findSource } from './screens/detail.mjs';
import { SourcesScreen } from './screens/sources.mjs';
import { escapeHTML, footerLinks, link, readState, routeURL } from './screens/util.mjs';
import { CatalogService } from './services/catalog.mjs';
import { VersionService } from './services/version.mjs';

const NAME = 'Reference Atlas';
const SCREENS = { atlas: AtlasScreen, sources: SourcesScreen, about: AboutScreen };
const LOADING = '<div class="loading-screen" role="status"><span class="loading-orbit" aria-hidden="true"></span><p>연구의 연결망을 펼치는 중입니다.</p></div>';

const problem = ({ eyebrow, title, text, action, alert = false }) =>
  `<section class="load-error"${alert ? ' role="alert"' : ''}><p class="eyebrow" lang="en">${eyebrow}</p><h1>${title}</h1><p>${text}</p><div class="actions">${action}</div></section>`;

export class ReferenceAtlasApp {
  constructor() {
    this.main = document.querySelector('#main');
    this.catalog = null;
    this.screen = null;
    this.view = null;
    this.metricsAnimated = false;
    this.abort = new AbortController();
    this.catalogService = new CatalogService();
    this.version = new VersionService({ onChange: pending => this.showVersion(pending) });
    this.detail = new DetailDialog(document.querySelector('#source-detail'), {
      onClose: () => this.closeDetail(),
      onNeedEvidence: () => this.loadDetails(),
    });
  }

  async start() {
    const options = { signal: this.abort.signal };
    history.scrollRestoration = 'manual';
    document.addEventListener('click', event => this.followLink(event), options);
    window.addEventListener('popstate', () => this.restore(), options);
    window.addEventListener('hashchange', () => this.screen?.syncMotion?.(), options);
    for (const type of ['scrollend', 'pagehide']) window.addEventListener(type, () => this.rememberScroll(), options);
    document.querySelector('#version-notice').addEventListener('click', event => {
      if (event.target.closest('button')) this.version.leave(location.href, { replace: true, force: true });
    }, options);
    this.renderFooter();
    this.version.attach();
    await this.load();
  }

  async load() {
    this.main.innerHTML = LOADING;
    try {
      this.catalog = await this.catalogService.load();
    } catch (error) {
      if (this.abort.signal.aborted) return;
      this.showLoadError(error);
      return;
    }
    if (this.abort.signal.aborted) return;
    this.render();
    if (!this.scrollToHash()) this.scrollTo(history.state?.y ?? 0);
    this.screen?.syncMotion?.({ immediate: true });
    this.prefetchDetails();
  }

  showLoadError(error) {
    document.title = `목록을 불러오지 못했습니다 — ${NAME}`;
    this.main.innerHTML = problem({
      eyebrow: 'CATALOG UNAVAILABLE', title: '연결을 잠시<br><span>놓쳤습니다.</span>', alert: true,
      text: escapeHTML(error.message),
      action: '<button class="button button-lime" type="button" id="retry-catalog">다시 시도 <span aria-hidden="true">↻</span></button><a class="text-link" href="./data/catalog.json">목록 파일 직접 보기</a>',
    });
    this.main.querySelector('#retry-catalog').addEventListener('click', () => this.load(), { once: true });
  }

  // Quotations are three quarters of the data, so they follow the first drawing.
  // A search does not wait for this: the sources screen asks for them itself.
  prefetchDetails() {
    if (navigator.connection?.saveData) return;
    const load = () => this.loadDetails().catch(() => {});
    if (globalThis.requestIdleCallback) requestIdleCallback(load, { timeout: 4000 });
    else setTimeout(load, 1500);
  }

  async loadDetails() {
    const full = await this.catalogService.details();
    if (this.abort.signal.aborted || full === this.catalog) return;
    this.catalog = full;
    this.screen?.setCatalog(full);
    this.detail.fillEvidence(full);
  }

  followLink(event) {
    const anchor = event.target.closest?.('a[data-nav]');
    if (!anchor || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    // Text still waiting in the search box belongs to the address being left.
    // The link was drawn before it, so only a link that keeps the search picks it up.
    const target = new URL(anchor.href);
    const before = readState(new URL(location.href)).q;
    this.screen?.flush?.();
    const after = readState(new URL(location.href)).q;
    if (after !== before && target.searchParams.get('q') === (before || null)) target.searchParams.set('q', after);
    this.navigate(target);
  }

  navigate(target, { replace = false } = {}) {
    const url = routeURL({}, new URL(target, document.baseURI));
    const from = readState(new URL(location.href)), to = readState(url);
    const opensDetail = Boolean(to.source) && to.source !== from.source;
    if ((to.view !== from.view || opensDetail) && this.version.leave(url, { replace })) return;
    if (replace) history.replaceState(history.state, '', url);
    else if (url.href !== location.href) {
      this.rememberScroll();
      // How many steps lead back from this detail to the screen behind it.
      const steps = from.source ? history.state?.steps && history.state.steps + 1 : 1;
      history.pushState({ steps: to.source ? steps : undefined }, '', url);
    }
    const changed = this.render();
    const leftDetail = from.source && !to.source && !replace;
    if ((changed || leftDetail) && !this.scrollToHash()) {
      this.scrollTo(0);
      if (!to.source) this.main.focus({ preventScroll: true });
    }
  }

  restore() {
    const url = routeURL();
    if (readState(url).view !== this.view && this.catalog && this.version.leave(url, { replace: true })) return;
    const changed = this.render({ pop: true });
    if (history.state?.y != null) this.scrollTo(history.state.y);
    else if (changed && !this.scrollToHash()) this.scrollTo(0);
    if (changed) {
      this.screen?.syncMotion?.({ immediate: true });
      if (!this.detail.id && document.activeElement === document.body) this.main.focus({ preventScroll: true });
    }
  }

  openSource(id) { this.navigate(routeURL({ source: id })); }

  closeDetail() {
    const steps = history.state?.steps;
    if (steps) history.go(-steps);
    else this.navigate(routeURL({ source: null }), { replace: true });
  }

  // Draws the screen the address asks for. Returns whether it is another screen.
  render({ pop = false } = {}) {
    if (!this.catalog) return false;
    const url = routeURL();
    if (url.href !== location.href) history.replaceState(history.state, '', url);
    const state = readState(url);
    const changed = this.view !== state.view;
    if (changed) this.mount(state, pop);
    else this.screen?.update(state, { pop });
    const closed = this.detail.update(this.catalog, state);
    if (closed && document.activeElement === document.body) this.focusSource(closed);
    this.renderTitle(state);
    return changed;
  }

  mount(state, pop) {
    this.screen?.destroy();
    this.screen = null;
    this.view = state.view;
    for (const anchor of document.querySelectorAll('[data-view]')) {
      if (anchor.dataset.view === state.view) anchor.setAttribute('aria-current', 'page');
      else anchor.removeAttribute('aria-current');
    }
    const Screen = Object.hasOwn(SCREENS, state.view) ? SCREENS[state.view] : null;
    if (!Screen) {
      this.main.innerHTML = problem({
        eyebrow: 'VIEW NOT FOUND', title: '지도를 벗어난<br><span>주소입니다.</span>', text: '요청한 화면을 찾을 수 없습니다.',
        action: `<a class="button button-lime" href="${link({ view: 'atlas' })}" data-nav>연구 지도로 가기</a><a class="text-link" href="${link({ view: 'sources' })}" data-nav>출처 찾기</a>`,
      });
      return;
    }
    this.screen = new Screen({
      element: this.main, catalog: this.catalog, state,
      animateMetrics: !pop && !this.metricsAnimated,
      onSource: id => this.openSource(id),
      onSearch: q => this.navigate(link({ view: 'sources', ...(q && { q }) })),
      onState: (patch, options) => this.navigate(routeURL(patch), options),
      onCheck: () => this.version.check(),
      loadStatus: () => this.catalogService.status(),
      loadQuotations: () => this.loadDetails(),
    });
    if (state.view === 'atlas') this.metricsAnimated = true;
    this.screen.mount();
  }

  renderTitle({ view, q, source }) {
    const names = { atlas: '연구 지도', sources: q ? `‘${q}’ 찾기` : '출처 탐색', about: '안내' };
    const title = source ? findSource(this.catalog, source)?.title ?? '없는 자료' : names[view] ?? '없는 화면';
    document.title = `${title} — ${NAME}`;
  }

  focusSource(id) {
    const anchor = [...this.main.querySelectorAll('[data-source]')].find(node => node.dataset.source === id);
    (anchor ?? this.main).focus({ preventScroll: true });
    // Smooth scrolling stands still in a minimised window. After Back, restore() scrolls to the old place instead.
    anchor?.scrollIntoView({ behavior: 'instant', block: 'center' });
  }

  scrollTo(top) { window.scrollTo({ top, behavior: 'instant' }); }

  scrollToHash() {
    let target = null;
    try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch { /* a broken hash names nothing */ }
    if (!target) return false;
    target.scrollIntoView({ behavior: 'instant', block: 'start' });
    return true;
  }

  // Kept per history entry, because a redrawn screen starts at the top.
  rememberScroll() {
    if (this.catalog) history.replaceState({ ...history.state, y: Math.round(window.scrollY) }, '');
  }

  showVersion(pending) {
    const notice = document.querySelector('#version-notice');
    const text = pending ? '<span>새 판이 나왔습니다. 다른 화면으로 갈 때 자동으로 바뀝니다.</span><button type="button">지금 바꾸기</button>' : '';
    if (notice.hidden === Boolean(pending)) { notice.innerHTML = text; notice.hidden = !pending; }
  }

  renderFooter() {
    for (const [id, links] of Object.entries(footerLinks())) document.querySelector(`#${id}`).innerHTML = links;
  }

  destroy() {
    this.screen?.destroy();
    this.detail.destroy();
    this.catalogService.destroy();
    this.version.destroy();
    this.abort.abort();
  }
}

if (typeof document !== 'undefined') {
  const application = new ReferenceAtlasApp();
  window.referenceAtlas = application;
  application.start();
}
