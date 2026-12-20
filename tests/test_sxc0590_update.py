import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

from reference_identity import find_matches, validate_catalog

PLUGIN = 'semantic-crosscheck'
COMMIT = 'cc780c0711934497e7e30b37fd38f5572a79020e'
IDS = ['github:blackcat-informatics/purrdf', 'url:http://w3id.org/rml']
REUSED = [
    'github:w3c/data-shapes', 'github:morph-kgc/morph-kgc',
    'github:datacontract/datacontract-cli', 'github:pgvector/pgvector',
]


class SxcV0590Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']}

    def test_release_and_counts(self):
        snap = self.catalog['snapshots'][PLUGIN]
        if snap['version'] != 'v0.59.0':
            self.skipTest('This count and commit apply to the v0.59.0 snapshot.')
        self.assertEqual(snap['commit'], COMMIT)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{COMMIT}')
        counts = self.catalog['countsByPlugin'][PLUGIN]
        self.assertEqual((counts['paper'], counts['project'], counts['article'], counts['format'],
                          counts['total'], counts['citations'], counts['shared']),
                         (65, 65, 41, 15, 186, 360, 45))  # EPCIS now also cites arXiv:1609.03065.
        for s in self.sources.values():
            for use in s['uses']:
                if use['plugin'] == PLUGIN:
                    for row in use['evidence']:
                        self.assertEqual(row['url'], f'https://github.com/Technoetic/{PLUGIN}/blob/'
                                         f"{COMMIT}/{row['file']}#L{row['line']}")

    def test_six_citations_are_present(self):
        for sid in IDS + REUSED:
            source = self.sources[sid]
            use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
            rows = [e for e in use['evidence'] if e['file'] == 'docs/references.md']
            self.assertTrue(rows, sid)
            if sid in IDS:
                self.assertEqual(len(use['evidence']), 1, sid)
        self.assertIn('v0.59.0', self.sources[IDS[0]]['note'])
        self.assertIn('Final Community', self.sources[IDS[1]]['note'])

    def test_identifiers_and_aliases(self):
        for sid in IDS:
            source = self.sources[sid]
            for value in [source['url'], *source['keys']]:
                match = find_matches(self.catalog, value)
                self.assertEqual(match['status'], 'known', value)
                self.assertEqual([x['id'] for x in match['matches']], [sid], value)

    def test_per_source_artwork_matches_its_evidence_and_bytes(self):
        for edition, sid in enumerate(IDS, 764):
            card = self.art[sid]
            self.assertEqual((card['index'], card['generationMode'], card['dimensions']),
                             (edition, 'procedural 3D', [960, 640]))
            self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(), card['sha256'])
            self.assertEqual(card['currentEvidenceUrls'],
                             [e['url'] for u in self.sources[sid]['uses'] for e in u['evidence']])
