"""Verify the Agentic Vault v0.84.0 to v0.85.0 update, shared use and Cards #819-#820."""

import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import canonical_key, find_matches, repository, validate_catalog
from update_av0850_references import ADDITIONS, AFTER, BEFORE, PLUGIN, SHARED_EXPECTED_PRIOR, prepare

AV_COUNTS = (126, 82, 62, 6, 276, 601, 54)
EXPECTED_PLUGINS = {
    'url:https://www.anthropic.com/research/contextual-retrieval': [PLUGIN],
    'github:bsafdi/axionmultiphysics': ['epcis', 'semantic-crosscheck', PLUGIN],
}
CARD_INDEX = {
    'url:https://www.anthropic.com/research/contextual-retrieval': (
        819, 'HEADING CONTEXT', 'media/cards/card-819-heading-context.webp',
    ),
    'github:bsafdi/axionmultiphysics': (
        820, 'PROVENANCE TAGS', 'media/cards/card-820-provenance-tags.webp',
    ),
}


class AgenticVaultV0850Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['index']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']}

    def test_snapshot_pin_and_plugin_counts(self):
        snap = self.catalog['snapshots'][PLUGIN]
        if snap['version'] != AFTER[0]:
            self.skipTest('The v0.85.0 pin check applies when agentic-vault is pinned at v0.85.0.')
        self.assertEqual((snap['version'], snap['commit']), AFTER)
        self.assertEqual(repository(PLUGIN), 'agentic-vault')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/agentic-vault/tree/{AFTER[1]}')
        prefix = f'https://github.com/Technoetic/agentic-vault/blob/{AFTER[1]}/'
        rows = historical = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != PLUGIN:
                    continue
                for row in use['evidence']:
                    rows += 1
                    if row.get('historical'):
                        historical += 1
                        continue
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        got = self.catalog['countsByPlugin'][PLUGIN]
        self.assertEqual(rows, got['citations'])
        self.assertGreater(historical, 0)
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            AV_COUNTS,
        )

    def test_added_and_shared_sources_have_verified_evidence_keys_and_artwork(self):
        self.assertEqual(len(ADDITIONS), 2)
        active_sha = self.catalog['snapshots'][PLUGIN]['commit']
        for spec in ADDITIONS:
            sid = canonical_key(spec['url'])['key']
            index, label, output_rel = CARD_INDEX[sid]
            with self.subTest(sid=sid, index=index):
                source = self.sources[sid]
                self.assertEqual(source['kind'], spec['kind'])
                self.assertEqual(find_matches(self.catalog, spec['url'])['status'], 'known')
                self.assertEqual([u['plugin'] for u in source['uses']], EXPECTED_PLUGINS[sid])
                use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
                self.assertEqual(use['role'], spec['role'])
                self.assertEqual(len(use['evidence']), len(spec['citations']))
                self.assertEqual({e['file'] for e in use['evidence']},
                                 {path for path, _ in spec['citations']})
                for row in use['evidence']:
                    self.assertEqual(
                        row['url'],
                        f'https://github.com/Technoetic/agentic-vault/blob/{active_sha}/'
                        f'{row["file"]}#L{row["line"]}',
                    )
                if sid in SHARED_EXPECTED_PRIOR:
                    self.assertIn('EPCIS & CBV v0.13.0', source['note'])
                    self.assertIn('Agentic Vault v0.85.0', source['note'])
                else:
                    self.assertEqual(source['year'], 2024)
                    self.assertIn('Agentic Vault v0.84.1', source['note'])
                card = self.art[index]
                self.assertEqual(card['sourceId'], sid)
                self.assertEqual((card['label'], card['output']), (label, output_rel))
                self.assertEqual(card['dimensions'], [960, 640])
                self.assertEqual(card['generationMode'], 'procedural 3D')
                self.assertEqual(card['generationReferenceUrls'], [source['url']])
                if self.catalog['snapshots'][PLUGIN]['version'] == AFTER[0]:
                    if sid == 'github:bsafdi/axionmultiphysics':
                        # Card #820 was commissioned when epcis was pinned at v0.13.0;
                        # generationEvidenceUrls stays immutable while epcis currentEvidenceUrls repins.
                        self.assertEqual(
                            card['generationEvidenceUrls'][0],
                            'https://github.com/Technoetic/EPCIS-CBV/blob/'
                            '7ee3667c3e3603af1e9d9d3623c64fab82a69e7f/docs/references.md#L182',
                        )
                        self.assertEqual(
                            card['currentEvidenceUrls'][0],
                            'https://github.com/Technoetic/EPCIS-CBV/blob/'
                            '6f8512dc0a84ed0c1792c4d334e17f6c29a38825/docs/references.md#L182',
                        )
                        # Semantic axis repinned to v0.65.0 after the card was
                        # commissioned; generation URLs stay immutable.
                        self.assertEqual(
                            card['currentEvidenceUrls'][1],
                            'https://github.com/Technoetic/semantic-crosscheck/blob/'
                            'dc6b5005416f5fe7d8ee0c6e2fd63bf82fc65d17/docs/references.md#L273',
                        )
                        self.assertEqual(
                            card['generationEvidenceUrls'][1],
                            'https://github.com/Technoetic/semantic-crosscheck/blob/'
                            '55428a394d7f9777524bbf9f6b9dc6609045aef9/docs/references.md#L266',
                        )
                        self.assertEqual(
                            card['currentEvidenceUrls'][2:],
                            card['generationEvidenceUrls'][2:],
                        )
                    else:
                        self.assertEqual(card['generationEvidenceUrls'], card['currentEvidenceUrls'])
                self.assertEqual(
                    card['currentEvidenceUrls'],
                    [row['url'] for u in source['uses'] for row in u['evidence']],
                )
                self.assertEqual(
                    hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(),
                    card['sha256'],
                )
                self.assertEqual(sum(a['sha256'] == card['sha256'] for a in self.art.values()), 1)

    def test_prior_pin_left_active_snapshot_and_migration_rejects_repeat(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        active_urls = [
            row['url']
            for s in registry['sources']
            for u in s['uses'] if u['plugin'] == PLUGIN
            for row in u['evidence'] if not row.get('historical')
        ]
        self.assertTrue(all(BEFORE[1] not in url for url in active_urls))
        with self.assertRaisesRegex(ValueError, 'Expected'):
            prepare(registry, lambda sha: self.fail('must validate prior snapshot first'))


if __name__ == '__main__':
    unittest.main()
