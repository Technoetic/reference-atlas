import { releases } from '../core/release-index.mjs';
import { addedIn, sourcePage, releaseId, filterSources } from '../core/catalog.mjs';
import { comparisonOptions, evidenceGroups, filterDefaults, pagination, releaseHistory } from './library.mjs';
import { artworkCover } from './art.mjs';
import { escapeHTML as esc, kindLabel, kindKorean, pluginLabel, safeURL, sourceCard, sourceBadges, sourceHint } from './util.mjs';

export class SourcesScreen {
  constructor({ element, catalog, state, onState, onSource, onRefresh = async () => false }) { this.element = element; this.catalog = catalog; this.state = state; this.onState = onState; this.onSource = onSource; this.onRefresh = onRefresh; this.abort = new AbortController(); this.lastDetailId = null; this.lastTriggerId = null; this.pendingRestoreFocusId = null; }
  mount() {
    this.element.innerHTML = `<section class="library-page">
      <div class="page-heading">
        <div><p class="eyebrow">REFERENCE LIBRARY / 출처 탐색</p><h1>IDEAS HAVE <span>ORIGINS.</span></h1></div>
        <div class="sync-tools"><time>${esc(this.catalog.updatedAt ? new Date(this.catalog.updatedAt).toLocaleDateString('ko-KR',{timeZone:'Asia/Seoul'}) : '')} 기준</time>
        <button type="button" id="refresh-catalog">대장 새로고침 ↻</button><span id="refresh-status" role="status"></span></div>
      </div>
      <div class="library-toolbar">
        <div class="shelves" role="group" aria-label="탐색 방식">
          <button type="button" data-shelf="all">전체 출처</button>
          <button type="button" data-shelf="recent">최근 등록</button>
          <button type="button" data-shelf="compare">공통 참조</button>
          <button type="button" id="history-toggle" aria-controls="catalog-history" aria-expanded="false">변경 이력 <span aria-hidden="true">＋</span></button>
        </div>
        <ol id="catalog-history" hidden>${releaseHistory()}</ol>
        <div id="comparison" hidden>${comparisonOptions(this.catalog.sources)}</div>
        <label class="search-field"><span class="search-icon" aria-hidden="true">⌕</span><span class="sr-only">출처 검색</span><input id="source-search" type="search" placeholder="제목, 저장소, 태그, URL, 식별자로 검색" autocomplete="off"></label>
        <div class="filter-row">
          <label><span>저장소</span><select id="plugin-filter"><option value="all">전체 저장소</option><option value="agentic-vault">Agentic Vault</option><option value="semantic-crosscheck">Semantic Crosscheck</option><option value="node-pg-defense">Node PG Defense</option><option value="decision-router">Decision Router</option><option value="epcis">EPCIS &amp; CBV</option><option value="bqa">${pluginLabel('bqa')}</option><option value="shared">공통 참조</option></select></label>
          <label><span>종류</span><select id="kind-filter"><option value="all">전체 종류</option><option value="paper">논문</option><option value="project">프로젝트</option><option value="article">공식 문서·기사</option><option value="format">공개 규격</option></select></label>
          <label><span>주제</span><select id="tag-filter"><option value="">전체 주제</option></select></label>
          <label><span>정렬</span><select id="sort-filter"><option value="title">이름 A → Z</option><option value="recent">등록 최신순</option><option value="year-desc">연도 최신순</option><option value="year-asc">연도 오래된순</option><option value="connections">참조 연결순</option></select></label>
        </div>
      </div>
      <p class="library-footnote" id="bqa-portfolio" hidden><a href="https://technoetic.github.io/ax-portfolio/#sbqa">${pluginLabel('bqa')} 포트폴리오 보기 ↗</a><span>디지털 사전 검증은 실물 인쇄 등급 인증과 다릅니다.</span></p>
      <div id="source-detail"></div>
      <div class="result-meta" tabindex="-1"><p role="status" aria-atomic="true"><b id="result-count">0</b>건 <span id="result-context"></span></p>
        <button type="button" class="reset-filters">필터 초기화 ↺</button></div>
      <div class="source-grid" id="source-results"></div>
      <nav class="source-pages" aria-label="출처 페이지"></nav>
      <div class="library-footnote"><span>연도는 확인된 기록 또는 arXiv 식별자 기준으로 학술지 출판 연도와 다를 수 있습니다.</span><a href="./data/catalog.json" download>전체 대장 JSON ↓</a></div>
    </section>`;
    const $ = selector => this.element.querySelector(selector);
    const options = {signal: this.abort.signal};
    const tags = [...new Set(this.catalog.sources.flatMap(s => s.tags))].sort((a,b) => a.localeCompare(b,'ko'));
    for (const tag of tags) $('#tag-filter').add(new Option(tag,tag));
    const filters = (patch, replace=false) => this.onState({source:null, page:null, ...patch}, {replace});
    $('#refresh-catalog').addEventListener('click', async event => {
      const button = event.currentTarget;
      button.disabled = true;
      button.textContent = '확인 중…';
      if (!await this.onRefresh() && button.isConnected) {
        button.disabled = false;
        button.textContent = '대장 새로고침 ↻';
        $('#refresh-status').textContent = '갱신하지 못했습니다. 기존 목록은 계속 사용할 수 있습니다.';
      }
    },options);
    $('#source-search').addEventListener('input', event => filters({q:event.target.value},true),options);
    for (const key of ['plugin','kind','tag','sort']) {
      $('#'+key+'-filter').addEventListener('change', event => {
        const patch = {[key]:event.target.value};
        if (key==='plugin') patch.compare=null;
        filters(patch);
      },options);
    }
    const history = $('#catalog-history');
    const toggleHistory = show => {
      history.hidden = !show;
      $('#history-toggle').setAttribute('aria-expanded',String(show));
      $('#history-toggle span').textContent = show ? '−' : '＋';
    };
    $('#history-toggle').addEventListener('click',()=>toggleHistory(history.hidden),options);
    $('.reset-filters').addEventListener('click',()=>{toggleHistory(false);filters(filterDefaults)},options);
    this.element.addEventListener('click', event => {
      const btn=event.target.closest('button');
      if (!btn) return;
      const {source,shelf,batch,pair,page} = btn.dataset;
      if (source) { this.lastTriggerId=source; this.onSource(source); }
      if (btn.hasAttribute('data-close-detail')) {
        this.pendingRestoreFocusId=this.lastTriggerId || this.lastDetailId;
        this.onState({source:null});
      }
      if (shelf || batch) {
        toggleHistory(false);
        filters({...filterDefaults, release:batch || (shelf==='recent'?'recent':null),
          sort:batch||shelf==='recent'?'recent':null, plugin:shelf==='compare'?'shared':null});
      }
      if (pair) {
        const [plugin,compare]=pair.split(',');
        filters(btn.getAttribute('aria-pressed')==='true' ? {plugin:'shared',compare:null} : {plugin,compare});
      }
      if (page) {
        this.focusResults = true;
        filters({page:page==='1'?null:page});
      }
    }, options);
    this.update(this.state);
  }
  update(state) {
    this.state = state;
    const $ = selector => this.element.querySelector(selector);
    const shared = state.plugin==='shared'||Boolean(state.compare);
    const shelf = shared?'compare':state.release?'recent':'all';
    for (const btn of this.element.querySelectorAll('[data-shelf]')) btn.setAttribute('aria-pressed',String(btn.dataset.shelf===shelf));
    $('#comparison').hidden=!shared;
    for (const btn of this.element.querySelectorAll('[data-pair]')) {
      const pair=btn.dataset.pair.split(',');
      btn.setAttribute('aria-pressed',String(pair.includes(state.plugin)&&pair.includes(state.compare)));
    }
    const query=state.q || '';
    if ($('#source-search').value!==query) $('#source-search').value=query;
    for (const [key,fallback] of [['plugin','all'],['kind','all'],['tag',''],['sort','title']]) {
      const field=$('#'+key+'-filter');
      field.value=state[key]||fallback;
    }
    const {plugin,compare,kind,sort,tag,release}=state;
    const portfolio=$('#bqa-portfolio');
    if (portfolio) portfolio.hidden=plugin!=='bqa' && compare!=='bqa';
    const key=JSON.stringify([query,plugin,compare,kind,sort,tag,release,state.page]);
    if(this.listKey!==key){
      this.listKey=key;
      const sources=filterSources(this.catalog,{query,plugin,compare,kind,sort,tag,release});
      const {page,pages,start,rows}=sourcePage(sources,state.page);
      $('#result-count').textContent=String(sources.length);
      const batch=releases.find(r=>releaseId(r)===release);
      const context=[query && '“'+query+'”',tag,compare && pluginLabel(plugin)+' × '+pluginLabel(compare),
        release==='recent'?'최근 '+releases.length+'회 갱신에서 추가':batch?.date,
        pages>1 && (start+1)+'–'+(start+rows.length)+'번째 · '+page+' / '+pages+'쪽'];
      $('#result-context').textContent=context.filter(Boolean).join(' · ');
      $('#source-results').innerHTML=rows.length?rows.map((s,i)=>sourceCard(s,start+i)).join(''):this.emptyState(state);
      $('.source-pages').innerHTML=pagination(page,pages);
      $('.source-pages').hidden=pages<2;
      if (this.focusResults) {
        this.focusResults=false;
        $('.result-meta').scrollIntoView({block:'start',behavior:'instant'});
        $('.result-meta').focus({preventScroll:true});
      }
    }
    if (state.source || this.lastDetailId) this.renderDetail(state.source);
  }
  emptyState({ plugin }) {
    const snapshots = this.catalog.snapshots || {};
    if (Object.hasOwn(snapshots, plugin) && !this.catalog.sources.some(source => source.uses.some(use => use.plugin === plugin))) {
      const url = safeURL(snapshots[plugin].url);
      return `<div class="empty-state"><h2>${esc(pluginLabel(plugin))}</h2><p>이 스냅샷에 등록된 연구 출처는 0개입니다.</p>${url ? `<a class="text-link" href="${esc(url)}" target="_blank" rel="noopener noreferrer">검토한 저장소 버전 보기 ↗</a>` : ''}</div>`;
    }
    return `<div class="empty-state"><span aria-hidden="true">∅</span><h2>일치하는 출처가 없습니다.</h2><p>검색어나 필터를 바꿔 보세요.<br>검색 결과 없음은 새로운 연구라는 뜻이 아닙니다.</p></div>`;
  }
  renderDetail(id) {
    const container = this.element.querySelector('#source-detail');
    const changed = (id || null) !== this.lastDetailId;
    if (!id) {
      container.innerHTML = '';
      this.lastDetailId = null;
      if (this.pendingRestoreFocusId) {
        const restoreId = this.pendingRestoreFocusId;
        this.pendingRestoreFocusId = null;
        const cards = this.element.querySelectorAll?.('[data-source]') || [];
        const trigger = [...cards].find(el => el.dataset?.source === restoreId);
        trigger?.focus?.({ preventScroll: true });
        if(trigger) trigger.scrollIntoView?.({block:'nearest',behavior:'instant'});
        else this.element.querySelector('.result-meta')?.focus?.();
      }
      return;
    }
    this.pendingRestoreFocusId = null;
    this.lastDetailId = id;
    const source = this.catalog.sources.find(item => item.id === id || item.keys?.includes(id));
    if (!source) {
      container.innerHTML = `<aside class="detail-panel" aria-labelledby="detail-title"><button class="detail-close" type="button" data-close-detail aria-label="상세 닫기">×</button><h2 id="detail-title" tabindex="-1">기록을 찾을 수 없습니다.</h2><p>이 스냅샷에 없는 식별자입니다. 전체 목록에서 다시 찾아보세요.</p></aside>`;
      if (changed) this.focusDetail(container);
      return;
    }
    const url = safeURL(source.url);
    const uses = evidenceGroups(source,this.state);
    const added = addedIn(source.id);
    const citation = source.sourceLinkType==='citation'||(source.id.startsWith('name:')&&source.url?.includes('/blob/'));
    container.innerHTML = `<aside class="detail-panel" aria-labelledby="detail-title">${artworkCover(source, { detail: true })}<button class="detail-close" type="button" data-close-detail aria-label="상세 닫기">×</button><p class="eyebrow">${kindLabel(source.kind)} / SOURCE DETAIL</p><h2 id="detail-title" tabindex="-1">${esc(source.title)}</h2>${sourceHint(source)}<div class="detail-meta">${sourceBadges(source)}${added?`<span>대장 등록 ${esc(added.date)}</span>`:''}${source.year ? `<span>${source.year}</span>` : ''}<span>${kindKorean(source.kind)}</span></div><div class="detail-key">${esc((source.keys || [source.id]).join(' · '))}</div>${source.note ? `<p class="detail-note">${esc(source.note)}</p>` : ''}${url ? `<a class="button button-lime detail-original" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${citation?'인용 위치 열기':'원문·프로젝트 열기'} ↗</a>` : '<p>이 출처에 등록된 원문 링크가 없습니다.</p>'}<div class="evidence-list${source.uses.length>1?' compare-uses':''}" >${uses}</div><p class="scope-note">위 기록은 공개 저장소의 참조 근거입니다. 전체 코드 도입, 논문 성능 재현 또는 현재 버전의 구현 범위를 인증하지 않습니다.</p></aside>`;
    if (changed) this.focusDetail(container);
  }
  focusDetail(container = this.element.querySelector?.('#source-detail')) {
    const panel = container?.querySelector?.('.detail-panel');
    const heading = panel?.querySelector?.('#detail-title');
    const reduced = Boolean(globalThis.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches);
    const rect = panel?.getBoundingClientRect?.();
    const far = !rect || Math.abs(rect.top) > 400;
    panel?.scrollIntoView?.({ behavior: reduced || far ? 'instant' : 'smooth', block: 'start' });
    heading?.focus?.({ preventScroll: true });
  }
  destroy() { this.abort.abort(); }
}
