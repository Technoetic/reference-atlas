import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

from reference_identity import find_matches, validate_catalog

PLUGIN = 'semantic-crosscheck'
COMMIT = 'c3d77caba203f1617a5a82473f21b8490847a52a'
IDS = [
    'arxiv:2412.09721', 'arxiv:1502.00996', 'arxiv:2612.02792',
    'arxiv:2609.08695', 'arxiv:1609.03065', 'arxiv:2206.15447',
    'github:lsst/felis', 'github:lsst/faro', 'github:pandas-dev/pandas',
    'github:argoproj/argo-rollouts',
]
REUSED = [
    'url:https://bioq.bio/docs', 'url:https://astroq.ai3discovery.com/docs',
    'github:bitol-io/open-data-contract-standard', 'github:datacontract/datacontract-cli',
    'github:morph-kgc/morph-kgc', 'github:oxigraph/oxigraph',
]


class SxcV0570Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']}

    def test_release_and_counts(self):
        snap = self.catalog['snapshots'][PLUGIN]
        if snap['version'] != 'v0.57.0':
            self.skipTest('This count and commit apply to the v0.57.0 snapshot.')
        self.assertEqual(snap['commit'], COMMIT)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{COMMIT}')
        counts = self.catalog['countsByPlugin'][PLUGIN]
        self.assertEqual((counts['paper'], counts['project'], counts['article'], counts['format'],
                          counts['total'], counts['citations'], counts['shared']),
                         (65, 63, 41, 14, 183, 354, 43))
        for s in self.sources.values():
            for use in s['uses']:
                if use['plugin'] == PLUGIN:
                    for row in use['evidence']:
                        self.assertEqual(row['url'], f'https://github.com/Technoetic/{PLUGIN}/blob/'
                                         f"{COMMIT}/{row['file']}#L{row['line']}")

    def test_sixteen_distinct_citations_are_present(self):
        locations = set()
        for sid in IDS + REUSED:
            source = self.sources[sid]
            self.assertIn('v0.57.0', source['note'])
            use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
            rows = [e for e in use['evidence'] if e['file'] == 'docs/references.md']
            self.assertTrue(rows)
            if self.catalog['snapshots'][PLUGIN]['version'] == 'v0.57.0':
                if sid in IDS:
                    self.assertEqual(len(use['evidence']), 1)
                else:
                    self.assertGreater(len(use['evidence']), 1)
                locations.add(max(e['line'] for e in rows))
        if locations:
            self.assertEqual(len(locations), 16)

    def test_identifiers_and_aliases(self):
        for sid in IDS:
            source = self.sources[sid]
            self.assertEqual(source['kind'], 'paper' if sid.startswith('arxiv:') else 'project')
            for value in [source['url'], *source['keys']]:
                match = find_matches(self.catalog, value)
                self.assertEqual(match['status'], 'known', value)
                self.assertEqual([x['id'] for x in match['matches']], [sid], value)
        for doi, number in [('10.1016/j.ascom.2015.01.009', '1502.00996'),
                            ('10.3847/0004-6256/152/4/86', '1609.03065'),
                            ('10.1117/12.2628887', '2206.15447')]:
            self.assertEqual(find_matches(self.catalog, 'https://doi.org/' + doi)['matches'][0]['id'],
                             'arxiv:' + number)

    def test_per_source_artwork_matches_its_evidence_and_bytes(self):
        for edition, sid in enumerate(IDS, 746):
            card = self.art[sid]
            self.assertEqual((card['index'], card['generationMode'], card['dimensions']),
                             (edition, 'procedural 3D', [960, 640]))
            self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(), card['sha256'])
            self.assertEqual(card['currentEvidenceUrls'],
                             [e['url'] for u in self.sources[sid]['uses'] for e in u['evidence']])
        for field in ('output', 'sha256', 'factualConcept', 'label'):
            self.assertEqual(len({self.art[sid][field] for sid in IDS}), len(IDS))
