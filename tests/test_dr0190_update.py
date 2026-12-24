"""Check direct evidence, distinct artwork and the FlashProve scope boundary."""

import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
from update_dr0190_references import ADDITIONS, PLUGIN, prepare
from update_dr0220_references import AFTER as CURRENT  # citations follow the newest sync


class DecisionRouterV0190Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['index']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']}

    def test_sources_resolve_and_uses_are_scoped(self):
        self.assertEqual(len(ADDITIONS), 5)
        self.assertEqual(CURRENT, (self.catalog['snapshots'][PLUGIN]['version'],
                                   self.catalog['snapshots'][PLUGIN]['commit']))
        for index, spec in zip((800, 797, 799, 801, 798), ADDITIONS):
            with self.subTest(index=index):
                record = self.art[index]
                source = self.sources[record['sourceId']]
                self.assertEqual(source['url'], spec['url'])
                self.assertEqual(source['kind'], ['project', 'article', 'project', 'paper', 'article'][index-797])
                self.assertEqual(find_matches(self.catalog, spec['url'])['status'], 'known')
                use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
                self.assertEqual(use['role'], 'background' if index == 798 else 'reference')
                evidence = use['evidence']
                self.assertEqual(len(evidence), 3)
                self.assertEqual({e['file'] for e in evidence}, {path for path, _ in spec['citations']})
                for row in evidence:
                    self.assertEqual(row['url'], f'https://github.com/Technoetic/{PLUGIN}/blob/{CURRENT[1]}/'
                                     f'{row["file"]}#L{row["line"]}')
                self.assertIn('v0.19.0', source['note'])
                self.assertEqual(record['generationReferenceUrls'], [source['url']])
                self.assertEqual(record['currentEvidenceUrls'],
                                 [row['url'] for u in source['uses'] for row in u['evidence']])
                if index < 800:
                    expected_plugins = {'epcis', PLUGIN} if index == 798 else {'epcis', PLUGIN, 'agentic-vault'}
                    if index in (797, 798):
                        expected_plugins.add('node-pg-defense')
                    expected_plugins.add('semantic-crosscheck')  # semantic v0.61.0 cites these sources
                    self.assertEqual({u['plugin'] for u in source['uses']}, expected_plugins)
                    self.assertIn('v0.10.0', source['note'])
                    self.assertIn('v0.19.0', source['note'])
                self.assertEqual(record['dimensions'], [960, 640])
                self.assertEqual(record['generationMode'], 'procedural 3D')
                self.assertEqual(hashlib.sha256((ROOT / record['output']).read_bytes()).hexdigest(), record['sha256'])
                self.assertEqual(sum(row['sha256'] == record['sha256'] for row in self.art.values()), 1)

    def test_migration_preserves_history_and_rejects_repeat(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        with self.assertRaisesRegex(ValueError, 'Expected'):
            prepare(registry, lambda sha: self.fail('validate prior snapshot first'))
        self.assertIn('arxiv:2612.17605', self.sources)
        self.assertIn('github:cloudspannerecosystem/spannercg', self.sources)
        self.assertIn('github:astra-project/astra-spec', self.sources)
        self.assertEqual(find_matches(self.catalog, 'https://arxiv.org/pdf/2612.17605')['status'], 'known')
        self.assertEqual(self.catalog['countsByPlugin'][PLUGIN]['citations'], 214)


if __name__ == '__main__':
    unittest.main()
