import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog


class PromptRouterAxisTests(unittest.TestCase):
    def test_fourth_axis_publishes_its_own_pinned_uses_and_aliases(self):
        catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        plugin = 'agentic-vault-prompt-router'
        snapshot = catalog['snapshots'].get(plugin)
        if not snapshot or snapshot['version'] != 'v0.2.1':
            self.skipTest('The enumerated source audit belongs to Prompt Router v0.2.1.')

        commit = 'fa2cb2fdcf076e1af636b442f416ae630f853665'
        self.assertEqual(snapshot['commit'], commit)
        self.assertEqual(snapshot['url'], f'https://github.com/Technoetic/{plugin}/tree/{commit}')
        uses = {
            source['id']: use for source in catalog['sources']
            for use in source['uses'] if use['plugin'] == plugin
        }
        self.assertEqual({key: use['role'] for key, use in uses.items()}, {
            'url:https://bizrouter.ai/docs/decisions': 'reference',
            'url:https://bizrouter.ai/docs/embeddings': 'reference',
            'url:https://bizrouter.ai/docs/systemone': 'reference',
            'url:https://code.claude.com/docs/en/hooks': 'reference',
            'url:https://learn.chatgpt.com/docs/hooks': 'reference',
            'url:https://antigravity.google/docs/hooks': 'reference',
            'url:https://antigravity.google/docs/build-plugins': 'reference',
            'url:https://docs.typesafe.ai/models': 'background',
            'github:technoetic/agentic-vault': 'background',
        })
        counts = catalog['countsByPlugin'][plugin]
        self.assertEqual((counts['article'], counts['project'], counts['total'], counts['citations']), (8, 1, 9, 14))
        for href in ('https://developers.openai.com/codex/hooks/',
                     'https://learn.chatgpt.com/ko-KR/docs/hooks#userpromptsubmit'):
            with self.subTest(href=href):
                result = find_matches(catalog, href)
                self.assertEqual(result['status'], 'known')
                self.assertEqual([match['id'] for match in result['matches']], ['url:https://learn.chatgpt.com/docs/hooks'])
