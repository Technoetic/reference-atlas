import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
from update_npd0260_references import CURRENT, PLUGIN, SOURCE, UPSTREAM, prepare

KEY = 'github:anthropics/via-align'


class NodePgDefenseCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.source = next(s for s in cls.catalog['sources'] if s['id'] == KEY)
        cls.art = json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']

    def test_via_align_has_one_identity_and_two_public_evidence_lines(self):
        for url in (SOURCE, SOURCE + '.git', f'{SOURCE}/blob/{UPSTREAM}/test/run.sh#L64-L146'):
            result = find_matches(self.catalog, url)
            self.assertEqual(result['status'], 'known')
            self.assertEqual([item['id'] for item in result['matches']], [KEY])
        self.assertEqual(self.source['kind'], 'project')
        use = next(u for u in self.source['uses'] if u['plugin'] == PLUGIN)
        self.assertEqual(use['role'], 'reference')
        self.assertTrue(all(u['role'] == 'reference' for u in self.source['uses']))
        self.assertIn('decision-router', {u['plugin'] for u in self.source['uses']})
        self.assertIn('epcis', {u['plugin'] for u in self.source['uses']})
        rows = use['evidence']
        snap = self.catalog['snapshots'][PLUGIN]
        self.assertEqual({row['file'] for row in rows}, {'docs/references.md', 'docs/releases/v0.26.0.md'})
        for row in rows:
            self.assertIn('via-align', row['excerpt'])
            self.assertIn(UPSTREAM, row['excerpt'])
            self.assertEqual(row['url'], f'https://github.com/Technoetic/{PLUGIN}/blob/{snap["commit"]}/'
                                        f'{row["file"]}#L{row["line"]}')
        if snap['version'] == CURRENT[0]:
            self.assertEqual(snap['commit'], CURRENT[1])
            self.assertEqual([row['line'] for row in rows], [9, 21])

    def test_artwork_is_dedicated_and_live_citations_follow_the_current_pin(self):
        records = [a for a in self.art if a['sourceId'] == KEY]
        self.assertEqual(len(records), 1)
        card = records[0]
        self.assertEqual((card['index'], card['label'], card['dimensions']), (761, 'ALIGNED ROWS', [960, 640]))
        self.assertEqual(card['generationMode'], 'procedural 3D')
        self.assertEqual(card['generationReferenceUrls'], [SOURCE])
        self.assertEqual(card['currentEvidenceUrls'], [e['url'] for u in self.source['uses'] for e in u['evidence']])
        self.assertTrue(card['generationEvidenceUrls'])
        self.assertTrue(all('/blob/69d0e858a4cd9dc6f7b60bc6284da9fc139b8c21/' in url
                            for url in card['generationEvidenceUrls']))
        self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(), card['sha256'])
        self.assertEqual(sum(a['sha256'] == card['sha256'] for a in self.art), 1)

    def test_migration_rejects_reapplying_to_an_updated_snapshot(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        with self.assertRaisesRegex(ValueError, 'Expected the pinned'):
            prepare(registry, lambda _: self.fail('must validate the starting snapshot first'))


if __name__ == '__main__':
    unittest.main()
