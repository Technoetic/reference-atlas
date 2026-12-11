import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog


class PromptRouterV030Tests(unittest.TestCase):
    def test_v030_snapshot_pins_24_new_and_5_cross_axis_sources(self):
        catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        plugin = 'agentic-vault-prompt-router'
        snap = catalog['snapshots'].get(plugin)
        if not snap or snap['version'] != 'v0.3.0':
            self.skipTest('The v0.3.0 audit belongs to pre-rename Prompt Router v0.3.0.')
        commit = '885cf987590d9672e7738dc0a5b92d3e84f822f3'
        self.assertEqual(snap['version'], 'v0.3.0')
        self.assertEqual(snap['commit'], commit)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{plugin}/tree/{commit}')

        counts = catalog['countsByPlugin'][plugin]
        self.assertEqual(
            (counts['paper'], counts['project'], counts['article'], counts['format'], counts['total'], counts['citations']),
            (21, 8, 8, 1, 38, 43),
        )

        # Every agentic-vault-prompt-router citation must point to the pinned v0.3.0 commit.
        by_id = {s['id']: s for s in catalog['sources']}
        for source in catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != plugin:
                    continue
                for row in use['evidence']:
                    self.assertIn(commit, row['url'], source['id'])

        # UTS #39 is now shared across all 4 axes.
        tr39_plugins = {u['plugin'] for u in by_id['url:https://www.unicode.org/reports/tr39']['uses']}
        self.assertEqual(
            tr39_plugins,
            {'agentic-vault', 'semantic-crosscheck', 'node-pg-defense', 'agentic-vault-prompt-router'},
        )

        # Spot-check newly registered papers and projects resolve as known.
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
            'https://github.com/ulab-uiuc/LLMRouter',
            'https://github.com/lm-sys/RouteLLM',
        ):
            with self.subTest(href=href):
                res = find_matches(catalog, href)
                self.assertEqual(res['status'], 'known')


if __name__ == '__main__':
    unittest.main()
