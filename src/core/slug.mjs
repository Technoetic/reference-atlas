// The address of a source's own page: arxiv:2502.12110 -> s/arxiv-2502.12110/
const LIMIT = 90;

function checksum(text) {
  let hash = 0x811c9dc5;
  for (const byte of new TextEncoder().encode(text)) hash = Math.imul(hash ^ byte, 0x01000193) >>> 0;
  return hash.toString(36).padStart(7, '0');
}

export function sourceSlug(id) {
  const name = id.normalize('NFKC').toLowerCase();
  const text = name.replace(/^url:https?:\/\/(www\.)?/, '')
    .replace(/[^a-z0-9._]+/g, '-')
    .replace(/\.{2,}/g, '.')
    .replace(/^[-.]+|[-.]+$/g, '');
  // Long names and names that lose letters get a checksum, so two sources do not share a page.
  return text.length > LIMIT || !text || /[^\x00-\x7f]/.test(name) ? `${text.slice(0, LIMIT - 8).replace(/[-.]+$/, '')}-${checksum(id)}` : text;
}

export const sourcePath = id => `s/${sourceSlug(id)}/`;
