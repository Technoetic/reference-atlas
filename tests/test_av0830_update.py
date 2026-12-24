"""Verify the Agentic Vault v0.82.0 to v0.83.0 update, shared uses and Card #802."""

import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import canonical_key, find_matches, repository, validate_catalog
from update_av0830_references import ADDITIONS, AFTER, BEFORE, PLUGIN, SHARED_EXPECTED_PRIOR, prepare

AV_COUNTS = (126, 80, 60, 6, 272, 586, 51)
CARD_INDEX = {
    'github:anthropics/via-align': 761,
    'url:https://www.youtube.com/watch?v=PDHSgAsz_IE': 766,
    'arxiv:2611.05731': 802,
    'github:astra-project/astra-spec': 797,
    'github:cloudspannerecosystem/spannercg': 799,
    'arxiv:2612.17605': 800,
    'url:https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner': 801,
}


class AgenticVaultV0830Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['index']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']}

    def test_snapshot_pin_and_plugin_counts(self):
        snap = self.catalog['snapshots'][PLUGIN]
        if snap['version'] != AFTER[0]:
            self.skipTest('The v0.83.0 pin check applies when agentic-vault is pinned at v0.83.0.')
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
        self.assertEqual(len(ADDITIONS), 7)
        for spec in ADDITIONS:
            sid = canonical_key(spec['url'])['key']
            index = CARD_INDEX[sid]
            with self.subTest(sid=sid, index=index):
                source = self.sources[sid]
                self.assertEqual(source['kind'], spec['kind'])
                self.assertEqual(find_matches(self.catalog, spec['url'])['status'], 'known')
                for variant in spec.get('other_urls', []):
                    match = find_matches(self.catalog, variant)
                    self.assertEqual(match['status'], 'known')
                    self.assertEqual([m['id'] for m in match['matches']], [sid])
                use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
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
                if sid in SHARED_EXPECTED_PRIOR:
                    more = (['node-pg-defense'] if sid in {'github:astra-project/astra-spec', 'arxiv:2612.17605'} else []) + (['semantic-crosscheck'] if sid in {'github:astra-project/astra-spec', 'github:cloudspannerecosystem/spannercg', 'arxiv:2612.17605', 'url:https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner'} else [])  # semantic v0.61.0 cites these four
                    self.assertEqual(
                        [u['plugin'] for u in source['uses']],
                        [*SHARED_EXPECTED_PRIOR[sid], PLUGIN, *more],
                    )
                else:
                    self.assertEqual([u['plugin'] for u in source['uses']], [PLUGIN])
                card = self.art[index]
                self.assertEqual(card['sourceId'], sid)
                self.assertEqual(card['dimensions'], [960, 640])
                self.assertEqual(card['generationMode'], 'procedural 3D')
                self.assertEqual(card['generationReferenceUrls'], [source['url']])
                if sid in SHARED_EXPECTED_PRIOR:
                    self.assertTrue(all(AFTER[1] not in url for url in card['generationEvidenceUrls']))
                elif self.catalog['snapshots'][PLUGIN]['version'] == AFTER[0]:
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

    def test_card_802_prospective_memory_details(self):
        sid = 'arxiv:2611.05731'
        source = self.sources[sid]
        self.assertEqual(source['title'], 'Prospective Memory for Proactive LLM Agents')
        self.assertEqual(source['year'], 2026)
        self.assertEqual(find_matches(self.catalog, 'https://arxiv.org/pdf/2611.05731v1.pdf')['status'], 'known')
        card = self.art[802]
        self.assertEqual((card['label'], card['output']),
                         ('CUE WINDOW', 'media/cards/card-802-cue-window.webp'))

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
