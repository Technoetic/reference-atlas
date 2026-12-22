import { catalogStats, pluginLabel, pluginClass, sourceCard } from './util.mjs';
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
    description: 'Node.js와 PostgreSQL의<br>SQL 방어 규칙을 점검합니다.',
  },
  {
    id: 'decision-router', heading: 'Decision<br>Router', eyebrow: 'DECISION ROUTING · TOOL SEARCH',
    description: '요청의 의도에 맞는 판단 모델이나<br>도구를 찾습니다.',
  },
  {
    id: 'epcis', heading: 'EPCIS & CBV', eyebrow: 'MANUFACTURING TRACEABILITY',
    description: '다섯 유형의 사건을 연결해<br>출하 당시 구성을 재현합니다.',
  },
  {
    id: 'bqa', heading: pluginLabel('bqa'), eyebrow: 'BARCODE QUALITY ASSURANCE',
    description: '제조 라벨의 인쇄 전 검증과<br>바코드 판독 품질을 점검합니다.',
  },
];

function systemPanel(system, index, catalog) {
  const { papers, projects, articles } = catalogStats(catalog, system.id);
  return `<a class="system-panel system-${pluginClass(system.id)}" href="?view=sources&plugin=${system.id}" data-nav data-reveal data-reveal-stagger="${index}">
    <span class="system-icon">${String(index + 1).padStart(2, '0')}<span aria-hidden="true">↗</span></span>
    <p class="eyebrow">${system.eyebrow}</p><h3 aria-label="${pluginLabel(system.id)}">${system.heading}</h3><p>${system.description}</p>
    <div class="system-bottom"><span><b>${countUpMarkup(papers)}</b> 논문</span><span><b>${countUpMarkup(projects)}</b> 프로젝트·규격</span><span><b>${countUpMarkup(articles)}</b> 문서</span><span class="system-arrow" aria-hidden="true">↗</span></div>
  </a>`;
}

export function mapMarkup() {
  return `<section class="hero-map" aria-label="연구 출처 연결 지도">
    <p class="sr-only" id="map-help">방향키로 출처를 고르고 Enter로 엽니다. +와 −로 확대하거나 축소하고, Shift와 방향키로 이동하고, 0으로 초기화합니다.</p>
    <div class="map-stage" tabindex="0" role="slider" aria-label="지도 출처 선택" aria-describedby="map-help"
      aria-valuemin="0" aria-valuemax="0" aria-valuenow="0" aria-valuetext="선택 전">
      <canvas aria-hidden="true"></canvas>
      ${SYSTEMS.map(({ id, heading }) => `<div class="map-hub hub-${pluginClass(id)}" data-plugin="${id}" aria-hidden="true"><b>${heading}</b></div>`).join('')}
      <span class="map-tooltip" aria-hidden="true" hidden></span>
    </div>
    <p class="map-fallback" hidden><a href="?view=sources" data-nav>출처 목록 열기 ↗</a></p>
    <div class="map-legend">${SYSTEMS.map(({ id, heading }) => `<a href="?view=sources&plugin=${id}" data-nav><i class="legend-${pluginClass(id)}"></i> ${heading.replace('<br>', ' ')}</a>`).join('')}<a href="?view=sources&plugin=shared" data-nav><i class="legend-shared"></i> 공통 참조</a></div>
  </section>`;
}

export class AtlasScreen {
  constructor({ element, catalog, state = {}, onSource, animateMetrics = true }) {
    Object.assign(this, { element, catalog, state, onSource, animateMetrics });
  }
  mount() {
    const stats = catalogStats(this.catalog);
    const preferredIDs = ['arxiv:2502.12110', 'github:sqlancer/sqlancer', 'doi:10.1145/1111037.1111070', 'url:https://bizrouter.ai/docs/decisions', 'doi:10.1016/s0268-4012(03)00066-5', 'github:zxing-cpp/zxing-cpp'];
    const preferred = preferredIDs.map(id => this.catalog.sources.find(source => source.id === id || source.keys?.includes(id))).filter(Boolean);
    const remaining = [...this.catalog.sources].filter(source => !preferred.some(item => item.id === source.id)).sort((a, b) => b.uses.length - a.uses.length || a.title.localeCompare(b.title));
    const featured = [...preferred, ...remaining].slice(0, SYSTEMS.length);
    this.element.innerHTML = `<section class="hero"><div class="hero-noise" aria-hidden="true"></div><div class="hero-copy"><p class="eyebrow"><span class="live-dot" aria-hidden="true"></span> SIX SYSTEMS. ONE KNOWLEDGE GRAPH.</p><h1>BUILT<br>ON<br><span>RESEARCH<span class="hero-period">.</span></span></h1><p class="hero-korean">읽은 연구가,<br><strong>다음 코드가 된다.</strong></p><p class="hero-description">여섯 프로젝트가 참고한 논문과 오픈소스, 공식 문서.<br>지도의 점을 선택해 어떤 설계에 쓰였는지 살펴보세요.</p><div class="hero-actions"><a class="button button-lime" href="?view=sources" data-nav>연구 탐색하기 <span aria-hidden="true">↗</span></a></div></div>${mapMarkup()}<div class="hero-stats"><div><strong>${countUpMarkup(stats.papers)}<span aria-hidden="true">↗</span></strong><span>고유 논문</span></div><div><strong>${countUpMarkup(stats.projects)}<span aria-hidden="true">↗</span></strong><span>프로젝트·공개 규격</span></div><div><strong>${countUpMarkup(stats.articles)}<span aria-hidden="true">↗</span></strong><span>공식 문서</span></div><div><strong>${countUpMarkup(stats.shared)}<span aria-hidden="true">↗</span></strong><span>공통 참조</span></div></div><a href="#systems" class="scroll-cue">SCROLL TO CONNECT <span aria-hidden="true">↓</span></a></section>
      <section class="story-section" id="systems"><div class="section-heading" id="three-systems" data-reveal><p class="eyebrow">01 / THE SYSTEMS</p><h2>서로 다른 질문.<br><span>연결되는 근거.</span></h2><p>기억 관리, 의미 검증, SQL 방어, 모델 선택, 제조 이력 추적, 바코드 품질.<br>프로젝트별로 설계와 검증에 쓰인 자료를 살펴보세요.</p></div><div class="system-grid">${SYSTEMS.map((system, index) => systemPanel(system, index, this.catalog)).join('')}</div></section>
      <section class="featured-section"><div class="section-heading section-inline" data-reveal><div><p class="eyebrow">02 / FOLLOW THE REFERENCES</p><h2>아이디어의<br><span>출발점으로.</span></h2></div><a class="text-link" href="?view=sources" data-nav>전체 출처 보기 <span aria-hidden="true">↗</span></a></div><div class="source-grid featured-grid">${featured.map((source, index) => sourceCard(source, index, { reveal: true, stagger: index })).join('')}</div></section>`;
    this.graph = new Constellation(this.element.querySelector('.hero-map'), this.catalog.sources, source => this.onSource(source.id), {
      topic: this.state.tag,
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
