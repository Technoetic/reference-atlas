// Build dist/ from the repository: node scripts/build.mjs [--status status.json]
import { mkdir, readFile, rename, rm, rmdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { artworkIndex } from '../src/screens/artwork-index.mjs';
import { sourcePath } from '../src/core/slug.mjs';
import { footerLinks } from '../src/screens/util.mjs';
import { calculateBuildIdentity, sha256, unixText } from './build-identity.mjs';
import { collectAssets } from './pages/assets.mjs';
import { assertLinks } from './pages/audit.mjs';
import { dataIdentity, indexJSON } from './pages/data.mjs';
import { listPage } from './pages/list-page.mjs';
import { notFoundPage } from './pages/not-found.mjs';
import { MAX_ASSETS, retainPrevious } from './pages/retention.mjs';
import { SITE } from './pages/site.mjs';
import { sitemap } from './pages/sitemap.mjs';
import { sourcePage } from './pages/source-page.mjs';
import { readStatus } from './pages/status.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dist = path.join(root, 'dist');
const stages = path.join(root, '.build-temp');
const stage = path.join(stages, String(process.pid));

const read = file => readFile(path.join(root, file), 'utf8');

/** Published path of the picture made for one source. */
function artworkPath(id, names) {
  const address = Object.hasOwn(artworkIndex, id) ? artworkIndex[id].src : null;
  if (!address) return undefined;
  const file = path.relative(root, fileURLToPath(address)).replaceAll(path.sep, '/');
  if (!names.has(file)) throw new Error(`Missing artwork ${file} for ${id}`);
  return names.get(file);
}

function sourcePages(catalog, { names, stylesheet }) {
  const byID = new Map(catalog.sources.map(source => [source.id, source]));
  const pages = new Map();
  for (const source of catalog.sources) {
    const file = `${sourcePath(source.id)}index.html`;
    if (pages.has(file)) throw new Error(`Two sources share the address ${file}: ${source.id}`);
    pages.set(file, sourcePage(source, { catalog, byID, stylesheet, image: artworkPath(source.id, names) }));
  }
  pages.set('s/index.html', listPage(catalog.sources, stylesheet));
  return pages;
}

function entryPage(template, names, identities) {
  let html = template;
  for (const [placeholder, value] of Object.entries(identities)) {
    if (!html.includes(placeholder)) throw new Error(`index.html has no ${placeholder}`);
    html = html.replaceAll(placeholder, value);
  }
  for (const [file, name] of names) {
    for (const prefix of ['./', SITE]) html = html.replaceAll(`"${prefix}${file}"`, `"${prefix}${name}"`);
  }
  for (const [id, links] of Object.entries(footerLinks())) html = html.replace(new RegExp(`(?<=id="${id}"[^>]*>)(?=</)`), () => links);
  return html;
}

/** Static pages are never retained or fetched by hash, so one digest for all of them is enough. */
function pageDigest(pages) {
  const rows = [...pages].map(([file, html]) => `${file} ${sha256(html)}\n`).sort();
  return { count: rows.length, sha256: sha256(rows.join('')) };
}

function manifest({ buildId, current, retained, pages, files }) {
  const listed = [...files].filter(([file]) => !pages.has(file));
  return {
    schemaVersion: 1,
    buildId,
    currentAssets: [...current.keys()],
    retainedAssets: [...retained.keys()],
    pages: pageDigest(pages),
    files: Object.fromEntries(listed.map(([file, content]) =>
      [file, { sha256: sha256(content), bytes: Buffer.byteLength(content) }])),
  };
}

async function publish(files) {
  try {
    const folders = new Set([...files.keys()].map(file => path.dirname(path.join(stage, file))));
    for (const folder of folders) await mkdir(folder, { recursive: true });
    await Promise.all([...files].map(([file, content]) => writeFile(path.join(stage, file), content)));
    await rm(dist, { recursive: true, force: true });
    await rename(stage, dist);
  } finally {
    await rm(stage, { recursive: true, force: true });
    // Another build may still be using the parent folder.
    await rmdir(stages).catch(() => {});
  }
}

async function build({ statusFile, baseURL }) {
  const [template, catalogText, csv, assets, status] = await Promise.all([
    read('index.html').then(unixText), read('data/catalog.json'), read('data/catalog.csv'),
    collectAssets(root), readStatus(statusFile),
  ]);
  const { names, contents: current, stylesheet } = assets;
  if (!stylesheet) throw new Error('styles/page.css is missing');
  if (current.size > MAX_ASSETS) throw new Error(`More than ${MAX_ASSETS} assets: raise MAX_ASSETS in retention.mjs`);

  const catalog = JSON.parse(catalogText);
  const indexText = indexJSON(catalog);
  const dataId = dataIdentity(catalogText, indexText);
  const pages = sourcePages(catalog, assets);
  const site = new Map([
    ...pages,
    ['404.html', notFoundPage(stylesheet)],
    ['sitemap.xml', sitemap(['', '?view=about', '?view=sources', 's/',
      ...catalog.sources.map(source => sourcePath(source.id))], catalog.updatedAt)],
    ['data/catalog.json', catalogText],
    ['data/catalog.csv', csv],
    ['data/index.json', indexText],
  ]);
  // status.json stays out: a daily check of versions is no reason to reload an open tab.
  const buildId = calculateBuildIdentity(template,
    [...current, ...site].map(([file, content]) => [file, sha256(content)]));

  const files = new Map([
    ...current,
    ...site,
    ['index.html', entryPage(template, names, { __BUILD_ID__: buildId, __DATA_ID__: dataId })],
    ['version.json', `${JSON.stringify({ buildId, dataId })}\n`],
    ['.nojekyll', ''],
  ]);
  if (status.value) files.set('status.json', `${JSON.stringify(status.value)}\n`);
  assertLinks(files);

  const retained = await retainPrevious({ dist, buildId, current, baseURL });
  for (const [file, content] of retained) files.set(file, content);
  files.set('deployment-manifest.json',
    `${JSON.stringify(manifest({ buildId, current, retained, pages, files }), null, 2)}\n`);
  await publish(files);
  return {
    status: 'PASS', buildId, dataId, assets: current.size, retained: retained.size,
    pages: pages.size, files: files.size, releaseStatus: status.note,
  };
}

const { values } = parseArgs({ options: { status: { type: 'string' } } });
const report = await build({
  statusFile: values.status || process.env.STATUS_FILE,
  baseURL: process.env.RETAIN_BASE_URL,
});
console.log(JSON.stringify(report));
