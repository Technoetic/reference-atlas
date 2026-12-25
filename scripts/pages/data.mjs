import { contentHash } from '../build-identity.mjs';

// Quotations are most of the catalog's size and no list shows them,
// so the app reads this smaller file first and the full catalog on demand.
export function indexJSON(catalog) {
  const withoutQuotations = ({ evidence, ...use }) => ({ ...use, count: evidence.length });
  const sources = catalog.sources.map(source => ({ ...source, uses: source.uses.map(withoutQuotations) }));
  return JSON.stringify({ ...catalog, sources });
}

export const dataIdentity = (catalogText, indexText) => contentHash(`${catalogText}\n${indexText}`);
