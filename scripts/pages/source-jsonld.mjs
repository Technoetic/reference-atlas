import { SITE, SITE_NAME } from './site.mjs';

const TYPES = {
  paper: 'ScholarlyArticle',
  project: 'SoftwareSourceCode',
  article: 'WebPage',
  format: 'TechArticle',
};

function work(source) {
  const { kind, title, url, year, yearBasis, firstAuthor, keys } = source;
  const result = { '@type': TYPES[kind] ?? 'CreativeWork', name: title, url, identifier: keys };
  if (year != null) result[yearBasis === 'created' ? 'dateCreated' : 'datePublished'] = String(year);
  if (firstAuthor) result.author = { '@type': 'Person', name: firstAuthor };
  if (kind === 'project') result.codeRepository = url;
  return result;
}

// The page is ours and the work is somebody else's, so the work is the subject, not the page itself.
export function structuredData(source, { address, image, updatedAt }) {
  const result = {
    '@context': 'https://schema.org',
    '@type': 'WebPage',
    name: source.title,
    description: source.summary,
    url: address,
    inLanguage: 'ko',
    isPartOf: { '@type': 'WebSite', name: SITE_NAME, url: SITE },
    mainEntity: work(source),
  };
  if (updatedAt) result.dateModified = updatedAt;
  if (image) result.primaryImageOfPage = { '@type': 'ImageObject', url: image, width: 960, height: 640 };
  return result;
}
