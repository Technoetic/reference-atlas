import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog

NPD = 'node-pg-defense'
# The v0.25.0 references stay in the catalog when the plugin advances.
PINS = {
    'v0.25.0': ('eb7a7111cd84b5fbe1c354ea6876c62000c9d0db', (43, 54, 82, 42, 221, 282, 41), (17, 16, 265)),
    'v0.26.0': ('69d0e858a4cd9dc6f7b60bc6284da9fc139b8c21', (43, 55, 82, 42, 222, 284, 42), (23, 22, 271)),
    'v0.27.0': ('9a9826c72fe29bef9d21c40db973c98dd20ab013', (47, 55, 83, 42, 227, 298, 42), (19, 38, 287)),
    'v0.30.0': ('7bbb17b50ec08d6c8cf1fda53f72e74cd0b3c77a', (51, 60, 90, 43, 244, 325, 46), (37, 56, 305)),
}

NPD_NEW = [
    'doi:10.5281/zenodo.23927631',
    'url:https://eprint.iacr.org/2026/1418',
    'url:https://eprint.iacr.org/2025/181',
    'github:paulmillr/noble-post-quantum',
    'arxiv:2608.13784',
    'doi:10.5281/zenodo.21910571',
    'url:https://www.postgresql.org/support/security/CVE-2026-14666',
    'url:https://www.postgresql.org/about/news/postgresql-186-1711-1615-1519-1424-and-19-beta-3-released-3365',
    'url:https://www.postgresql.org/support/security/CVE-2026-116311',
    'url:https://www.postgresql.org/support/security/CVE-2026-16237',
    'url:https://www.postgresql.org/support/security/CVE-2026-116330',
    'url:https://www.postgresql.org/about/news/postgresql-187-1712-1616-1520-1425-and-19-rc-2-released-3442',
]

NPD_EXISTING = [
    'url:https://bioq.bio/docs',
    'url:https://astroq.ai3discovery.com/docs',
]


class NpdV0250Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.commit, cls.counts, cls.lines = PINS[cls.catalog['snapshots'][NPD]['version']]
        if cls.catalog['snapshots']['semantic-crosscheck']['version'] in {'v0.59.0', 'v0.60.0'}:
            # pgvector gained a semantic-crosscheck citation, so it is shared.
            cls.counts = cls.counts[:6] + (cls.counts[6] + 1,)
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def test_node_pg_defense_pin_and_counts(self):
        snap = self.catalog['snapshots'][NPD]
        self.assertEqual(snap['commit'], self.commit)
        self.assertEqual(repository(NPD), 'node-pg-defense')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/node-pg-defense/tree/{self.commit}')
        prefix = f'https://github.com/Technoetic/node-pg-defense/blob/{self.commit}/'
        rows = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != NPD:
                    continue
                for row in use['evidence']:
                    rows += 1
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        got = self.catalog['countsByPlugin'][NPD]
        self.assertEqual(rows, got['citations'])
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            self.counts,
        )

    def test_new_sources_have_cited_evidence_and_unique_procedural_artwork(self):
        for sid in NPD_NEW:
            with self.subTest(source=sid):
                source = self.sources[sid]
                self.assertEqual([u['plugin'] for u in source['uses']], [NPD])
                self.assertEqual(source['uses'][0]['role'], 'reference')
                files = {row['file'] for row in source['uses'][0]['evidence']}
                self.assertTrue(files)
                self.assertIn(sid, self.art)
                self.assertEqual(self.art[sid]['generationMode'], 'procedural 3D')
                self.assertGreaterEqual(self.art[sid]['index'], 730)
                self.assertTrue((ROOT / self.art[sid]['output']).is_file())
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')

    def test_new_source_counts_and_artwork_indices_are_distinct(self):
        self.assertEqual(len(NPD_NEW), 12)
        indices = [self.art[sid]['index'] for sid in NPD_NEW]
        self.assertEqual(len(set(indices)), 12)
        self.assertEqual((min(indices), max(indices)), (730, 741))

    def test_existing_sources_gain_the_new_rows(self):
        for sid in NPD_EXISTING:
            with self.subTest(source=sid):
                use = next(u for u in self.sources[sid]['uses'] if u['plugin'] == NPD)
                self.assertGreaterEqual(len(use['evidence']), 4, sid)
                self.assertTrue(any(row['line'] == self.lines[0] and row['file'] == 'docs/references.md'
                                    for row in use['evidence']), sid)
        self.assertEqual(find_matches(self.catalog, 'https://astroq.us/api/v1/freshness')['status'], 'known')

    def test_zenodo_latest_version_doi_resolves_to_the_mcp_read_only_source(self):
        match = find_matches(self.catalog, 'https://doi.org/10.5281/zenodo.23963055')
        self.assertEqual(match['status'], 'known')
        self.assertEqual(match['matches'][0]['id'], 'doi:10.5281/zenodo.23927631')

    def test_pg_18_7_release_cites_both_the_v0250_and_control_30_rows(self):
        source = self.sources['url:https://www.postgresql.org/about/news/postgresql-187-1712-1616-1520-1425-and-19-rc-2-released-3442']
        use = next(u for u in source['uses'] if u['plugin'] == NPD)
        self.assertEqual(sorted(row['line'] for row in use['evidence']), list(self.lines[1:]))


if __name__ == '__main__':
    unittest.main()
