import { lstat, readFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import { calculateBuildIdentity, contentHash, hashedName, unixText } from '../build-identity.mjs';
import { SITE } from './site.mjs';

export const MAX_ASSET_BYTES = 2 * 1024 * 1024;
const PAGE_STYLE = 'styles/page.css';

/** Every file below root/folder, as sorted paths relative to root with forward slashes. */
async function listFiles(root, folder) {
  let info;
  try {
    info = await lstat(path.join(root, folder));
  } catch (error) {
    if (error.code === 'ENOENT') return [];
    throw error;
  }
  if (info.isSymbolicLink()) throw new Error(`Symbolic links are not allowed in ${folder}`);
  const found = [];
  for (const entry of await readdir(path.join(root, folder), { withFileTypes: true })) {
    const name = `${folder}/${entry.name}`;
    if (entry.isSymbolicLink()) throw new Error(`Symbolic links are not allowed in ${folder}`);
    if (entry.isDirectory()) found.push(...await listFiles(root, name));
    else found.push(name);
  }
  return found.sort();
}

async function readImage(root, file) {
  const { size } = await lstat(path.join(root, file));
  if (size > MAX_ASSET_BYTES) throw new Error(`Raster asset exceeds 2 MiB: ${file}`);
  return readFile(path.join(root, file));
}

const REFERENCES = {
  '.mjs': [
    /(from\s+['"]|import\s*['"]|import\(\s*['"])(\.{1,2}\/[^'"]+)(['"])/g,
    /(new\s+URL\s*\(\s*['"])(\.{1,2}\/[^'"]+)(['"]\s*,\s*import\.meta\.url\s*\))/g,
  ],
  '.css': [/(@import\s+['"])(\.{1,2}\/[^'"]+)(['"])/g],
};

const resolve = (file, specifier) => path.posix.join(path.posix.dirname(file), specifier);

/** Repository files that one code file points at. */
const targets = (file, text) => REFERENCES[path.posix.extname(file)].flatMap(pattern =>
  [...text.matchAll(pattern)].map(([, , specifier]) => resolve(file, specifier)));

/** Pictures that the code or index.html shows. media/ may hold more: some records have a cover but no public card. */
async function shownImages(root, texts) {
  const page = await readFile(path.join(root, 'index.html'), 'utf8');
  const inCode = new Set([...texts].flatMap(([file, text]) => targets(file, text)));
  // The two forms of address that build.mjs rewrites in index.html.
  const inPage = file => ['./', SITE].some(prefix => page.includes(`"${prefix}${file}"`));
  const images = (await listFiles(root, 'media')).filter(file => /\.(webp|png)$/i.test(file));
  return images.filter(file => inCode.has(file) || inPage(file));
}

/** Point the imports of one code file at the published names. */
function rewrite(file, text, names) {
  const remap = specifier => {
    const target = resolve(file, specifier);
    if (!names.has(target)) throw new Error(`Missing asset ${specifier} imported by ${file}`);
    const relative = path.posix.relative(path.posix.dirname(names.get(file)), names.get(target));
    return relative.startsWith('.') ? relative : `./${relative}`;
  };
  let result = text;
  for (const pattern of REFERENCES[path.posix.extname(file)]) {
    result = result.replace(pattern, (_all, before, specifier, after) => before + remap(specifier) + after);
  }
  return result;
}

/** page.css stands alone, so a static page needs one request. Its colours still come from tokens.css. */
function inlineImports(file, texts) {
  return texts.get(file).replace(/^@import\s+['"]([^'"]+)['"];\n/gm, (_all, specifier) => {
    const target = resolve(file, specifier);
    if (!texts.has(target)) throw new Error(`Missing asset ${specifier} imported by ${file}`);
    return texts.get(target);
  });
}

/**
 * Read the code and images and give each its published name.
 *
 * An image is named after its own bytes, so its address survives every deployment
 * that leaves it alone. Code files import one another, so they share one hash of the
 * whole rewritten set, image names included.
 */
export async function collectAssets(root) {
  const code = [
    ...(await listFiles(root, 'src')).filter(file => file.endsWith('.mjs') && !file.endsWith('.test.mjs')),
    ...(await listFiles(root, 'styles')).filter(file => file.endsWith('.css')),
  ];
  const texts = new Map(await Promise.all(code.map(async file =>
    [file, unixText(await readFile(path.join(root, file), 'utf8'))])));
  const names = new Map();
  const contents = new Map();
  const publish = (file, bytes) => {
    names.set(file, `assets/${hashedName(file, contentHash(bytes))}`);
    contents.set(names.get(file), bytes);
  };

  const images = await shownImages(root, texts);
  for (const [index, bytes] of (await Promise.all(images.map(file => readImage(root, file)))).entries()) {
    publish(images[index], bytes);
  }
  if (texts.has(PAGE_STYLE)) {
    publish(PAGE_STYLE, inlineImports(PAGE_STYLE, texts));
    texts.delete(PAGE_STYLE);
  }

  const render = hash => {
    const published = new Map(names);
    for (const file of texts.keys()) published.set(file, `assets/${hashedName(file, hash)}`);
    return [...texts].map(([file, text]) => [file, published.get(file), rewrite(file, text, published)]);
  };
  // The names inside the files depend on the hash, so hash them once with a stand-in.
  const codeHash = calculateBuildIdentity('', render('0').map(([file, , text]) => [file, text])).slice(0, 12);
  for (const [file, name, text] of render(codeHash)) {
    names.set(file, name);
    contents.set(name, text);
  }
  return { names, contents, stylesheet: names.get(PAGE_STYLE) };
}
