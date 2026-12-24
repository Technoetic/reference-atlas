"""Verify the Agentic Vault v0.83.0 to v0.84.0 update and Cards #803-#804."""

import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import canonical_key, find_matches, repository, validate_catalog
from update_av0840_references import ADDITIONS, AFTER, BEFORE, PLUGIN, prepare

AV_COUNTS = (126, 81, 61, 6, 274, 594, 53)  # shared +1: semantic v0.64.0 cites muse-inference  # shared +1: EPCIS v0.12.0 cites the Lean exports source
# EPCIS v0.12.0 also cites the Lean exports source, after its agentic-vault use.
EXPECTED_PLUGINS = {
    'url:https://math.mit.edu/~drew/openai-bsd': [PLUGIN, 'epcis', 'node-pg-defense', 'semantic-crosscheck'],
    'github:meta-models/muse-inference': [PLUGIN, 'semantic-crosscheck'],
}
CARD_INDEX = {
    'url:https://math.mit.edu/~drew/openai-bsd': (803, 'MUTATION PROBE', 'media/cards/card-803-mutation-probe.webp'),
    'github:meta-models/muse-inference': (804, 'READBACK LOCK', 'media/cards/card-804-readback-lock.webp'),
}


class AgenticVaultV0840Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['index']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']}

    def test_snapshot_pin_and_plugin_counts(self):
        snap = self.catalog['snapshots'][PLUGIN]
        if snap['version'] != AFTER[0]:
            self.skipTest('The v0.84.0 pin check applies when agentic-vault is pinned at v0.84.0.')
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

    def test_added_sources_have_verified_evidence_keys_and_artwork(self):
        self.assertEqual(len(ADDITIONS), 2)
        for spec in ADDITIONS:
            sid = canonical_key(spec['url'])['key']
            index, label, output_rel = CARD_INDEX[sid]
            with self.subTest(sid=sid, index=index):
                source = self.sources[sid]
                self.assertEqual(source['kind'], spec['kind'])
                self.assertEqual(source['year'], 2026)
                self.assertEqual(find_matches(self.catalog, spec['url'])['status'], 'known')
                self.assertEqual([u['plugin'] for u in source['uses']], EXPECTED_PLUGINS[sid])
                use = source['uses'][0]
                self.assertEqual(use['role'], spec['role'])
                self.assertEqual(len(use['evidence']), len(spec['citations']))
                self.assertEqual({e['file'] for e in use['evidence']},
                                 {path for path, _ in spec['citations']})
                active_sha = self.catalog['snapshots'][PLUGIN]['commit']
                for row in use['evidence']:
                    self.assertEqual(
                        row['url'],
                        f'https://github.com/Technoetic/agentic-vault/blob/{active_sha}/'
                        f'{row["file"]}#L{row["line"]}',
                    )
                card = self.art[index]
                self.assertEqual(card['sourceId'], sid)
                self.assertEqual((card['label'], card['output']), (label, output_rel))
                self.assertEqual(card['dimensions'], [960, 640])
                self.assertEqual(card['generationMode'], 'procedural 3D')
                self.assertEqual(card['generationReferenceUrls'], [source['url']])
                if sid == 'url:https://math.mit.edu/~drew/openai-bsd':
                    # Commissioned on the agentic-vault v0.84.0 evidence; EPCIS, NPD and SXC appended rows.
                    self.assertEqual(len(card['generationEvidenceUrls']), 4)
                    self.assertTrue(all(AFTER[1] in url for url in card['generationEvidenceUrls']))
                    self.assertEqual(
                        card['currentEvidenceUrls'][4],
                        'https://github.com/Technoetic/EPCIS-CBV/blob/'
                        '7ee3667c3e3603af1e9d9d3623c64fab82a69e7f/docs/references.md#L160',
                    )
                    self.assertEqual(card['currentEvidenceUrls'][5],
                                     source['uses'][2]['evidence'][0]['url'])
                else:
                    # Commissioned on the agentic-vault v0.84.0 evidence; semantic v0.64.0 appended its row.
                    self.assertEqual(len(card['generationEvidenceUrls']), 4)
                    self.assertTrue(all(AFTER[1] in url for url in card['generationEvidenceUrls']))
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
