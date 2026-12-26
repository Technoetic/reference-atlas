import { KINDS, STATUSES } from '../core/labels.mjs';
import { repositories, repositoryURL } from '../core/plugins.mjs';
import { EXAMPLES, FORMS } from './answer.mjs';
import { dot } from './cards.mjs';
import { SITE, catalogStats, escapeHTML as esc, externalLink, link, reportURL } from './util.mjs';

const terms = (rows, key) => `<dl class="terms">${rows.map(([value, label, text]) =>
  `<div><dt><a href="${link({ view: 'sources', [key]: value })}" data-nav>${esc(label)}</a></dt><dd>${esc(text)}</dd></div>`).join('')}</dl>`;

const KIND_TEXT = {
  paper: '학술지·학회 논문과 arXiv 같은 공개 원고입니다.',
  project: '코드를 볼 수 있는 소프트웨어와 그 저장소입니다.',
  article: '공식 설명서, 기술 블로그, 기사입니다.',
  format: 'RFC, W3C, GS1, ISO, FIPS처럼 정해진 규격입니다.',
};

/** What the rows without a card are, by their reason. */
export const WITHOUT_CARD = {
  vulnerability: '취약점 번호',
  part: '카드가 있는 자료에 딸린 쪽과 개별 공지',
  mentioned: '이름만 나온 규격',
  named: '주소 없이 이름만 적힌 자료',
  tool: '설치하거나 실행만 하는 도구',
  service: '서비스 주소',
  code: '논문에 딸린 코드',
  identifier: '이름표로 쓰는 주소',
  front: '사이트의 첫 화면',
  gone: '이제 열리지 않는 주소',
  convention: '글쓰기와 작업 관례의 출처',
  terms: '이용 조건',
  corrected: '문서가 나중에 고친 번호',
};
const FEW = 3;

function withoutCard(cited) {
  const counts = Object.entries(WITHOUT_CARD).map(([reason, label]) => [label, cited.filter(row => row.reason === reason).length]);
  const many = counts.filter(([, count]) => count >= FEW);
  const rest = cited.length - many.reduce((sum, [, count]) => sum + count, 0);
  return [...many.map(([label, count]) => `${label} ${count}건`), ...(rest ? [`그 밖의 것 ${rest}건`] : [])].join(', ');
}

export function freshness(status, plugin) {
  const row = status?.repositories?.[plugin];
  if (!row) return '최신 판 확인 정보가 없습니다';
  return row.behind ? `최신 판은 ${row.latest}이고 아직 반영하기 전입니다` : '최신 판과 같습니다';
}

function snapshotRows(catalog, status) {
  return repositories.map(({ id, label }) => {
    const pin = catalog.snapshots?.[id];
    if (!pin) return '';
    return `<tr><th scope="row">${dot(id)}${externalLink(repositoryURL(id), esc(label))}</th>
      <td>${esc(pin.version)}</td><td>${externalLink(pin.url, `<code>${esc(pin.commit.slice(0, 7))}</code>`)}</td>
      <td>${esc(freshness(status, id))}</td></tr>`;
  }).join('');
}

export function aboutMarkup(catalog, status = null) {
  const count = repositories.length;
  const { total, papers, projects, articles } = catalogStats(catalog);
  const example = EXAMPLES[1];
  return `<article class="about-page"><p class="eyebrow"><span lang="en">ABOUT THIS ATLAS</span> / 안내</p><h1><span class="sr-only">안내</span> <span lang="en">READ THE <span>MAP.</span></span></h1>
    <p class="lead">공개 저장소 ${count}곳이 문서에 적은 논문·오픈소스·표준·공식 문서 ${total.toLocaleString('ko-KR')}건을 모아, 어디에 어떻게 썼는지 보여 주는 지도입니다. 새 자료를 볼 때 이미 참고한 것인지 먼저 확인하는 데 씁니다.</p>
    <nav class="about-index" aria-label="안내 차례"><ul>
      <li><a href="#about-find">찾는 법</a></li><li><a href="#about-words">말의 뜻</a></li><li><a href="#about-limits">한계</a></li>
      <li><a href="#about-pins">기준 판</a></li><li><a href="#about-terms">이용 조건</a></li><li><a href="#about-data">내려받기</a></li></ul></nav>

    <section id="about-find"><h2>찾는 법</h2>
      <p><a href="?view=sources" data-nav>출처 탐색</a>에서 저장소, 종류, 주제별로 자료를 좁힐 수 있습니다. 아래는 ${FORMS}로 연결한 예시입니다.</p>
      <ul class="examples">${EXAMPLES.map(text => `<li><a class="chip" href="${esc(link({ view: 'sources', q: text }))}" data-nav>${esc(text)}</a></li>`).join('')}</ul>
      <p>자료 링크의 <code>q</code> 값이 일반 낱말이면 제목, 요약, 쓰임, 인용문에서 찾습니다.</p>
      <h3>터미널에서 찾기</h3>
      <p>저장소를 받은 뒤 Python 3.10 이상에서 같은 답을 얻을 수 있습니다.</p>
      <pre><code>python -X utf8 scripts/check_references.py --published --url "${esc(example)}"</code></pre></section>

    <section id="about-words"><h2>말의 뜻</h2>
      <h3>종류</h3><p>논문 ${papers}건, 오픈소스·표준 ${projects}건, 문서·기사 ${articles}건이 있습니다.</p>
      ${terms(Object.entries(KINDS).map(([id, { label }]) => [id, label, KIND_TEXT[id]]), 'kind')}
      <h3>쓰임</h3><p>저장소 문서의 인용 줄을 읽고 나눈 것입니다. 상세 화면에서 그 줄을 바로 확인할 수 있습니다.</p>
      ${terms(Object.entries(STATUSES).map(([id, { label, text }]) => [id, label, text]), 'status')}
      <h3>카드 없이 나온 곳만 적은 주소와 번호</h3><p>다음 ${(catalog.cited ?? []).length}건은 카드를 만들지 않았습니다: ${withoutCard(catalog.cited ?? [])}. 이런 것을 찾으면 어느 저장소의 몇째 줄에 나오는지와 카드가 없는 까닭을 답하고, 이어지는 카드가 있으면 함께 보여 줍니다. 취약점 번호로 된 카드는 이 기준을 정하기 전에 만든 것입니다.</p>
      <h3>연도</h3><p>논문은 첫 공개판이 나온 해이거나 학술지·학회에 실린 해입니다. 문서와 규격은 발행된 해, 오픈소스는 저장소를 만든 해입니다. 상세 화면에 어느 쪽인지 적혀 있습니다. 계속 바뀌는 문서와 확인하지 못한 자료에는 연도를 적지 않습니다.</p></section>

    <section id="about-limits"><h2>한계</h2><ul>
      <li>저장소 ${count}곳의 문서에 적힌 자료와 번호, 코드에 적힌 규격·취약점 번호만 있습니다. 읽었지만 적지 않은 자료는 없습니다.</li>
      <li>‘목록에 없다’는 답은 새로운 자료라는 증거가 아닙니다.</li>
      <li>인용한 기록은 코드를 가져왔거나 결과를 재현했다는 증거가 아닙니다.</li>
      <li>요약과 쓰임 설명은 AI 모델이 저장소의 인용 줄과 자료 소개를 읽고 썼습니다. 자료의 저자가 검토한 글이 아니고 틀릴 수 있으니, 인용문과 원문을 먼저 믿으세요.</li>
      <li>카드 그림은 이해를 돕기 위해 만든 그림입니다. 자료의 실제 모습이나 논문의 그림이 아닙니다. 그림 위의 영어 낱말은 그림의 이름입니다.</li></ul></section>

    <section id="about-pins"><h2>기준 판</h2>
      <p>아래 판의 문서를 읽어 만들었습니다. 인용 링크는 그 판의 커밋을 가리키므로 저장소가 바뀌어도 같은 줄을 엽니다. 새 판의 문서에서 사라진 글에는 ‘이전 판’ 표시를 붙이고, 그 글이 있던 판으로 잇습니다.</p>
      <table aria-label="저장소별 기준 판"><thead><tr><th scope="col">저장소</th><th scope="col">판</th><th scope="col">커밋</th><th scope="col">최신 판과의 차이</th></tr></thead>
      <tbody id="snapshot-rows">${snapshotRows(catalog, status)}</tbody></table></section>

    <section id="about-terms"><h2>이용 조건</h2>
      <p>코드, 요약·쓰임 설명, 카드 그림은 <a href="${SITE}/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT 조건</a>으로 쓸 수 있습니다. 자료의 제목과 인용문은 각 원저작자의 것입니다.</p></section>

    <section id="about-data"><h2>내려받기와 알리기</h2>
      <p>모든 자료 목록은 JavaScript 없이도 열리고, 자료마다 주소가 따로 있습니다.</p>
      <ul class="about-links">
      <li><a class="text-link" href="./s/">모든 자료 목록</a></li>
      <li><a class="text-link" href="./data/catalog.json" download>전체 목록 JSON</a></li>
      <li><a class="text-link" href="./data/catalog.csv" download>전체 목록 CSV</a></li>
      <li>${externalLink(SITE, '이 앱의 저장소', 'text-link')}</li>
      <li>${externalLink(reportURL(), '틀린 내용 알리기', 'text-link')}</li></ul></section></article>`;
}

export class AboutScreen {
  constructor({ element, catalog, loadStatus }) {
    Object.assign(this, { element, catalog, loadStatus });
  }

  mount() {
    this.element.innerHTML = aboutMarkup(this.catalog);
    this.loadStatus().then(status => {
      const rows = this.element.querySelector('#snapshot-rows');
      if (status && rows) rows.innerHTML = snapshotRows(this.catalog, status);
    });
  }

  update() {}
  setCatalog(catalog) { this.catalog = catalog; }
  destroy() {}
}
