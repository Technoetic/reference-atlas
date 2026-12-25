import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { validateCatalog } from '../src/core/validation.mjs';

const { valid, fine, broken } = JSON.parse(await readFile(new URL('fixtures/catalog-breaks.json', import.meta.url), 'utf8'));

// One row is [what, path, value, path to drop...]; without a value the path itself is dropped.
export function change(catalog, [, path, ...rest]) {
  const copy = structuredClone(catalog);
  const at = steps => steps.slice(0, -1).reduce((node, step) => node[step], copy);
  if (rest.length) at(path)[path.at(-1)] = rest[0];
  for (const dropped of rest.length ? rest.slice(1) : [path]) delete at(dropped)[dropped.at(-1)];
  return copy;
}

test('a complete catalogue and every optional part of it are accepted', () => {
  assert.equal(validateCatalog(structuredClone(valid)).sources.length, 2);
  for (const row of fine) assert.doesNotThrow(() => validateCatalog(change(valid, row)), row[0]);
});

test('every broken catalogue is refused with a message for readers and a cause for maintainers', () => {
  assert.ok(broken.length > 80);
  for (const row of broken) {
    assert.throws(() => validateCatalog(change(valid, row)),
      error => /출처 목록/.test(error.message) && typeof error.cause === 'string' && error.cause.includes(': '), row[0]);
  }
});

test('the published catalogue is well formed', async () => {
  validateCatalog(JSON.parse(await readFile(new URL('../data/catalog.json', import.meta.url), 'utf8')));
});
