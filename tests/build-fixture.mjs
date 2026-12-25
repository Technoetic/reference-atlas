// A small copy of the site that the real build script can publish.
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { cp, mkdir, mkdtemp, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const run = promisify(execFile);
const project = fileURLToPath(new URL('../', import.meta.url));
const PREFIX = 'reference-atlas-build-';

export const webp = Buffer.from([0x52, 0x49, 0x46, 0x46, 0xff, 0, 0x0d, 0x0a, 0x57, 0x45, 0x42, 0x50, 0x80, 0xfe]);
export const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=', 'base64');

const COMMIT = 'a'.repeat(40);
const evidence = (line, excerpt) => ({
  file: 'docs/references.md',
  line,
  url: `https://github.com/Technoetic/agentic-vault/blob/${COMMIT}/docs/references.md#L${line}`,
  excerpt,
});

const source = (id, title, url, extra = {}) => ({
  id, title, url,
  kind: 'paper', year: 2025, yearBasis: 'first-version', summary: '기억을 스스로 엮는 방법을 제안한 논문',
  keys: [id], aliases: [], tags: ['에이전트 기억·검색'], related: [],
  uses: [{
    plugin: 'agentic-vault', role: 'reference', status: 'applied', purpose: '연결 후보를 고르는 규칙에 썼습니다.',
    evidence: [evidence(1, '| [A-MEM](https://arxiv.org/abs/2502.12110) | **노트** 연결 |')],
  }],
  ...extra,
});

export const sampleCatalog = () => ({
  schemaVersion: 1,
  updatedAt: '2026-12-25T01:02:03+00:00',
  snapshots: {
    'agentic-vault': { version: 'v1.0.0', commit: COMMIT, url: `https://github.com/Technoetic/agentic-vault/tree/${COMMIT}` },
  },
  topics: [], tagAliases: {},
  cited: [{ keys: ['github:a/b'], title: 'Tool', reason: 'tool', see: null, uses: [{ plugin: 'agentic-vault', evidence: [] }] }],
  sources: [
    source('arxiv:2502.12110', 'A-MEM', 'https://arxiv.org/abs/2502.12110', { related: ['github:owner/tool'] }),
    source('github:owner/tool', '</script><img src=x onerror="alert(1)"> & friends', 'https://github.com/owner/tool?a=1&b=2', {
      kind: 'project', year: null, aliases: ['<b>other</b>'],
    }),
  ],
});

const INDEX = `<meta name="build-id" content="__BUILD_ID__">
<meta name="data-id" content="__DATA_ID__">
<link rel="stylesheet" href="./styles/main.css">
<ul id="footer-repositories" class="x"></ul><span class="x" id="footer-report"></span>
<script type="module" src="./src/app.mjs"></script>
`;

export class Site {
  static async create(t) {
    const root = await mkdtemp(path.join(tmpdir(), PREFIX));
    t.after(async () => {
      assert.ok(path.basename(root).startsWith(PREFIX));
      await rm(root, { recursive: true, force: true });
    });
    const site = new Site(root);
    for (const item of ['scripts/build.mjs', 'scripts/build-identity.mjs', 'scripts/pages', 'src/core', 'src/screens/util.mjs', 'styles/tokens.css', 'styles/page.css']) {
      await cp(path.join(project, item), path.join(root, item), { recursive: true });
    }
    await site.write('index.html', INDEX);
    await site.write('src/app.mjs', "export { art, pixel } from './screens/art.mjs';\n");
    await site.write('src/screens/art.mjs', `export const art = new URL('../../media/amem.webp', import.meta.url).href;
export const pixel = new URL( '../../media/pixel.png', import.meta.url ).href;
`);
    await site.write('src/screens/artwork-index.mjs', `export const artworkIndex = {
  'arxiv:2502.12110': { src: new URL('../../media/amem.webp', import.meta.url).href },
};
`);
    await site.write('styles/main.css', "@import './tokens.css';\nbody { margin: 0; }\n");
    await site.writeCatalog(sampleCatalog());
    await site.write('data/catalog.csv', 'id,title\n');
    await site.write('media/amem.webp', webp);
    await site.write('media/pixel.png', png);
    return site;
  }

  constructor(root) {
    this.root = root;
  }

  async write(file, content) {
    const target = path.join(this.root, file);
    await mkdir(path.dirname(target), { recursive: true });
    await writeFile(target, content);
  }

  writeCatalog(catalog) {
    return this.write('data/catalog.json', `${JSON.stringify(catalog, null, 2)}\n`);
  }

  /** Bytes of one published file, or text when an encoding is given. */
  published(file, encoding) {
    return readFile(path.join(this.root, 'dist', file), encoding);
  }

  async build(...options) {
    const env = { ...process.env };
    delete env.RETAIN_BASE_URL;
    delete env.STATUS_FILE;
    await run(process.execPath, [path.join(this.root, 'scripts/build.mjs'), ...options], { cwd: this.root, env });
    return JSON.parse(await this.published('deployment-manifest.json', 'utf8'));
  }

  /** Published path of the asset made from one repository file. */
  static asset(manifest, file) {
    const extension = path.posix.extname(file);
    const start = `assets/${file.slice(0, -extension.length)}.`;
    const found = manifest.currentAssets.filter(name => name.startsWith(start) && name.endsWith(extension));
    assert.equal(found.length, 1, `one published name for ${file}`);
    return found[0];
  }

  async everything() {
    const dist = path.join(this.root, 'dist');
    const entries = await readdir(dist, { recursive: true, withFileTypes: true });
    const files = entries.filter(entry => entry.isFile()).map(entry => path.join(entry.parentPath, entry.name)).sort();
    return new Map(await Promise.all(files.map(async file =>
      [path.relative(dist, file).replaceAll(path.sep, '/'), await readFile(file, 'latin1')])));
  }
}
