import { escapeHTML } from './html.mjs';
import { SITE } from './site.mjs';

export function sitemap(paths, updatedAt) {
  const date = /^\d{4}-\d{2}-\d{2}/.exec(updatedAt ?? '')?.[0];
  const lastmod = date ? `<lastmod>${date}</lastmod>` : '';
  const rows = paths.map(path => `  <url><loc>${escapeHTML(SITE + path)}</loc>${lastmod}</url>`);
  return `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${rows.join('\n')}
</urlset>
`;
}
