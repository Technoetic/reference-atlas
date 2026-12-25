import { breakable, escapeHTML } from '../../src/screens/util.mjs';
import { FAVICON, SITE_NAME, THEME_COLOR } from './site.mjs';

export { breakable, escapeHTML };

// Escaping cannot make "javascript:" safe, so only web addresses pass.
export function webLink(url, text, attributes = '') {
  if (!/^https?:\/\//i.test(url)) throw new Error(`Not a web address: ${url}`);
  return `<a${attributes} href="${escapeHTML(url)}" target="_blank" rel="noopener noreferrer">${breakable(text)}<span class="sr-only"> (새 탭)</span></a>`;
}

// Screen readers switch voice for titles that hold no Korean at all.
export const langOf = text => (/[a-z]/i.test(text) && !/[^\u0000-\u024f\u2000-\u22ff]/.test(text) ? ' lang="en"' : '');

// A JSON-LD block ends at the first "</script", so no "<" may survive inside it.
export const jsonLD = value => JSON.stringify(value).replace(/[<>&\u2028\u2029]/g,
  character => `\\u${character.charCodeAt(0).toString(16).padStart(4, '0')}`);

const POLICY = "default-src 'none'; style-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'";

const meta = ([key, value]) => {
  const attribute = key.startsWith('og:') ? 'property' : 'name';
  return `  <meta ${attribute}="${key}" content="${escapeHTML(value)}">`;
};

/**
 * The shell of every page that works without JavaScript.
 * `home` is the address of the site root seen from that page.
 */
export function page({ title, metas = [], head = [], stylesheet, home, body }) {
  return `<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="${POLICY}">
  <meta name="theme-color" content="${THEME_COLOR}">
  <title>${escapeHTML(title)}</title>
${[...metas.map(meta), ...head.map(line => `  ${line}`)].join('\n')}
  <link rel="icon" type="image/svg+xml" href="${FAVICON}">
  <link rel="stylesheet" href="${home}${stylesheet}">
</head>
<body>
  <a class="skip-link" href="#main">본문으로 바로 가기</a>
  <header class="page-header">
    <a class="page-brand" href="${home}">${SITE_NAME}</a>
    <nav aria-label="주요 메뉴">
      <a href="${home}?view=atlas">연구 지도</a>
      <a href="${home}?view=sources">출처 탐색</a>
      <a href="${home}?view=about">안내</a>
    </nav>
  </header>
  <main id="main" tabindex="-1">
${body}
  </main>
</body>
</html>
`;
}
