import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog

AV = 'agentic-vault'
AV_VERSION = 'v0.82.0'
AV_COMMIT = 'd4ad3ffb748b7a2ac57ffaef499eb232439141a5'
AV_COUNTS = (124, 77, 58, 6, 265, 569, 45)
NEW_SOURCES = {
    'url:https://modelcontextprotocol.io/specification/2025-11-25': (756, 'DUAL ERA DOORWAY', 'format'),
    'url:https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026':
        (757, 'QUARANTINED NOTE', 'article'),
    'github:ekzhu/datasketch': (758, 'BANDED SIGNATURES', 'project'),
    'arxiv:2605.08538': (759, 'DEDUP STACK', 'paper'),
    'arxiv:2612.15556': (760, 'MERGE BALANCE', 'paper'),
}


class AvV0820Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {
            a['sourceId']: a
            for a in json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']
        }

    def test_agentic_vault_v0820_pin_and_counts(self):
        snap = self.catalog['snapshots'][AV]
        if snap['version'] != AV_VERSION:
            self.skipTest('The v0.82.0 pin check applies when agentic-vault is pinned at v0.82.0.')
        self.assertEqual((snap['version'], snap['commit']), (AV_VERSION, AV_COMMIT))
        self.assertEqual(repository(AV), 'agentic-vault')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/agentic-vault/tree/{AV_COMMIT}')
        prefix = f'https://github.com/Technoetic/agentic-vault/blob/{AV_COMMIT}/'
        rows = 0
        historical = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != AV:
                    continue
                for row in use['evidence']:
                    rows += 1
                    if row.get('historical'):
                        historical += 1
                        continue
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        self.assertEqual(rows, self.catalog['countsByPlugin'][AV]['citations'])
        self.assertGreater(historical, 0)
        got = self.catalog['countsByPlugin'][AV]
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            AV_COUNTS,
        )

    def test_new_sources_evidence_and_cards(self):
        for sid, (index, label, kind) in NEW_SOURCES.items():
            source = self.sources[sid]
            self.assertEqual(source['kind'], kind)
            self.assertEqual([u['plugin'] for u in source['uses']], [AV])
            self.assertEqual(source['uses'][0]['role'], 'reference')
            self.assertGreaterEqual(len(source['uses'][0]['evidence']), 2)
            art = self.art[sid]
            self.assertEqual(art['index'], index)
            self.assertEqual(art['label'], label)
            self.assertEqual(art['generationMode'], 'procedural 3D')
            self.assertEqual(art['dimensions'], [960, 640])
            self.assertTrue((ROOT / art['output']).is_file())
            matches = find_matches(self.catalog, source['url'])
            self.assertEqual(matches['status'], 'known')
            self.assertEqual([m['id'] for m in matches['matches']], [sid])

    def test_graphiti_gains_bitemporal_citation_and_license_note(self):
        source = self.sources['github:getzep/graphiti']
        files = {row['file'] for u in source['uses'] if u['plugin'] == AV for row in u['evidence']}
        self.assertIn('docs/integrity-interop.md', files)
        self.assertIn('Apache-2.0', source['note'])


if __name__ == '__main__':
    unittest.main()
