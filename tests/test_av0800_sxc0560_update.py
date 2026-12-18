import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog

AV = 'agentic-vault'
SXC = 'semantic-crosscheck'
AV_COMMIT = '830428a1cea5f5b262e6911cf5e8793e2b36fb4c'
SXC_COMMIT = '2c18c73548979129bb4a4fda7b8d9e350220cb1b'

AV_COUNTS = (122, 75, 57, 5, 259, 551, 45)
SXC_COUNTS = (59, 59, 41, 14, 173, 338, 43)

AV_NEW = [
    'arxiv:2609.26779',
    'arxiv:2610.22984',
    'arxiv:2608.10866',
    'arxiv:2609.34603',
    'arxiv:2611.17338',
    'arxiv:2608.21230',
    'arxiv:2606.22030',
    'arxiv:2503.18813',
    'arxiv:2607.13071',
    'arxiv:2611.18642',
]

SXC_NEW = [
    'github:morph-kgc/morph-kgc',
    'url:https://bitol.io/odcs',
]

AV_EXISTING = [
    'arxiv:2407.12784',
    'arxiv:2503.03704',
]

SXC_EXISTING = [
    'github:datacontract/datacontract-cli',
    'github:rdflib/pyshacl',
    'github:pwin/semopssystem',
]


class AvV0800SxcV0560Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def check_pin(self, plugin, version, commit, repo, counts):
        snap = self.catalog['snapshots'][plugin]
        self.assertEqual((snap['version'], snap['commit']), (version, commit))
        self.assertEqual(repository(plugin), repo)
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/{repo}/tree/{commit}')
        prefix = f'https://github.com/Technoetic/{repo}/blob/{commit}/'
        rows = 0
        historical = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != plugin:
                    continue
                for row in use['evidence']:
                    rows += 1
                    if row.get('historical'):
                        historical += 1
                        continue
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        self.assertEqual(rows, self.catalog['countsByPlugin'][plugin]['citations'])
        if plugin == AV:
            self.assertGreater(historical, 0)
        got = self.catalog['countsByPlugin'][plugin]
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            counts,
        )

    def test_agentic_vault_v0800_pin_and_counts(self):
        if self.catalog['snapshots'][AV]['version'] != 'v0.80.0':
            self.skipTest('The v0.80.0 pin check applies when agentic-vault is pinned at v0.80.0.')
        self.check_pin(AV, 'v0.80.0', AV_COMMIT, 'agentic-vault', AV_COUNTS)

    def test_semantic_crosscheck_v0560_pin_and_counts(self):
        if self.catalog['snapshots'][SXC]['version'] != 'v0.56.0':
            self.skipTest('The v0.56.0 pin check applies to the v0.56.0 snapshot.')
        self.check_pin(SXC, 'v0.56.0', SXC_COMMIT, 'semantic-crosscheck', SXC_COUNTS)

    def test_previous_pins_left_the_active_snapshots(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        self.assertNotEqual(registry['snapshots'][AV]['version'], 'v0.76.0')
        self.assertNotEqual(registry['snapshots'][AV]['commit'], '6709b989d46dc2ab6dfb17b87feda5d5d8165c21')
        self.assertNotEqual(registry['snapshots'][SXC]['version'], 'v0.55.0')
        self.assertNotEqual(registry['snapshots'][SXC]['commit'], 'aa8f90d36fc22524442b09f18a22564618efbe27')

    def test_new_sources_have_cited_evidence_and_unique_procedural_artwork(self):
        for plugin, new in ((AV, AV_NEW), (SXC, SXC_NEW)):
            for sid in new:
                with self.subTest(plugin=plugin, source=sid):
                    source = self.sources[sid]
                    self.assertEqual([u['plugin'] for u in source['uses']], [plugin])
                    self.assertEqual(source['uses'][0]['role'], 'reference')
                    files = {row['file'] for row in source['uses'][0]['evidence']}
                    self.assertTrue(files)
                    self.assertIn(sid, self.art)
                    self.assertEqual(self.art[sid]['generationMode'], 'procedural 3D')
                    self.assertGreaterEqual(self.art[sid]['index'], 717)
                    self.assertEqual(self.art[sid]['dimensions'], [960, 640])
                    self.assertTrue((ROOT / self.art[sid]['output']).is_file())
                    self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')

    def test_new_source_counts_and_artwork_indices_are_distinct(self):
        self.assertEqual(len(AV_NEW), 10)
        self.assertEqual(len(SXC_NEW), 2)
        indices = [self.art[sid]['index'] for sid in [*AV_NEW, *SXC_NEW]]
        self.assertEqual(len(set(indices)), 12)
        self.assertEqual((min(indices), max(indices)), (717, 728))

    def test_new_arxiv_sources_carry_their_year_hint(self):
        self.assertEqual(self.sources['arxiv:2503.18813']['year'], 2025)
        self.assertEqual(self.sources['arxiv:2503.18813']['aliases'].count('CaMeL'), 1)
        for sid in AV_NEW:
            if sid == 'arxiv:2503.18813':
                continue
            self.assertEqual(self.sources[sid]['year'], 2026, sid)

    def test_existing_sources_gain_the_new_rows_and_notes(self):
        for sid in AV_EXISTING:
            with self.subTest(plugin=AV, source=sid):
                use = next(u for u in self.sources[sid]['uses'] if u['plugin'] == AV)
                self.assertTrue(any(row['file'] == 'docs/releases/v0.78.0.md' for row in use['evidence']), sid)
                self.assertIn('v0.78.0', self.sources[sid]['note'])
        for sid in SXC_EXISTING:
            with self.subTest(plugin=SXC, source=sid):
                use = next(u for u in self.sources[sid]['uses'] if u['plugin'] == SXC)
                self.assertTrue(any(row['file'] == 'THIRD_PARTY.md' for row in use['evidence']), sid)
                self.assertIn('v0.56.0', self.sources[sid]['note'])

    def test_new_sources_are_not_aliases_of_existing_records(self):
        for sid in [*AV_NEW, *SXC_NEW]:
            with self.subTest(source=sid):
                matches = find_matches(self.catalog, self.sources[sid]['url'])
                self.assertEqual(matches['status'], 'known')
                self.assertEqual([m['id'] for m in matches['matches']], [sid])


if __name__ == '__main__':
    unittest.main()
