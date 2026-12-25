import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdir, readFile, symlink } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { SITE } from '../scripts/pages/site.mjs';
import { Site, png, webp } from './build-fixture.mjs';

const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const nextWebp = Buffer.concat([webp, Buffer.from([1])]);

test('raster URLs resolve to hashed public files with original binary bytes and manifest integrity', async t => {
  const site = await Site.create(t);
  const manifest = await site.build();
  const art = Site.asset(manifest, 'media/amem.webp');
  const pixel = Site.asset(manifest, 'media/pixel.png');
  assert.equal(art, `assets/media/amem.${sha256(webp).slice(0, 12)}.webp`);
  const built = await import(pathToFileURL(path.join(site.root, 'dist', Site.asset(manifest, 'src/app.mjs'))).href);
  assert.equal(fileURLToPath(built.art), path.join(site.root, 'dist', art));
  assert.equal(fileURLToPath(built.pixel), path.join(site.root, 'dist', pixel));
  assert.deepEqual(await site.published(art), webp);
  assert.deepEqual(await site.published(pixel), png);
  assert.deepEqual(manifest.files[art], { sha256: sha256(webp), bytes: webp.length });
  assert.deepEqual(manifest.files[pixel], { sha256: sha256(png), bytes: png.length });
});

test('a changed image gets a new address and leaves every other image where it was', async t => {
  const site = await Site.create(t);
  const first = await site.build();
  await site.write('media/amem.webp', nextWebp);
  const second = await site.build();
  assert.notEqual(first.buildId, second.buildId, 'an open tab must learn about a new image');
  assert.notEqual(Site.asset(first, 'media/amem.webp'), Site.asset(second, 'media/amem.webp'));
  for (const file of ['media/pixel.png', 'styles/page.css']) {
    assert.equal(Site.asset(first, file), Site.asset(second, file));
  }
  // The code names the image, so a cached script must not keep its address either.
  assert.notEqual(Site.asset(first, 'src/screens/art.mjs'), Site.asset(second, 'src/screens/art.mjs'));
});

test('code and catalog changes move no image', async t => {
  const site = await Site.create(t);
  const first = await site.build();
  await site.write('styles/main.css', 'body { margin: 1px; }\n');
  const second = await site.build();
  assert.notEqual(Site.asset(first, 'src/app.mjs'), Site.asset(second, 'src/app.mjs'), 'code files share one hash');
  assert.notEqual(first.buildId, second.buildId);
  await site.write('data/catalog.csv', 'id,title\nnew,row\n');
  const third = await site.build();
  assert.equal(Site.asset(second, 'src/app.mjs'), Site.asset(third, 'src/app.mjs'));
  assert.notEqual(second.buildId, third.buildId);
  for (const file of ['media/amem.webp', 'media/pixel.png']) {
    assert.equal(Site.asset(first, file), Site.asset(third, file));
  }
});

test('a picture that nothing shows is not published and is no reason to reload', async t => {
  const site = await Site.create(t);
  const before = await site.build();
  await site.write('media/cards/card-9-spare.webp', nextWebp);
  await site.write('media/large.webp', Buffer.alloc(2 * 1024 * 1024 + 1));
  const after = await site.build();
  assert.deepEqual(after.currentAssets, before.currentAssets);
  assert.equal(after.buildId, before.buildId);
  assert.deepEqual([...(await site.everything()).keys()].filter(file => /spare|large/.test(file)), []);
});

test('a picture that only index.html shows is published under the address in that page', async t => {
  const site = await Site.create(t);
  const page = await readFile(path.join(site.root, 'index.html'), 'utf8');
  await site.write('index.html', `${page}<meta property="og:image" content="${SITE}media/share.webp">
<img src="./media/logo.png" alt="">
`);
  await site.write('media/share.webp', nextWebp);
  await site.write('media/logo.png', Buffer.concat([png, Buffer.from([1])]));
  const manifest = await site.build();
  const html = await site.published('index.html', 'utf8');
  assert.ok(html.includes(`content="${SITE}${Site.asset(manifest, 'media/share.webp')}"`));
  assert.ok(html.includes(`src="./${Site.asset(manifest, 'media/logo.png')}"`));
});

test('a picture that the code shows but nobody made stops the build', async t => {
  const site = await Site.create(t);
  await site.write('src/screens/art.mjs', "export const art = new URL('../../media/nowhere.webp', import.meta.url).href;\n");
  await assert.rejects(site.build(), /Missing asset .*nowhere\.webp/);
});

test('a raster above the size bound is rejected before replacing the existing deployment', async t => {
  const site = await Site.create(t);
  const before = await site.build();
  await site.write('media/amem.webp', Buffer.alloc(2 * 1024 * 1024 + 1));
  await assert.rejects(site.build(), /Raster asset exceeds 2 MiB/);
  assert.equal(JSON.parse(await site.published('version.json', 'utf8')).buildId, before.buildId);
});

test('media directory symlinks cannot bring outside files into the public asset graph', async t => {
  const site = await Site.create(t);
  await mkdir(path.join(site.root, 'outside'));
  await site.write('outside/secret.webp', webp);
  const kind = process.platform === 'win32' ? 'junction' : 'dir';
  await symlink(path.join(site.root, 'outside'), path.join(site.root, 'media/external'), kind);
  await assert.rejects(site.build(), /Symbolic links are not allowed in media/);
});
