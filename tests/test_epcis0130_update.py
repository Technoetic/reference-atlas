import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
import update_epcis0130_references as update

SHA = '6f8512dc0a84ed0c1792c4d334e17f6c29a38825'  # repinned by v0.14.1 sync
PRIOR_SHA = '184ca10f59cc76958aa28707d11ec356f4998ac7'
PREFIX = f'https://github.com/Technoetic/EPCIS-CBV/blob/{SHA}/'
NEW_SOURCE = 'github:bsafdi/axionmultiphysics'


class EpcisV0130Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.data['sources']}

    def test_pin_and_counts(self):
        snap = self.data['snapshots']['epcis']
        self.assertEqual((snap['version'], snap['commit']), ('v0.14.1', SHA))
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/EPCIS-CBV/tree/{SHA}')
        rows = [row for s in self.sources.values() for u in s['uses']
                if u['plugin'] == 'epcis' for row in u['evidence']]
        self.assertEqual(len(rows), 114)
        for row in rows:
            self.assertEqual(row['url'], f"{PREFIX}{row['file']}#L{row['line']}")
        metrics = self.data['countsByPlugin']['epcis']
        self.assertEqual([metrics[x] for x in ('paper', 'project', 'article', 'format', 'total', 'shared')],
                         [24, 30, 24, 19, 97, 20])  # +10 sources from v0.14.0/v0.14.1 sync

    def test_new_source_has_cited_evidence(self):
        source = self.sources[NEW_SOURCE]
        self.assertEqual(source['kind'], 'project')
        self.assertEqual(source['title'], 'axionMultiPhysics')
        self.assertEqual([(u['plugin'], u['role']) for u in source['uses']],
                         [('epcis', 'reference'), ('semantic-crosscheck', 'reference'),
                          ('agentic-vault', 'reference')])  # semantic v0.64.0 & av v0.85.0 also cite it
        rows = source['uses'][0]['evidence']
        self.assertEqual([(r['file'], r['line']) for r in rows],
                         [('docs/references.md', 182)])
        self.assertIn('v0.13.0', source['note'])
        self.assertIn('BSD-3-Clause', source['note'])
        self.assertEqual(find_matches(self.data, source['url'])['status'], 'known')

    def test_prior_pin_left_the_registry_and_migration_rejects_repeat(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        self.assertNotIn(PRIOR_SHA, json.dumps(registry))
        with self.assertRaisesRegex(ValueError, 'Expected epcis v0.12.0'):
            update.prepare(registry, {'epcis': SHA},
                           lambda *_: self.fail('must validate the starting snapshot first'))


if __name__ == '__main__':
    unittest.main()
