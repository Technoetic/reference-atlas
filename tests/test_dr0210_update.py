"""Verify the Decision Router v0.20.0 to v0.21.0 update, which adds no source."""

import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import validate_catalog
from update_dr0200_references import ADDITION
from update_dr0210_references import BEFORE, CITATIONS, NOTE, PLUGIN, SOURCE, prepare
from update_dr0220_references import AFTER as CURRENT  # citations follow the newest sync


class DecisionRouterV0210Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.source = {s['id']: s for s in cls.catalog['sources']}[SOURCE]

    def test_snapshot_is_pinned_to_the_release_commit(self):
        snap = self.catalog['snapshots'][PLUGIN]
        self.assertEqual((snap['version'], snap['commit']), CURRENT)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{CURRENT[1]}')
        counts = self.catalog['countsByPlugin'][PLUGIN]
        self.assertEqual((counts['total'], counts['citations']), (125, 214))

    def test_the_extended_source_cites_both_new_functions(self):
        use, = self.source['uses']
        self.assertEqual([e['file'] for e in use['evidence']],
                         [path for path, _ in [*ADDITION['citations'], *CITATIONS]])
        for row, (path, anchor) in zip(use['evidence'][-2:], CITATIONS):
            self.assertEqual(row['url'], f'https://github.com/Technoetic/{PLUGIN}/blob/{CURRENT[1]}/{path}#L{row["line"]}')
            self.assertIn(anchor, row['excerpt'])
        self.assertEqual(self.source['note'], ADDITION['note'] + NOTE)
        art, = [a for a in json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']
                if a['sourceId'] == SOURCE]
        self.assertEqual(art['currentEvidenceUrls'], [e['url'] for e in use['evidence']])

    def test_no_citation_keeps_the_old_pin_and_the_update_runs_once(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        rows = [row['url'] for s in registry['sources'] for u in s['uses'] if u['plugin'] == PLUGIN
                for row in u['evidence'] if not row.get('historical')]
        self.assertEqual(len(rows), 214)
        self.assertTrue(all(f'/blob/{CURRENT[1]}/' in url and BEFORE[1] not in url for url in rows))
        with self.assertRaisesRegex(ValueError, 'Expected'):
            prepare(registry, lambda sha: self.fail('validate the prior snapshot first'))


if __name__ == '__main__':
    unittest.main()
