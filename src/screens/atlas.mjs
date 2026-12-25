import { canonicalTag } from '../core/catalog.mjs';
import { repositories } from '../core/plugins.mjs';
import { Constellation } from '../visuals/constellation.mjs';
import { CountUp, countUpMarkup } from '../visuals/countup.mjs';
import { ScrollReveal } from '../visuals/reveal.mjs';
import { FORMS } from './answer.mjs';
import { dot, sourceCard } from './cards.mjs';
import { catalogStats, escapeHTML as esc, link, pluginTone } from './util.mjs';

const FEATURED = [
  'arxiv:2502.12110', 'github:sqlancer/sqlancer', 'doi:10.1145/1111037.1111070',
  'url:https://bizrouter.ai/docs/decisions', 'doi:10.1016/s0268-4012(03)00066-5', 'github:zxing-cpp/zxing-cpp',
];
const COUNTS = { 6: ['SIX', '여섯 곳'], 7: ['SEVEN', '일곱 곳'], 8: ['EIGHT', '여덟 곳'] };
const [COUNT, COUNT_KOREAN] = COUNTS[repositories.length] ?? [repositories.length, `${repositories.length}곳`];
const heading = lines => lines.map(esc).join('<br>');

function systemPanel({ id, css, label, heading: name, eyebrow, lines }, index, catalog) {
  const { papers, projects, articles } = catalogStats(catalog, id);
  const count = (value, text) => `<span><b>${countUpMarkup(value)}</b> ${text}</span>`;
  return `<a class="system-panel system-${css}" data-tone="${pluginTone(id)}" href="${link({ view: 'sources', plugin: id })}" data-nav data-reveal data-reveal-stagger="${index}">
    <span class="system-icon" aria-hidden="true">${String(index + 1).padStart(2, '0')}<span>↗</span></span>
    <p class="eyebrow" lang="en">${esc(eyebrow)}</p><h3 aria-label="${esc(label)}">${heading(name)}</h3><p>${esc(lines.join(' '))}</p>
    <div class="system-bottom">${count(papers, '논문')}${count(projects, '오픈소스·표준')}${count(articles, '문서')}</div>
  </a>`;
}

export function mapMarkup() {
  const legend = (plugin, mark, label) => `<a href="?view=sources&plugin=${plugin}" data-nav>${mark}${esc(label)}</a>`;
  return `<section class="hero-map" aria-label="연구 출처 연결 지도">
    <p class="sr-only" id="map-help">방향키로 출처를 고르고 Enter로 엽니다. +와 −로 확대하거나 축소하고, Shift와 방향키로 이동하고, 0으로 초기화합니다.</p>
    <div class="map-stage" tabindex="0" role="slider" aria-label="지도 출처 선택" aria-describedby="map-help"
      aria-valuemin="0" aria-valuemax="0" aria-valuenow="0" aria-valuetext="선택 전">
      <canvas aria-hidden="true"></canvas>
      ${repositories.map(({ id, css, heading: name }) => `<div class="map-hub hub-${css}" data-plugin="${id}" data-tone="${pluginTone(id)}" aria-hidden="true"><b>${heading(name)}</b></div>`).join('')}
      <span class="map-tooltip" aria-hidden="true" hidden></span>
    </div>
    <p class="map-fallback" hidden><a href="?view=sources" data-nav>출처 목록 열기 ↗</a></p>
    <div class="map-legend">${repositories.map(({ id, label }) => legend(id, dot(id), label)).join('')}${legend('shared', '<i class="dot dot-shared" aria-hidden="true"></i>', '두 곳 이상이 참고')}</div>
    <p class="map-note"></p>
  </section>`;
}

export function searchMarkup() {
  return `<form class="hero-search" role="search"><label for="home-search">이 자료, 이미 참고했을까?</label>
    <div class="search-field"><span class="search-icon" aria-hidden="true">⌕</span>
      <input id="home-search" type="search" enterkeyhint="search" autocomplete="off" spellcheck="false" aria-describedby="home-search-help">
      <button type="submit" class="button-lime">찾기</button></div>
    <p id="home-search-help">${FORMS}</p></form>`;
}

function featuredSources({ sources }) {
  const chosen = FEATURED.map(id => sources.find(source => source.keys.includes(id))).filter(Boolean);
  const rest = sources.filter(source => !chosen.includes(source))
    .sort((a, b) => b.uses.length - a.uses.length || a.title.localeCompare(b.title));
  return [...chosen, ...rest].slice(0, FEATURED.length);
}

export class AtlasScreen {
  constructor({ element, catalog, state = {}, onSource, onSearch, animateMetrics = true }) {
    Object.assign(this, { element, catalog, state, onSource, onSearch, animateMetrics });
    this.abort = new AbortController();
  }

  mount() {
    const stats = catalogStats(this.catalog);
    const stat = (value, label) => `<div><strong>${countUpMarkup(value)}</strong><span>${label}</span></div>`;
    this.element.innerHTML = `<section class="hero"><div class="hero-noise" aria-hidden="true"></div>
      <div class="hero-copy"><p class="eyebrow" lang="en"><span class="live-dot" aria-hidden="true"></span> ${COUNT} SYSTEMS. ONE KNOWLEDGE GRAPH.</p>
        <h1><span class="sr-only">연구 지도</span> <span lang="en">BUILT<br>ON<br><span>RESEARCH<span class="hero-period">.</span></span></span></h1>
        <p class="hero-korean">읽은 연구가,<br><strong>다음 코드가 된다.</strong></p>
        <p class="hero-description">코딩 에이전트용 플러그인 저장소 ${COUNT_KOREAN}이 참고한 논문과 오픈소스, 공식 문서.<br>어디에 어떻게 썼는지 찾아보세요.</p>
        ${searchMarkup()}<a class="text-link" href="?view=sources" data-nav>전체 자료 둘러보기 <span aria-hidden="true">↗</span></a></div>
      ${mapMarkup()}
      <div class="hero-stats">${stat(stats.papers, '논문')}${stat(stats.projects, '오픈소스·표준')}${stat(stats.articles, '문서·기사')}${stat(stats.shared, '두 곳 이상이 참고')}</div>
      <a href="#systems" class="scroll-cue"><span class="sr-only">저장소별 소개로 내려가기</span><span aria-hidden="true">SCROLL TO CONNECT ↓</span></a></section>
    <section class="story-section" id="systems"><div class="section-heading" id="three-systems" data-reveal><p class="eyebrow" lang="en">01 / THE SYSTEMS</p>
        <h2>서로 다른 질문.<br><span>연결되는 근거.</span></h2>
        <p>저장소마다 설계와 검증에 쓴 자료가 다릅니다.<br>하나를 골라 그 저장소가 참고한 자료를 살펴보세요.</p></div>
      <div class="system-grid">${repositories.map((row, index) => systemPanel(row, index, this.catalog)).join('')}</div></section>
    <section class="featured-section"><div class="section-heading section-inline" data-reveal><div><p class="eyebrow" lang="en">02 / FOLLOW THE REFERENCES</p>
        <h2>아이디어의<br><span>출발점으로.</span></h2></div>
        <a class="text-link" href="?view=sources" data-nav>전체 자료 보기 <span aria-hidden="true">↗</span></a></div>
      <ul class="source-grid featured-grid">${featuredSources(this.catalog).map((source, index) => sourceCard(source, { stagger: index })).join('')}</ul></section>`;
    this.graph = new Constellation(this.element.querySelector('.hero-map'), this.catalog.sources,
      source => this.onSource(source.id), { topic: this.topic(this.state) });
    this.countUp = new CountUp(this.element, { animate: this.animateMetrics });
    this.reveal = new ScrollReveal(this.element);
    this.element.querySelector('.hero-search').addEventListener('submit', event => {
      event.preventDefault();
      this.onSearch(this.element.querySelector('#home-search').value.trim());
    }, { signal: this.abort.signal });
  }

  topic({ tag }) { return tag ? canonicalTag(this.catalog, tag) : ''; }

  // After a jump, whatever is now above the viewport must not animate late.
  syncMotion(options) {
    this.reveal?.sync(options);
    this.countUp?.sync({ settleAbove: Boolean(options?.immediate) });
  }

  update(state) {
    this.state = state;
    this.graph?.setTopic(this.topic(state));
  }

  setCatalog(catalog) { this.catalog = catalog; }

  destroy() {
    this.abort.abort();
    this.countUp?.destroy();
    this.reveal?.destroy();
    this.graph?.destroy();
  }
}
