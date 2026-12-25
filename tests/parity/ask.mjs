// Reads {catalog, inputs} from a file and prints what the web app answers, for tests/test_lookup.py.
import { readFile } from 'node:fs/promises';
import { canonicalKey, editionKey, foldKey, nameKey } from '../../src/core/identity.mjs';
import { findMatches, isIdentifier } from '../../src/core/lookup.mjs';
import { sourceSlug } from '../../src/core/slug.mjs';

const { catalog, inputs } = JSON.parse(await readFile(process.argv[2], 'utf8'));
const parsed = typeof catalog === 'string' ? JSON.parse(await readFile(catalog, 'utf8')) : catalog;
const rows = inputs.map(input => {
  const found = canonicalKey(input);
  const { status, key, basis, matches, matchCount, cited } = findMatches(parsed, input);
  return {
    canonical: found, name: nameKey(input), identifier: isIdentifier(input), slug: sourceSlug(input),
    folded: found && foldKey(found.key), edition: found && editionKey(foldKey(found.key)),
    answer: { status, key, basis, matchCount, matches: matches.map(source => source.id), cited: cited.map(row => row.keys[0]) },
  };
});
process.stdout.write(JSON.stringify(rows));
