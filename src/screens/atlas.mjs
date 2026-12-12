import { escapeHTML, catalogStats, pluginLabel, pluginClass, sourceCard } from './util.mjs';
import { Constellation } from '../visuals/constellation.mjs';
import { CountUp, countUpMarkup } from '../visuals/countup.mjs';
import { ScrollReveal } from '../visuals/reveal.mjs';

const SYSTEMS = [
  {
    id: 'agentic-vault', heading: 'Agentic<br>Vault', eyebrow: 'PERSISTENT AGENTIC MEMORY',
    description: '세션을 넘어 기억을 연결하는<br>파일 기반 에이전틱 메모리.',
  },
  {
    id: 'semantic-crosscheck', heading: 'Semantic<br>Crosscheck', eyebrow: 'CROSSCHECK THE MEANING',
    description: '데이터와 규칙의 의미를 대조하는<br>다층 검증 도구.',
  },
  {
    id: 'node-pg-defense', heading: 'Node PG<br>Defense', eyebrow: 'POSTGRESQL DEFENSE CONTROLS',
    description: 'Node.js와 PostgreSQL의 SQL 방어 통제를<br>리팩터링·점검하는 보안 플러그인.',
  },
  {
    id: 'agentic-vault-decision-router', heading: 'Decision<br>Router', eyebrow: 'AGENTIC VAULT · DECISION ROUTING',
    description: '프롬프트의 의도에 따라<br>판단 모델을 고르거나 도구를 찾습니다.',
  },
];

function systemPanel(system, index, catalog) {
  const { papers, projects, articles } = catalogStats(catalog, system.id);
  return `<a class="system-panel system-${pluginClass(system.id)}" href="?view=sources&plugin=${system.id}" data-nav data-reveal data-reveal-stagger="${index}">
    <span class="system-icon">${String(index + 1).padStart(2, '0')}<span aria-hidden="true">↗</span></span>
    <p class="eyebrow">${system.eyebrow}</p><h3 aria-label="${pluginLabel(system.id)}">${system.heading}</h3><p>${system.description}</p>
    <div class="system-bottom"><span><b>${countUpMarkup(papers)}</b> 논문</span><span><b>${countUpMarkup(projects)}</b> 프로젝트·규격</span><span><b>${countUpMarkup(articles)}</b> 기사</span><span class="system-arrow" aria-hidden="true">↗</span></div>
  </a>`;
}

export function mapMarkup(sources) {
  const topics = new Set(sources.flatMap(source => source.tags || []));
  const options = [...topics].sort((a, b) => a.localeCompare(b, 'ko'))
    .map(tag => `<option value="${escapeHTML(tag)}">${escapeHTML(tag)}</option>`).join('');
  return `<section class="hero-map" aria-label="연구 출처 연결 지도">
    <div class="map-toolbar">
      <select class="map-topic" aria-label="지도 주제"><option value="">전체 주제</option>${options}</select>
      <div class="map-zoom" role="group" aria-label="지도 배율">
        <button type="button" data-map="out" aria-label="지도 축소">−</button>
        <button type="button" data-map="reset" aria-label="지도 배율과 위치 초기화" title="지도 초기화">100%</button>
        <button type="button" data-map="in" aria-label="지도 확대">+</button>
      </div>
    </div>
    <div class="map-summary">
      <span class="map-count" role="status" aria-atomic="true"></span>
      <a class="map-list" href="?view=sources" data-nav>전체 출처 보기 ↗</a>
    </div>
    <p class="sr-only" id="map-help">방향키로 출처를 고르고 Enter로 상세 정보를 엽니다. 확대 후 Shift와 방향키로 지도를 움직이고 0으로 초기화합니다.</p>
    <div class="map-stage" tabindex="0" role="slider" aria-label="지도 출처 선택" aria-describedby="map-help"
      aria-valuemin="0" aria-valuemax="0" aria-valuenow="0" aria-valuetext="선택 전">
      <canvas aria-hidden="true"></canvas>
      ${SYSTEMS.map(({ id, heading }) => `<div class="map-hub hub-${pluginClass(id)}" data-plugin="${id}" aria-hidden="true"><b>${heading}</b></div>`).join('')}
    </div>
    <p class="map-fallback" hidden>지도를 그릴 수 없습니다. 아래 화살표로 출처와 연결된 플러그인을 확인하세요.</p>
    <div class="map-legend">${SYSTEMS.map(({ id, heading }) => `<span><i class="legend-${pluginClass(id)}"></i> ${heading.replace('<br>', ' ')}</span>`).join('')}<span><i class="legend-shared"></i> 공통 참조</span></div>
    <div class="map-reader">
      <button type="button" data-map="prev" aria-label="이전 출처">←</button>
      <button type="button" data-map="open"><span class="map-title"></span><span class="map-connections"></span></button>
      <button type="button" data-map="next" aria-label="다음 출처">→</button>
      <span class="sr-only map-announcement" role="status" aria-atomic="true"></span>
    </div>
  </section>`;
}

export class AtlasScreen {
  constructor({ element, catalog, state = {}, onState, onSource, animateMetrics = true }) {
    Object.assign(this, { element, catalog, state, onState, onSource, animateMetrics });
  }
  mount() {
    const stats = catalogStats(this.catalog);
    const preferredIDs = ['arxiv:2502.12110', 'github:sqlancer/sqlancer', 'doi:10.1145/1111037.1111070', 'url:https://bizrouter.ai/docs/decisions'];
    const preferred = preferredIDs.map(id => this.catalog.sources.find(source => source.id === id || source.keys?.includes(id))).filter(Boolean);
    const remaining = [...this.catalog.sources].filter(source => !preferred.some(item => item.id === source.id)).sort((a, b) => b.uses.length - a.uses.length || a.title.localeCompare(b.title));
    const featured = [...preferred, ...remaining].slice(0, 4);
    this.element.innerHTML = `<section class="hero"><div class="hero-noise" aria-hidden="true"></div><div class="hero-copy"><p class="eyebrow"><span class="live-dot" aria-hidden="true"></span> FOUR PLUGINS. ONE KNOWLEDGE GRAPH.</p><h1>BUILT<br>ON<br><span>RESEARCH<span class="hero-period">.</span></span></h1><p class="hero-korean">읽은 연구가,<br><strong>다음 코드가 된다.</strong></p><p class="hero-description">네 플러그인이 참고한 논문·오픈소스·공식 기사.<br>그 연결을 펼치고, 다음 발견의 출발점을 확인하세요.</p><div class="hero-actions"><a class="button button-lime" href="?view=sources" data-nav>연구 탐색하기 <span aria-hidden="true">↗</span></a></div></div>${mapMarkup(this.catalog.sources)}<div class="hero-stats"><div><strong>${countUpMarkup(stats.papers)}<span aria-hidden="true">↗</span></strong><span>고유 논문</span></div><div><strong>${countUpMarkup(stats.projects)}<span aria-hidden="true">↗</span></strong><span>프로젝트·공개 규격</span></div><div><strong>${countUpMarkup(stats.articles)}<span aria-hidden="true">↗</span></strong><span>공식 기사</span></div><div><strong>${countUpMarkup(stats.shared)}<span aria-hidden="true">↗</span></strong><span>플러그인 공통 참조</span></div></div><a href="#systems" class="scroll-cue">SCROLL TO CONNECT <span aria-hidden="true">↓</span></a></section>
      <section class="story-section" id="systems"><div class="section-heading" id="three-systems" data-reveal><p class="eyebrow">01 / THE SYSTEMS</p><h2>서로 다른 질문.<br><span>연결되는 근거.</span></h2><p>기억 관리, 의미 검증, 쿼리 방어, 의사결정 라우팅.<br>각 플러그인이 참고한 출처를 살펴보세요.</p></div><div class="system-grid">${SYSTEMS.map((system, index) => systemPanel(system, index, this.catalog)).join('')}</div></section>
      <section class="featured-section"><div class="section-heading section-inline" data-reveal><div><p class="eyebrow">02 / FOLLOW THE REFERENCES</p><h2>아이디어의<br><span>출발점으로.</span></h2></div><a class="text-link" href="?view=sources" data-nav>전체 출처 보기 <span aria-hidden="true">↗</span></a></div><div class="source-grid featured-grid">${featured.map((source, index) => sourceCard(source, index, { reveal: true, stagger: index })).join('')}</div></section>`;
    this.graph = new Constellation(this.element.querySelector('.hero-map'), this.catalog.sources, source => this.onSource(source.id), {
      topic: this.state.tag,
      onTopic: tag => this.onState?.({ tag: tag || null, source: null }),
    });
    this.countUp = new CountUp(this.element, { animate: this.animateMetrics });
    this.reveal = new ScrollReveal(this.element);
    this.click = event => { const button = event.target.closest('[data-source]'); if (button) this.onSource(button.dataset.source); }; this.element.addEventListener('click', this.click);
  }
  syncMotion(options) { this.reveal?.sync(options); this.countUp?.sync({ settleAbove: Boolean(options?.immediate) }); }
  update(state) {
    this.state = state;
    this.graph?.setTopic(state.tag);
  }
  destroy() { this.countUp?.destroy(); this.reveal?.destroy(); this.graph?.destroy(); this.element.removeEventListener('click', this.click); }
}
