import path from 'node:path';
import { BASE_PATH, SITE } from './site.mjs';

const ATTRIBUTE = /<(?:a|img|link|script)\b[^>]*?\s(?:href|src)="([^"]*)"/g;
const OWN_IMAGE = /<meta property="og:image" content="([^"]*)"/g;

/** The published file an address on this site stands for, or null for another site. */
function target(address, from) {
  const url = new URL(address.replaceAll('&amp;', '&'), new URL(from, SITE));
  if (!url.href.startsWith(SITE)) return null;
  const file = decodeURIComponent(url.pathname.slice(BASE_PATH.length));
  return !file || file.endsWith('/') ? `${file}index.html` : file;
}

/** Stop a build that would publish a page with a dead link or a missing picture. */
export function assertLinks(files) {
  const missing = [];
  for (const [name, content] of files) {
    if (path.posix.extname(name) !== '.html') continue;
    for (const pattern of [ATTRIBUTE, OWN_IMAGE]) {
      for (const [, address] of content.matchAll(pattern)) {
        const file = target(address, name);
        if (file && !files.has(file)) missing.push(`${name} -> ${address}`);
      }
    }
  }
  if (missing.length) throw new Error(`Broken links in generated pages: ${missing.slice(0, 5).join(', ')} (${missing.length})`);
}
