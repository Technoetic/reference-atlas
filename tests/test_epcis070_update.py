import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog

EPCIS = 'epcis'
EPCIS_COMMIT = 'd102aa993f8d60d86b72ee90d2f880173763b641'

EPCIS_COUNTS = (11, 16, 17, 13, 57, 69, 7)

EPCIS_NEW = [
    'url:https://www.vldb.org/pvldb/vol15/p1697-paparrizos.pdf',
    'github:thedatumorg/tsb-uad',
    'url:https://papers.neurips.cc/paper_files/paper/2018/hash/8f468c873a32bb0619eaeb2050ba45d1-Abstract.html',
]


class EpcisV070Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def test_epcis_v070_pin_and_counts(self):
        snap = self.catalog['snapshots'][EPCIS]
        self.assertEqual((snap['version'], snap['commit']), ('v0.7.0', EPCIS_COMMIT))
        self.assertEqual(repository(EPCIS), 'EPCIS-CBV')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/EPCIS-CBV/tree/{EPCIS_COMMIT}')
        prefix = f'https://github.com/Technoetic/EPCIS-CBV/blob/{EPCIS_COMMIT}/'
        rows = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != EPCIS:
                    continue
                for row in use['evidence']:
                    rows += 1
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        got = self.catalog['countsByPlugin'][EPCIS]
        self.assertEqual(rows, got['citations'])
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            EPCIS_COUNTS,
        )

    def test_new_sources_have_cited_evidence_and_unique_procedural_artwork(self):
        for sid in EPCIS_NEW:
            with self.subTest(source=sid):
                source = self.sources[sid]
                self.assertEqual([u['plugin'] for u in source['uses']], [EPCIS])
                self.assertEqual(source['uses'][0]['role'], 'reference')
                rows = source['uses'][0]['evidence']
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]['file'], 'docs/references.md')
                self.assertIn(rows[0]['line'], (100, 101))
                self.assertIn(sid, self.art)
                self.assertEqual(self.art[sid]['generationMode'], 'procedural 3D')
                self.assertGreaterEqual(self.art[sid]['index'], 742)
                self.assertTrue((ROOT / self.art[sid]['output']).is_file())
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')
                self.assertIn('v0.7.0', source['note'])

    def test_new_source_counts_and_artwork_indices_are_distinct(self):
        self.assertEqual(len(EPCIS_NEW), 3)
        indices = [self.art[sid]['index'] for sid in EPCIS_NEW]
        self.assertEqual(len(set(indices)), 3)
        self.assertEqual((min(indices), max(indices)), (742, 744))

    def test_existing_epcis_excerpts_are_preserved_not_truncated(self):
        clipped = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != EPCIS:
                    continue
                for row in use['evidence']:
                    self.assertLessEqual(len(row['excerpt']), 220, source['id'])
                    if row['excerpt'].endswith('…'):
                        clipped += 1
                        self.assertIn(len(row['excerpt']), (219, 220), (source['id'], row['line']))
        self.assertGreater(clipped, 0)
        hypothesis = self.sources['github:hypothesisworks/hypothesis']
        use = next(u for u in hypothesis['uses'] if u['plugin'] == EPCIS)
        row = next(r for r in use['evidence'] if r['line'] == 90)
        self.assertEqual(len(row['excerpt']), 220)
        self.assertTrue(row['excerpt'].endswith('e508a0145c41f70edd…'))

    def test_old_epcis_citations_were_repinned_to_d102aa9(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        self.assertNotIn('bdca9861dcf9dbdc18b3ac4f63690df46f5b2496', json.dumps(registry))


if __name__ == '__main__':
    unittest.main()
