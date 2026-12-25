import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from catalog_rules import CatalogError, validate_catalog

TABLE = json.loads((ROOT / 'tests/fixtures/catalog-breaks.json').read_text(encoding='utf-8'))


def change(catalog, row):
    """One row is [what, path, value, path to drop...]; without a value the path itself is dropped."""
    _, path, *rest = row
    changed = copy.deepcopy(catalog)

    def at(steps):
        node = changed
        for step in steps[:-1]:
            node = node[step]
        return node

    if rest:
        node, last = at(path), path[-1]
        if isinstance(node, list) and last == len(node):
            node.append(rest[0])
        else:
            node[last] = rest[0]
    for dropped in rest[1:] if rest else [path]:
        del at(dropped)[dropped[-1]]
    return changed


class CatalogRules(unittest.TestCase):
    def test_complete_catalogue_and_every_optional_part_are_accepted(self):
        self.assertEqual(len(validate_catalog(copy.deepcopy(TABLE['valid']))['sources']), 2)
        for row in TABLE['fine']:
            with self.subTest(row[0]):
                validate_catalog(change(TABLE['valid'], row))

    def test_every_broken_catalogue_is_refused_and_says_where(self):
        self.assertGreater(len(TABLE['broken']), 80)
        for row in TABLE['broken']:
            with self.subTest(row[0]), self.assertRaisesRegex(CatalogError, '.+: .+'):
                validate_catalog(change(TABLE['valid'], row))

    def test_registry_and_public_catalogue_are_well_formed(self):
        for name in ('registry.source.json', 'catalog.json'):
            validate_catalog(json.loads((ROOT / 'data' / name).read_text(encoding='utf-8')))


if __name__ == '__main__':
    unittest.main()
