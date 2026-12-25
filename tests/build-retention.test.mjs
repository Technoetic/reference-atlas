import test from 'node:test';
import assert from 'node:assert/strict';
import { sha256 } from '../scripts/build-identity.mjs';
import { MAX_ASSETS, retainPrevious } from '../scripts/pages/retention.mjs';
import { SITE } from '../scripts/pages/site.mjs';
import { Site, webp } from './build-fixture.mjs';

test('exactly one earlier asset set survives, also when the same build is published again', async t => {
  const site = await Site.create(t);
  const first = await site.build();
  const app = Site.asset(first, 'src/app.mjs');
  await site.write('src/app.mjs', 'export const version = 2;\n');
  const second = await site.build();
  assert.ok(second.retainedAssets.includes(app));
  assert.ok(!second.retainedAssets.includes(Site.asset(first, 'media/amem.webp')), 'an unchanged image is current, not retained');
  const repeated = await site.build();
  assert.equal(repeated.buildId, second.buildId);
  assert.deepEqual(repeated.retainedAssets, second.retainedAssets);
  await site.published(app);
  await site.write('src/app.mjs', 'export const version = 3;\n');
  const third = await site.build();
  assert.ok(third.retainedAssets.includes(Site.asset(second, 'src/app.mjs')));
  await assert.rejects(site.published(app), { code: 'ENOENT' });
});

test('the last deployment under the old names stays whole when the new names first go out', async t => {
  const site = await Site.create(t);
  const names = Array.from({ length: 900 }, (_, index) => `assets/media/cards/card-${index}.a14ce2805e327b6a.webp`);
  const image = index => Buffer.concat([webp, Buffer.from(String(index))]);
  const files = {};
  for (const [index, name] of names.entries()) {
    await site.write(`dist/${name}`, image(index));
    files[name] = { sha256: sha256(image(index)), bytes: image(index).length };
  }
  await site.write('dist/deployment-manifest.json', JSON.stringify({
    schemaVersion: 1, buildId: 'a14ce2805e327b6a', currentAssets: names, retainedAssets: [], files,
  }));
  const manifest = await site.build();
  assert.deepEqual(manifest.retainedAssets, names);
  assert.deepEqual(await site.published(names[899]), image(899));
});

const old = Buffer.from('old code');
const manifestFor = rows => ({
  buildId: 'old', retainedAssets: [], currentAssets: Object.keys(rows),
  files: Object.fromEntries(Object.entries(rows).map(([name, bytes]) => [name, { sha256: sha256(bytes), bytes: bytes.length }])),
});

/** Run the retention step against a pretend published site and list what it asked for. */
async function retainFrom(t, manifest, answers = {}, baseURL = SITE) {
  const asked = [];
  t.mock.method(globalThis, 'fetch', async url => {
    const name = String(url).slice(SITE.length).split('?')[0];
    asked.push(name);
    if (name === 'deployment-manifest.json') return manifest ? Response.json(manifest) : new Response('', { status: 404 });
    return Object.hasOwn(answers, name) ? new Response(answers[name]) : new Response('', { status: 404 });
  });
  const current = new Map([['assets/media/a.222.webp', webp]]);
  const retained = await retainPrevious({ dist: 'unused', buildId: 'new', current, baseURL });
  return { asked, retained };
}

test('an image that only changed its name is not downloaded again', async t => {
  const manifest = manifestFor({ 'assets/media/a.111.webp': webp, 'assets/src/app.111.mjs': old });
  const { asked, retained } = await retainFrom(t, manifest, { 'assets/src/app.111.mjs': old });
  assert.deepEqual(asked, ['deployment-manifest.json', 'assets/src/app.111.mjs']);
  assert.deepEqual(retained.get('assets/media/a.111.webp'), webp);
  assert.deepEqual(retained.get('assets/src/app.111.mjs'), old);
});

test('a first deployment has nothing to retain', async t => {
  const { retained } = await retainFrom(t, null);
  assert.equal(retained.size, 0);
});

test('tampered, missing, misplaced or excessive assets stop the build', async t => {
  const name = 'assets/src/app.111.mjs';
  await assert.rejects(retainFrom(t, manifestFor({ [name]: old }), { [name]: 'changed' }), /integrity mismatch/);
  await assert.rejects(retainFrom(t, manifestFor({ [name]: old })), /Missing previous asset \(404\)/);
  await assert.rejects(retainFrom(t, manifestFor({ 'assets/../index.html': old })), /Invalid retained path/);
  await assert.rejects(retainFrom(t, { ...manifestFor({ [name]: old }), currentAssets: Array(MAX_ASSETS + 1).fill(name) }), /Invalid retention manifest/);
  await assert.rejects(retainFrom(t, null, {}, 'https://example.com/reference-atlas/'), /Untrusted retention origin/);
});
