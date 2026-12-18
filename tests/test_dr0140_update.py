import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog

PLUGIN = 'agentic-vault-decision-router'
COMMIT = '48bdf563a9daf8d378b1db44f8efa6fdf45f06c8'
COUNTS = (76, 24, 12, 2, 114, 183)

NEW = {
    'arxiv:2506.00911': 'docs/deviations.md',
    'arxiv:2511.07396': 'docs/deviations.md',
    'arxiv:2612.06553': 'docs/deviations.md',
    'arxiv:2601.07782': 'docs/deviations.md',
    'arxiv:2608.16654': 'docs/deviations.md',
}

EXISTING = {
    'url:https://bioq.bio/docs': 8,
}


class DecisionRouterV0140Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.snap = cls.catalog['snapshots'].get(PLUGIN)
        cls.sources = {s['id']: s for s in cls.catalog['sources']}

    def setUp(self):
        if not self.snap or self.snap['version'] != 'v0.14.0':
            self.skipTest('The v0.14.0 registration applies to the Decision Router v0.14.0 pin.')

    def test_snapshot_and_every_router_row_pin_the_v0140_commit(self):
        self.assertEqual(self.snap['commit'], COMMIT)
        self.assertEqual(self.snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{COMMIT}')
        prefix = f'https://github.com/Technoetic/{PLUGIN}/blob/{COMMIT}/'
        rows = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] == PLUGIN:
                    for row in use['evidence']:
                        rows += 1
                        self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        counts = self.catalog['countsByPlugin'][PLUGIN]
        self.assertEqual(rows, counts['citations'])
        self.assertEqual(
            (counts['paper'], counts['project'], counts['article'], counts['format'], counts['total'], counts['citations']),
            COUNTS,
        )

    def test_new_sources_have_one_router_use_and_unique_artwork(self):
        art = json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))
        by_sid = {a['sourceId']: a for a in art['assets']}
        for sid, document in NEW.items():
            with self.subTest(source=sid):
                source = self.sources[sid]
                self.assertEqual(source['kind'], 'paper')
                self.assertEqual([u['plugin'] for u in source['uses']], [PLUGIN])
                files = {row['file'] for row in source['uses'][0]['evidence']}
                self.assertEqual(files, {'docs/references.md', document})
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')
                self.assertIn(sid, by_sid)
                self.assertTrue((ROOT / by_sid[sid]['output']).is_file())

    def test_bioq_documentation_gains_the_v0140_tier_and_permutation_use(self):
        for sid, rows in EXISTING.items():
            with self.subTest(source=sid):
                uses = [u for u in self.sources[sid]['uses'] if u['plugin'] == PLUGIN]
                self.assertEqual(len(uses), 1)
                self.assertEqual(len(uses[0]['evidence']), rows)
                self.assertGreater(len(self.sources[sid]['uses']), 1)
                lines = {row['file']: row['line'] for row in uses[0]['evidence']}
                self.assertIn('docs/references.md', lines)
                self.assertIn('docs/deviations.md', lines)


if __name__ == '__main__':
    unittest.main()
