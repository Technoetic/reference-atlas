import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog

EPCIS = 'epcis'
EPCIS_COMMIT = 'd102aa993f8d60d86b72ee90d2f880173763b641'
EPCIS_COMMIT_080 = '0573b06e0ca1066c677ff3bbf3b80a75ebc29119'

# The v0.7.0 references stay in the catalog when epcis advances.
PINS = {
    'v0.7.0': (EPCIS_COMMIT, (11, 16, 17, 13, 57, 69, 7), (100, 101), 90),
    'v0.8.0': (EPCIS_COMMIT_080, (12, 18, 17, 13, 60, 72, 10), (109, 110), 99),
    'v0.9.0': ('63e10cd786a613519a07899ffb3237f61c3765fd', (20, 25, 21, 14, 80, 94, 13), (109, 110), 99),
    'v0.10.0': ('5488a86f78fd122c10cfdc77cb3953ff3be71b72', (20, 27, 22, 14, 83, 97, 17), (109, 110), 99),
    'v0.12.0': ('184ca10f59cc76958aa28707d11ec356f4998ac7', (20, 28, 24, 14, 86, 101, 19), (109, 110), 99),
    'v0.13.0': ('7ee3667c3e3603af1e9d9d3623c64fab82a69e7f', (20, 29, 24, 14, 87, 102, 20), (109, 110), 99),
    'v0.14.1': ('6f8512dc0a84ed0c1792c4d334e17f6c29a38825', (24, 30, 24, 19, 97, 114, 20), (109, 110), 99),
}

EPCIS_NEW = [
    'url:https://www.vldb.org/pvldb/vol15/p1697-paparrizos.pdf',
    'github:thedatumorg/tsb-uad',
    'url:https://papers.neurips.cc/paper_files/paper/2018/hash/8f468c873a32bb0619eaeb2050ba45d1-Abstract.html',
]


class EpcisV070Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.commit, cls.counts, cls.new_lines, cls.hypothesis_line = PINS[cls.catalog['snapshots'][EPCIS]['version']]
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def test_epcis_pin_and_counts(self):
        snap = self.catalog['snapshots'][EPCIS]
        self.assertEqual(snap['commit'], self.commit)
        self.assertEqual(repository(EPCIS), 'epcis-cbv')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/EPCIS-CBV/tree/{self.commit}')
        prefix = f'https://github.com/Technoetic/EPCIS-CBV/blob/{self.commit}/'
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
            self.counts,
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
                self.assertIn(rows[0]['line'], self.new_lines)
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
        row = next(r for r in use['evidence'] if r['line'] == self.hypothesis_line)
        self.assertEqual(len(row['excerpt']), 220)
        self.assertTrue(row['excerpt'].endswith('e508a0145c41f70edd…'))

    def test_old_epcis_citations_were_repinned(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        self.assertNotIn('bdca9861dcf9dbdc18b3ac4f63690df46f5b2496', json.dumps(registry))
        version = self.catalog['snapshots'][EPCIS]['version']
        if version in ('v0.8.0', 'v0.9.0', 'v0.10.0', 'v0.12.0'):
            self.assertNotIn(EPCIS_COMMIT, json.dumps(registry))
        if version in ('v0.9.0', 'v0.10.0', 'v0.12.0'):
            self.assertNotIn(EPCIS_COMMIT_080, json.dumps(registry))


if __name__ == '__main__':
    unittest.main()
