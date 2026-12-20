import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog

NPD = 'node-pg-defense'
EPCIS = 'epcis'
NPD_COMMIT = 'a9bdc74f40838250956d362ebade17007d2452b5'
EPCIS_COMMIT = 'bdca9861dcf9dbdc18b3ac4f63690df46f5b2496'

NPD_COUNTS = (38, 53, 76, 42, 209, 267, 41)
EPCIS_COUNTS = (9, 15, 17, 13, 54, 66, 7)

NPD_NEW = [
    'url:https://eprint.iacr.org/2025/2009',
    'url:https://eprint.iacr.org/2025/214',
    'url:https://eprint.iacr.org/2026/1832',
    'url:https://eprint.iacr.org/2026/013',
    'arxiv:2601.20917',
    'url:https://www.npmjs.com/package/pg',
    'arxiv:2207.11171',
    'url:https://now-next.nl/en/insights/pgbouncer-row-level-security-tenant-context',
    'github:gusitllc/fail-closed-dual-axis-tenant-rls-schema-firewall',
    'url:https://securitylabs.datadoghq.com/articles/mcp-vulnerability-case-study-SQL-injection-in-the-postgresql-mcp-server',
    'url:https://www.cve.org/CVERecord?id=CVE-2026-126837',
    'url:https://url.spec.whatwg.org/',
    'url:https://www.cve.org/cverecord?id=CVE-2026-143941',
    'github:fakiolinho/pq-doctor',
]

EPCIS_NEW = [
    'url:https://ref.gs1.org/standards/tds/2.3.0',
    'url:https://ref.gs1.org/standards/digital-link',
    'github:openepcis/openepcis-epc-digitallink-translator',
    'url:https://untp.unece.org/docs/specification/traceability-event',
    'url:https://ref.gs1.org/docs/2022/GS1-WhitePaper-VerifiableCredentials-EPCIS-end-to-end-traceability',
    'github:jchen7222/supply-chain-event-platform',
    'arxiv:2609.00340',
    'doi:10.1109/rfid64926.2025.11015538',
    'url:https://www.frontiersin.org/journals/sustainable-food-systems/articles/10.3389/fsufs.2026.2003270/full',
    'doi:10.1016/j.softx.2023.101477',
    'github:openepcis/openepcis-dpp-ready',
    'github:saturnis-io/ephemeris',
    'url:https://ref.gs1.org/standards/cbv/2.0.0',
    'url:https://ref.gs1.org/standards/cbv/archive',
    'url:https://ref.gs1.org/standards/epcis/2.0.1/epcis-context.jsonld',
    'url:https://ref.gs1.org/standards/epcis/2.0.1/cbv-ontology.ttl',
    'url:https://semiceu.github.io/Core-Business-Vocabulary/releases/2.3.0',
    'url:https://semiceu.github.io/Core-Business-Vocabulary/releases/2.3.0/context/core-business-ap.jsonld',
    'url:https://ref.gs1.org/standards/cbv/1.2.2',
]

NPD_EXISTING = [
    'github:brianc/node-postgres',
    'url:https://www.pgbouncer.org/config.html',
    'url:https://www.postgresql.org/docs/17/protocol-flow.html',
    'url:https://nodejs.org/en/blog/vulnerability/december-2026-security-releases',
    'url:https://knvd.krcert.or.kr/info/cve',
    'github:porsager/postgres',
    'url:https://bioq.bio/docs',
    'url:https://astroq.ai3discovery.com/docs',
    'url:https://csrc.nist.gov/publications/detail/fips/203/final',
    'url:https://csrc.nist.gov/publications/detail/fips/204/final',
    'url:https://csrc.nist.gov/publications/detail/fips/205/final',
    'url:https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf',
]


class NpdV0240EpcisV060Tests(unittest.TestCase):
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
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != plugin:
                    continue
                for row in use['evidence']:
                    rows += 1
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        got = self.catalog['countsByPlugin'][plugin]
        self.assertEqual(rows, got['citations'])
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            counts,
        )

    def test_node_pg_defense_v0240_pin_and_counts(self):
        if self.catalog['snapshots'][NPD]['version'] != 'v0.24.0':
            self.skipTest('The v0.24.0 pin check applies when node-pg-defense is pinned at v0.24.0.')
        self.check_pin(NPD, 'v0.24.0', NPD_COMMIT, 'node-pg-defense', NPD_COUNTS)

    def test_epcis_v060_pin_uses_renamed_repository(self):
        if self.catalog['snapshots'][EPCIS]['version'] != 'v0.6.0':
            self.skipTest('The v0.6.0 pin check applies when epcis is pinned at v0.6.0.')
        self.check_pin(EPCIS, 'v0.6.0', EPCIS_COMMIT, 'EPCIS-CBV', EPCIS_COUNTS)
        self.assertNotIn('Technoetic/epcis/', (ROOT / 'data/registry.source.json').read_text(encoding='utf8'))

    def test_new_sources_have_cited_evidence_and_unique_procedural_artwork(self):
        for plugin, new in ((NPD, NPD_NEW), (EPCIS, EPCIS_NEW)):
            for sid in new:
                with self.subTest(plugin=plugin, source=sid):
                    source = self.sources[sid]
                    self.assertEqual([u['plugin'] for u in source['uses']], [plugin])
                    self.assertEqual(source['uses'][0]['role'], 'reference')
                    files = {row['file'] for row in source['uses'][0]['evidence']}
                    self.assertTrue(files)
                    self.assertIn(sid, self.art)
                    self.assertEqual(self.art[sid]['generationMode'], 'procedural 3D')
                    self.assertGreaterEqual(self.art[sid]['index'], 684)
                    self.assertTrue((ROOT / self.art[sid]['output']).is_file())
                    self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')

    def test_new_source_counts_and_artwork_indices_are_distinct(self):
        self.assertEqual(len(NPD_NEW), 14)
        self.assertEqual(len(EPCIS_NEW), 19)
        indices = [self.art[sid]['index'] for sid in [*NPD_NEW, *EPCIS_NEW]]
        self.assertEqual(len(set(indices)), 33)
        self.assertEqual((min(indices), max(indices)), (684, 716))

    def test_existing_sources_gain_the_new_rows(self):
        if self.catalog['snapshots'][NPD]['version'] == 'v0.24.0':
            for sid in NPD_EXISTING:
                with self.subTest(source=sid):
                    use = next(u for u in self.sources[sid]['uses'] if u['plugin'] == NPD)
                    self.assertGreaterEqual(len(use['evidence']), 2, sid)
                    self.assertTrue(any(row['line'] <= 19 and row['file'] == 'docs/references.md'
                                        for row in use['evidence']), sid)
        epcis = self.sources['url:https://ref.gs1.org/standards/epcis/2.0.1']
        use = next(u for u in epcis['uses'] if u['plugin'] == EPCIS)
        # The original references survive alongside the v0.9.0 record-time citation.
        self.assertEqual(sorted(r['line'] for r in use['evidence']), [66, 67, 74, 134])
        self.assertIn('v0.6.0', epcis['note'])

    def test_repository_name_queries_resolve_to_the_epcis_collection(self):
        self.assertEqual(find_matches(self.catalog, 'https://github.com/Technoetic/EPCIS-CBV')['status'], 'not_found')
        self.assertNotEqual(find_matches(self.catalog, 'https://github.com/Technoetic/epcis')['status'], 'known')


if __name__ == '__main__':
    unittest.main()
