import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog

AV = 'agentic-vault'
AV_VERSION = 'v0.81.0'
AV_COMMIT = '1aed5e37a396ffd6a577cdad01d11fc8e70feb0b'
AV_COUNTS = (122, 76, 57, 5, 260, 556, 45)
NEW_SOURCE = 'github:pickle-com/credential-enclave'


class AvV0810Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {
            a['sourceId']: a
            for a in json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']
        }

    def test_agentic_vault_v0810_pin_and_counts(self):
        snap = self.catalog['snapshots'][AV]
        if snap['version'] != AV_VERSION:
            self.skipTest('The v0.81.0 pin check applies when agentic-vault is pinned at v0.81.0.')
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

    def test_credential_enclave_source_evidence_and_card_729(self):
        source = self.sources[NEW_SOURCE]
        self.assertEqual(source['kind'], 'project')
        self.assertEqual(source['year'], 2026)
        self.assertEqual([u['plugin'] for u in source['uses']], [AV])
        self.assertEqual(source['uses'][0]['role'], 'reference')
        files = {row['file'] for row in source['uses'][0]['evidence']}
        self.assertEqual(
            files,
            {
                'docs/releases/v0.81.0.md',
                'docs/verification/v0.81.0.md',
                'scripts/verify_boundary_inventory.py',
                'scripts/generate_protocol_vectors.py',
                'scripts/verify_contract_compat.py',
            },
        )
        art = self.art[NEW_SOURCE]
        self.assertEqual(art['index'], 729)
        self.assertEqual(art['label'], 'OFFLINE VERIFIER')
        self.assertEqual(art['generationMode'], 'procedural 3D')
        self.assertEqual(art['dimensions'], [960, 640])
        self.assertEqual(art['output'], 'media/cards/card-729-offline-verifier.webp')
        self.assertTrue((ROOT / art['output']).is_file())
        matches = find_matches(self.catalog, 'https://github.com/pickle-com/credential-enclave/#how-to-verify')
        self.assertEqual(matches['status'], 'known')
        self.assertEqual([m['id'] for m in matches['matches']], [NEW_SOURCE])


if __name__ == '__main__':
    unittest.main()
