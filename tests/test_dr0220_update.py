"""Verify the Decision Router v0.21.0 to v0.22.0 update, which adds no source and no citation."""

import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import validate_catalog
from update_dr0220_references import AFTER, BEFORE, PLUGIN, prepare


class DecisionRouterV0220Tests(unittest.TestCase):
    def test_snapshot_is_pinned_to_the_release_commit(self):
        catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        snap = catalog['snapshots'][PLUGIN]
        self.assertEqual((snap['version'], snap['commit']), AFTER)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{AFTER[1]}')
        counts = catalog['countsByPlugin'][PLUGIN]
        self.assertEqual((counts['total'], counts['citations']), (125, 214))

    def test_no_citation_keeps_the_old_pin_and_the_update_runs_once(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        rows = [row['url'] for s in registry['sources'] for u in s['uses'] if u['plugin'] == PLUGIN
                for row in u['evidence'] if not row.get('historical')]
        self.assertEqual(len(rows), 214)
        self.assertTrue(all(f'/blob/{AFTER[1]}/' in url and BEFORE[1] not in url for url in rows))
        with self.assertRaisesRegex(ValueError, 'Expected'):
            prepare(registry, lambda sha: self.fail('validate the prior snapshot first'))


if __name__ == '__main__':
    unittest.main()
