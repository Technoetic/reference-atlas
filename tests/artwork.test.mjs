import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import { artworkCover, sourceArtwork } from '../src/screens/art.mjs';
import { artworkIndex } from '../src/screens/artwork-index.mjs';

const project = new URL('../', import.meta.url);
const readJSON = async file => JSON.parse(await readFile(new URL(file, project), 'utf8'));
const { covers } = await readJSON('docs/artwork.json');
const cards = new Set((await readJSON('data/catalog.json')).sources.map(source => source.id));
const files = new Set(await readdir(new URL('media/cards/', project)));

test('the index gives every card the file and caption recorded for its own source', () => {
  const shown = covers.filter(cover => cards.has(cover.source));
  assert.deepEqual(Object.keys(artworkIndex), shown.map(cover => cover.source));
  for (const { source, file, caption } of shown) {
    const { src, label, word } = sourceArtwork({ id: source });
    assert.deepEqual({ src, label, word }, { src: new URL(file, project).href, label: caption, word: caption });
    assert.ok(files.has(file.replace('media/cards/', '')), file);
  }
  assert.equal(new Set(Object.values(artworkIndex).map(art => art.src)).size, shown.length, 'no two cards share a picture');
});

test('a card and its detail show that picture and caption', () => {
  const { source, file, caption } = covers.find(cover => cover.source === 'arxiv:2502.12110');
  for (const [detail, frame] of [[false, 'source-art'], [true, 'detail-art']]) {
    const html = artworkCover({ id: source }, { detail });
    assert.ok(html.startsWith(`<span class="${frame} `), html);
    assert.ok(html.includes(`<img data-source-artwork src="${new URL(file, project).href}"`), html);
    assert.ok(html.includes(`<span class="art-topic">${caption}</span>`), html);
    assert.doesNotMatch(html, /is-art-fallback/);
  }
});

test('a source without a picture gets a text cover, never the picture of another source', () => {
  for (const id of ['arxiv:0000.00000', 'constructor']) {
    assert.equal(sourceArtwork({ id }).src, null);
    const html = artworkCover({ id });
    assert.doesNotMatch(html, /<img/);
    assert.match(html, /is-art-fallback/);
  }
});
