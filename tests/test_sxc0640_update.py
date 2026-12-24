import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
import update_sxc0640_references as update

SHA = '55428a394d7f9777524bbf9f6b9dc6609045aef9'
PRIOR_SHA = 'cb989c149eb5e047b9abf550935b8da145e8898e'
PREFIX = f'https://github.com/Technoetic/semantic-crosscheck/blob/{SHA}/'
AXION = 'github:bsafdi/axionmultiphysics'


class SemanticV0640Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.data['sources']}

    def test_pin_and_counts(self):
        snap = self.data['snapshots']['semantic-crosscheck']
        self.assertEqual((snap['version'], snap['commit']), ('v0.64.0', SHA))
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/semantic-crosscheck/tree/{SHA}')
        rows = [row for s in self.sources.values() for u in s['uses']
                if u['plugin'] == 'semantic-crosscheck' for row in u['evidence']]
        self.assertEqual(len(rows), 400)
        for row in rows:
            if row.get('historical'):
                continue
            self.assertEqual(row['url'], f"{PREFIX}{row['file']}#L{row['line']}")
        metrics = self.data['countsByPlugin']['semantic-crosscheck']
        self.assertEqual([metrics[x] for x in ('paper', 'project', 'article', 'format', 'total', 'shared')],
                         [83, 76, 45, 17, 221, 53])

    def test_axion_gained_semantic_use(self):
        source = self.sources[AXION]
        self.assertEqual([(u['plugin'], u['role']) for u in source['uses']],
                         [('epcis', 'reference'), ('semantic-crosscheck', 'reference'),
                          ('agentic-vault', 'reference')])
        rows = source['uses'][1]['evidence']
        self.assertEqual([(r['file'], r['line']) for r in rows],
                         [('docs/references.md', 266)])
        self.assertIn('v0.64.0', source['note'])
        self.assertIn('engine_failure', source['note'])
        self.assertEqual(find_matches(self.data, source['url'])['status'], 'known')

    def test_new_sources_registered(self):
        for sid in ('arxiv:2610.22442', 'github:apache/ossie',
                    'github:eyereasoner/eyeleng', 'doi:10.24963/kr.2026/19'):
            source = self.sources[sid]
            self.assertEqual([u['plugin'] for u in source['uses']],
                             ['semantic-crosscheck'], sid)
            self.assertEqual(find_matches(self.data, source['url'])['status'], 'known', sid)

    def test_prior_pin_left_the_registry_and_migration_rejects_repeat(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        active = [row['url'] for s in registry['sources'] for u in s['uses']
                  if u['plugin'] == 'semantic-crosscheck'
                  for row in u['evidence'] if not row.get('historical')]
        self.assertTrue(all(PRIOR_SHA not in url for url in active))
        with self.assertRaisesRegex(ValueError, 'Expected the v0.60.0 baseline'):
            update.prepare(registry, SHA,
                           lambda *_: self.fail('must validate the starting snapshot first'))


if __name__ == '__main__':
    unittest.main()
