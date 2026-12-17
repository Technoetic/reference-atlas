import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog


class DecisionRouterV0150RenameTests(unittest.TestCase):
    def test_renamed_axis_pins_all_registered_sources_and_citations(self):
        catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        plugin = 'decision-router'
        self.assertNotIn('agentic-vault-prompt-router', catalog['snapshots'])
        self.assertNotIn('agentic-vault-decision-router', catalog['snapshots'])
        snap = catalog['snapshots'][plugin]
        commit = snap['commit']
        self.assertEqual(snap['name'], 'Decision Router')
        self.assertRegex(snap['version'], r'^v\d+\.\d+\.\d+$')
        self.assertRegex(commit, r'^[0-9a-f]{40}$')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{plugin}/tree/{commit}')
        if snap['version'] == 'v0.15.0':
            self.assertEqual(commit, 'cce7c226b2d9577defff203fdc0fc1157034ab9e')

        counts = catalog['countsByPlugin'][plugin]
        if snap['version'] == 'v0.15.0':
            self.assertEqual(
                (counts['paper'], counts['project'], counts['article'], counts['format'], counts['total'], counts['citations']),
                (76, 24, 12, 2, 114, 183),
            )

        by_id = {s['id']: s for s in catalog['sources']}
        prefix = f'https://github.com/Technoetic/{plugin}/blob/{commit}/'
        rows = 0
        for source in catalog['sources']:
            for use in source['uses']:
                self.assertNotIn(use['plugin'], ('agentic-vault-prompt-router', 'agentic-vault-decision-router'))
                if use['plugin'] != plugin:
                    continue
                for row in use['evidence']:
                    rows += 1
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        self.assertEqual(rows, counts['citations'])

        # UTS #39 remains shared across all 4 axes under the new plugin ID.
        tr39_plugins = {u['plugin'] for u in by_id['url:https://www.unicode.org/reports/tr39']['uses']}
        self.assertEqual(
            tr39_plugins,
            {'agentic-vault', 'semantic-crosscheck', 'node-pg-defense', plugin},
        )

        # Artwork manifest updates current pointers without touching immutable generation pointers.
        art = json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))
        for asset in art['assets']:
            for field in ('evidenceUrls', 'currentEvidenceUrls'):
                for url in asset.get(field, ()):
                    self.assertNotIn('Technoetic/agentic-vault-decision-router/', url)
                    self.assertNotIn('Technoetic/agentic-vault-prompt-router/', url)

        # Spot-check primary citations resolve as known.
        for href in (
            'https://arxiv.org/abs/2605.18796',
            'https://arxiv.org/abs/2609.11446',
            'https://arxiv.org/abs/2610.07354',
            'https://arxiv.org/abs/2506.00911',
            'https://arxiv.org/abs/2608.16654',
            'https://github.com/vllm-project/semantic-router',
            'https://github.com/lm-sys/RouteLLM',
        ):
            with self.subTest(href=href):
                res = find_matches(catalog, href)
                self.assertEqual(res['status'], 'known')


if __name__ == '__main__':
    unittest.main()
