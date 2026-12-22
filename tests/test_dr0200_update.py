"""Verify the Decision Router v0.19.0 to v0.20.0 update and card #805."""

import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
from update_dr0200_references import ADDITION, BEFORE, PLUGIN, prepare
from update_dr0210_references import AFTER as CURRENT  # citations follow the newest sync

SOURCE = 'github:pytorch/executorch'


class DecisionRouterV0200Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.source = {s['id']: s for s in cls.catalog['sources']}[SOURCE]
        cls.art = json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']

    def test_snapshot_is_pinned_to_the_release_commit(self):
        snap = self.catalog['snapshots'][PLUGIN]
        self.assertEqual((snap['version'], snap['commit']), CURRENT)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{CURRENT[1]}')
        self.assertEqual(self.catalog['countsByPlugin'][PLUGIN]['citations'], 214)

    def test_the_source_has_scoped_evidence(self):
        self.assertEqual((self.source['kind'], self.source['url']), ('project', ADDITION['url']))
        pinned = ADDITION['url'] + '/blob/3c0b0e2a0cee5d5915c3f3c3ab3261b74d01d574/examples/llm_server/python/serving_chat.py'
        for url in (ADDITION['url'], pinned):
            self.assertEqual(find_matches(self.catalog, url)['status'], 'known')
        use, = self.source['uses']
        self.assertEqual((use['plugin'], use['role']), (PLUGIN, 'reference'))
        self.assertEqual([e['file'] for e in use['evidence']][:4], [path for path, _ in ADDITION['citations']])
        for row in use['evidence']:
            self.assertEqual(row['url'], f'https://github.com/Technoetic/{PLUGIN}/blob/{CURRENT[1]}/'
                                         f'{row["file"]}#L{row["line"]}')
        self.assertIn('does not reject', self.source['note'])

    def test_the_card_belongs_to_this_source_only(self):
        card, = [a for a in self.art if a['sourceId'] == SOURCE]
        self.assertEqual((card['index'], card['label'], card['output']),
                         (805, 'ODD KEY', 'media/cards/card-805-odd-key.webp'))
        self.assertEqual((card['dimensions'], card['generationMode']), ([960, 640], 'procedural 3D'))
        self.assertEqual(card['generationReferenceUrls'], [ADDITION['url']])
        self.assertEqual(card['currentEvidenceUrls'], [r['url'] for r in self.source['uses'][0]['evidence']])
        self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(), card['sha256'])
        self.assertEqual(sum(a['sha256'] == card['sha256'] for a in self.art), 1)

    def test_no_citation_keeps_the_old_pin_and_the_update_runs_once(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        rows = [row['url'] for s in registry['sources'] for u in s['uses'] if u['plugin'] == PLUGIN
                for row in u['evidence'] if not row.get('historical')]
        self.assertTrue(rows)
        self.assertTrue(all(BEFORE[1] not in url for url in rows))
        with self.assertRaisesRegex(ValueError, 'Expected'):
            prepare(registry, lambda sha: self.fail('validate the prior snapshot first'))


if __name__ == '__main__':
    unittest.main()
