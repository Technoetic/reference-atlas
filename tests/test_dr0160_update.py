import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog

PLUGIN = 'decision-router'
DR_COMMIT = 'fb98af9f244b8580a02c7428bc2265266fd28843'
DR_COUNTS = (76, 25, 12, 2, 115, 186, 17)
PPLX_ID = 'url:https://huggingface.co/perplexity-ai/pplx-decider-v1.3'
DECISIONS_ID = 'url:https://bizrouter.ai/docs/decisions'


class DecisionRouterV0160Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def test_dr_v0160_pin_and_counts(self):
        snap = self.catalog['snapshots'][PLUGIN]
        if snap['version'] != 'v0.16.0':
            self.skipTest('Assertions belong to decision-router v0.16.0 snapshot')
        self.assertEqual((snap['version'], snap['commit']), ('v0.16.0', DR_COMMIT))
        self.assertEqual(repository(PLUGIN), 'decision-router')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/decision-router/tree/{DR_COMMIT}')
        prefix = f'https://github.com/Technoetic/decision-router/blob/{DR_COMMIT}/'
        rows = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != PLUGIN:
                    continue
                for row in use['evidence']:
                    rows += 1
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        got = self.catalog['countsByPlugin'][PLUGIN]
        self.assertEqual(rows, got['citations'])
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            DR_COUNTS,
        )

    def test_pplx_decider_source_and_procedural_artwork(self):
        source = self.sources[PPLX_ID]
        self.assertEqual(source['kind'], 'project')
        self.assertEqual([u['plugin'] for u in source['uses']], [PLUGIN])
        self.assertEqual(len(source['uses'][0]['evidence']), 2)
        self.assertIn(PPLX_ID, self.art)
        self.assertEqual(self.art[PPLX_ID]['index'], 745)
        self.assertEqual(self.art[PPLX_ID]['generationMode'], 'procedural 3D')
        self.assertTrue((ROOT / self.art[PPLX_ID]['output']).is_file())
        self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')
        self.assertIn('v0.16.0', source['note'])

    def test_bizrouter_decisions_endpoint_key_and_v0160_evidence(self):
        source = self.sources[DECISIONS_ID]
        self.assertIn('url:https://api.bizrouter.ai/v1/decisions', source['keys'])
        self.assertEqual(
            find_matches(self.catalog, 'https://api.bizrouter.ai/v1/decisions')['status'],
            'known',
        )
        self.assertIn('v0.16.0', source['note'])
        use = next(u for u in source['uses'] if u['plugin'] == PLUGIN)
        self.assertTrue(any(r['file'] == 'docs/references.md' for r in use['evidence']))

    def test_old_dr_v0150_commit_is_repinned(self):
        snap = self.catalog['snapshots'][PLUGIN]
        if snap['version'] != 'v0.16.0':
            self.skipTest('Assertions belong to decision-router v0.16.0 snapshot')
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        self.assertNotIn('cce7c226b2d9577defff203fdc0fc1157034ab9e', json.dumps(registry))


if __name__ == '__main__':
    unittest.main()
