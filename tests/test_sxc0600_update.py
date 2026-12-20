import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

from reference_identity import find_matches, validate_catalog

PLUGIN = 'semantic-crosscheck'
COMMIT = 'cb989c149eb5e047b9abf550935b8da145e8898e'
IDS = [
    'arxiv:2608.25185',
    'arxiv:2506.02617',
    'arxiv:2502.20812',
    'arxiv:2402.14480',
    'github:security-pride/vdbfuzz',
    'github:rivestack/pgvector-bench',
    'arxiv:2601.11415',
    'arxiv:2611.05251',
]
REUSED = [
    'url:https://astroq.ai3discovery.com/docs',
    'url:https://bioq.bio/docs',
]


class SxcV0600Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']}

    def test_release_and_counts(self):
        snap = self.catalog['snapshots'][PLUGIN]
        if snap['version'] != 'v0.60.0':
            self.skipTest('This count and commit apply to the v0.60.0 snapshot.')
        self.assertEqual(snap['commit'], COMMIT)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{COMMIT}')
        counts = self.catalog['countsByPlugin'][PLUGIN]
        self.assertEqual((counts['paper'], counts['project'], counts['article'], counts['format'],
                          counts['total'], counts['citations'], counts['shared']),
                         (71, 67, 41, 15, 194, 370, 45))
        for s in self.sources.values():
            for use in s['uses']:
                if use['plugin'] == PLUGIN:
                    for row in use['evidence']:
                        self.assertEqual(row['url'], f'https://github.com/Technoetic/{PLUGIN}/blob/'
                                         f"{COMMIT}/{row['file']}#L{row['line']}")

    def test_ten_citations_are_present(self):
        for sid in IDS + REUSED:
            source = self.sources[sid]
            use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
            rows = [e for e in use['evidence'] if e['file'] == 'docs/references.md']
            self.assertTrue(rows, sid)
            if sid in IDS:
                self.assertEqual(len(use['evidence']), 1, sid)
            self.assertIn('v0.60.0', source['note'], sid)

    def test_identifiers_and_aliases(self):
        for sid in IDS:
            source = self.sources[sid]
            for value in [source['url'], *source['keys']]:
                match = find_matches(self.catalog, value)
                self.assertEqual(match['status'], 'known', value)
                self.assertEqual([x['id'] for x in match['matches']], [sid], value)

    def test_per_source_artwork_matches_its_evidence_and_bytes(self):
        for edition, sid in enumerate(IDS, 789):
            card = self.art[sid]
            self.assertEqual((card['index'], card['generationMode'], card['dimensions']),
                             (edition, 'procedural 3D', [960, 640]))
            self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(), card['sha256'])
            self.assertEqual(card['currentEvidenceUrls'],
                             [e['url'] for u in self.sources[sid]['uses'] for e in u['evidence']])


if __name__ == '__main__':
    unittest.main()
