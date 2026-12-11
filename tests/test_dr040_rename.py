import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog


class DecisionRouterV040RenameTests(unittest.TestCase):
    def test_v040_renamed_axis_pins_all_38_sources_and_43_citations(self):
        catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        plugin = 'agentic-vault-decision-router'
        self.assertNotIn('agentic-vault-prompt-router', catalog['snapshots'])
        snap = catalog['snapshots'][plugin]
        commit = '2e39f92fe50d9f9ca5dcb73d21a6c32f9220708b'
        self.assertEqual(snap['name'], 'Agentic Vault Decision Router')
        self.assertEqual(snap['version'], 'v0.4.0')
        self.assertEqual(snap['commit'], commit)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{plugin}/tree/{commit}')

        counts = catalog['countsByPlugin'][plugin]
        self.assertEqual(
            (counts['paper'], counts['project'], counts['article'], counts['format'], counts['total'], counts['citations']),
            (21, 8, 8, 1, 38, 43),
        )

        # Every citation for the 4th axis points to the renamed repository and v0.4.0 commit.
        by_id = {s['id']: s for s in catalog['sources']}
        prefix = f'https://github.com/Technoetic/{plugin}/blob/{commit}/'
        for source in catalog['sources']:
            for use in source['uses']:
                self.assertNotEqual(use['plugin'], 'agentic-vault-prompt-router')
                if use['plugin'] != plugin:
                    continue
                for row in use['evidence']:
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
                    self.assertNotIn('prompt_router/', row['excerpt'])

        # UTS #39 remains shared across all 4 axes under the new plugin ID.
        tr39_plugins = {u['plugin'] for u in by_id['url:https://www.unicode.org/reports/tr39']['uses']}
        self.assertEqual(
            tr39_plugins,
            {'agentic-vault', 'semantic-crosscheck', 'node-pg-defense', plugin},
        )

        # Spot-check primary citations resolve as known.
        for href in (
            'https://arxiv.org/abs/2605.18796',
            'https://arxiv.org/abs/2609.11446',
            'https://arxiv.org/abs/2610.07354',
            'https://doi.org/10.1145/1571941.1572114',
            'https://arxiv.org/abs/2402.12997',
            'https://arxiv.org/abs/2505.06416',
            'https://arxiv.org/abs/2502.03771',
            'https://arxiv.org/abs/2606.13949',
            'https://github.com/vllm-project/semantic-router',
            'https://github.com/lm-sys/RouteLLM',
        ):
            with self.subTest(href=href):
                res = find_matches(catalog, href)
                self.assertEqual(res['status'], 'known')


if __name__ == '__main__':
    unittest.main()
