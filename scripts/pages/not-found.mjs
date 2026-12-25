import { page } from './html.mjs';
import { BASE_PATH, SITE_NAME } from './site.mjs';

// GitHub Pages serves this file at any depth, so every address in it starts from the site root.
export const notFoundPage = stylesheet => page({
  title: `찾을 수 없는 주소 · ${SITE_NAME}`,
  metas: [['robots', 'noindex']],
  stylesheet,
  home: BASE_PATH,
  body: `    <div class="not-found">
      <p class="eyebrow" lang="en">404 / NOT FOUND</p>
      <h1>이 주소에는 파일이 없습니다.</h1>
      <p>주소가 바뀌었거나 잘못 적힌 것일 수 있습니다. 찾던 자료는 제목이나 주소로 다시 찾을 수 있습니다.</p>
      <p class="actions">
        <a class="button" href="${BASE_PATH}?view=sources">출처 탐색에서 찾기</a>
        <a class="button button-quiet" href="${BASE_PATH}">연구 지도로 돌아가기</a>
      </p>
    </div>`,
});
