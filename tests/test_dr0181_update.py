import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog
from update_dr0181_references import prepare

DR = 'decision-router'
DR_COMMIT = '478a600ec16af1cc2cf3994b9384cd22c35446d8'
DR_COUNTS = (78, 30, 15, 2, 125, 214, 26)
VIDEO = 'url:https://www.youtube.com/watch?v=PDHSgAsz_IE'


class DecisionRouterV0181Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def test_pin_and_counts(self):
        snap = self.catalog['snapshots'][DR]
        self.assertEqual((snap['version'], snap['commit']), ('v0.22.0', DR_COMMIT))
        self.assertEqual(repository(DR), 'decision-router')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/decision-router/tree/{DR_COMMIT}')
        prefix = f'https://github.com/Technoetic/decision-router/blob/{DR_COMMIT}/'
        rows = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != DR:
                    continue
                for row in use['evidence']:
                    rows += 1
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        got = self.catalog['countsByPlugin'][DR]
        self.assertEqual(rows, got['citations'])
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            DR_COUNTS,
        )

    def test_video_source_with_dedicated_procedural_artwork(self):
        source = self.sources[VIDEO]
        self.assertEqual(source['kind'], 'article')
        self.assertEqual([(u['plugin'], u['role']) for u in source['uses']],
                         [(DR, 'reference'), ('agentic-vault', 'reference')])
        found = {row['file']: row['line'] for row in source['uses'][0]['evidence']}
        self.assertEqual(found, {'docs/references.md': 155, 'docs/deviations.md': 542})
        for row in source['uses'][0]['evidence']:
            self.assertEqual(
                row['url'],
                f'https://github.com/Technoetic/decision-router/blob/{DR_COMMIT}/'
                f'{row["file"]}#L{row["line"]}')
        self.assertIn('v0.18.1', source['note'])
        self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')
        card = self.art[VIDEO]
        self.assertEqual(card['generationMode'], 'procedural 3D')
        self.assertEqual((card['index'], card['label'], card['output']),
                         (766, 'QUIET BELL', 'media/cards/card-766-quiet-bell.webp'))
        self.assertEqual(card['dimensions'], [960, 640])
        self.assertEqual(card['generationReferenceUrls'], [source['url']])
        self.assertEqual(card['currentEvidenceUrls'],
                         [e['url'] for u in source['uses'] for e in u['evidence']])
        self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(),
                         card['sha256'])
        self.assertEqual(sum(a['sha256'] == card['sha256'] for a in self.art.values()), 1)

    def test_previous_pin_left_the_active_snapshot(self):
        registry = (ROOT / 'data/registry.source.json').read_text(encoding='utf8')
        self.assertNotIn('1423ddbc090934c711edc1dc72956c6a18c73903', registry)

    def test_migration_rejects_reapplying_to_an_updated_snapshot(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        with self.assertRaisesRegex(ValueError, 'Expected'):
            prepare(registry, {}, lambda *_: self.fail('must validate the starting snapshot first'))


if __name__ == '__main__':
    unittest.main()
