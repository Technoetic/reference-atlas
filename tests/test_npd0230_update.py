import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog

PLUGIN = 'node-pg-defense'
VERSION = 'v0.23.0'
COMMIT = 'be416b1ce0c8732f5b84287a8e898b8115e3eaa8'
COUNTS = (32, 51, 71, 41, 195, 240, 41)

NEW = [
    'url:https://datatracker.ietf.org/doc/draft-ietf-lamps-pq-composite-kem',
    'url:https://datatracker.ietf.org/doc/draft-ietf-tls-mlkem',
    'url:https://datatracker.ietf.org/doc/draft-ietf-jose-hpke-pq-pqt',
    'url:https://datatracker.ietf.org/doc/draft-ietf-jose-pq-composite-sigs',
    'url:https://datatracker.ietf.org/doc/draft-ietf-cose-pqc-kem',
    'url:https://www.rfc-editor.org/info/rfc9980',
    'url:https://www.rfc-editor.org/info/rfc9807',
    'github:panva/jose',
    'url:https://eprint.iacr.org/2025/904',
    'url:https://eprint.iacr.org/2025/276',
    'url:https://eprint.iacr.org/2025/1629',
    'url:https://eprint.iacr.org/2026/070',
    'url:https://eprint.iacr.org/2026/2865',
    'github:oreparaz/dudect',
    'github:aws/aws-lc',
    'github:knex/knex',
    'url:https://gitlab.com/dalibo/postgresql_anonymizer',
    'github:timescale/pgvectorscale',
    'github:pgvector/pgvector',
    'github:open-telemetry/opentelemetry-js-contrib',
    'github:percona/pg_tde',
    'url:https://www.postgresql.org/support/security',
    'url:https://datatracker.ietf.org/doc/draft-ietf-plants-merkle-tree-certs',
    'url:https://www.postgresql.org/docs/18/runtime-config-client.html',
    'url:https://cloudnative-pg.io/',
    'url:https://nodejs.org/api/permissions.html',
    'url:https://www.pgadmin.org/',
    'url:https://www.postgresql.org/docs/18/auth-oauth.html',
    'github:prisma/prisma',
    'github:typeorm/typeorm',
    'url:https://nvd.nist.gov/vuln/detail/CVE-2026-142201',
    'url:https://eprint.iacr.org/2026/2124',
    'url:https://eprint.iacr.org/2026/2656',
    'url:https://www.wolfssl.com/',
    'url:https://kyberslash.cr.yp.to/',
    'url:https://datatracker.ietf.org/doc/draft-westerbaan-dnssec-mldsa',
    'url:https://www.iana.org/assignments/dns-sec-alg-numbers/dns-sec-alg-numbers.xhtml',
    'url:https://datatracker.ietf.org/doc/draft-irtf-cfrg-hybrid-kems',
    'github:cryspen/libcrux',
    'github:cyclonedx/cdxgen',
    'github:pqca/cbomkit',
    'url:https://datatracker.ietf.org/doc/draft-ietf-tls-esni',
    'url:https://csrc.nist.gov/projects/post-quantum-cryptography',
]

CROSS_AXIS = {
    'arxiv:2612.11578': {'agentic-vault', PLUGIN},
    'github:google-research/symmetric-q-stability-lean': {'agentic-vault', PLUGIN},
    'url:https://www.pgbouncer.org/config.html': {'epcis', PLUGIN},
    'url:https://ecma-international.org/publications-and-standards/standards/ecma-424': {'semantic-crosscheck', PLUGIN},
}

ALIASES = {
    'https://csrc.nist.gov/pubs/sp/800/227/final': 'url:https://csrc.nist.gov/publications/detail/sp/800-227/final',
    'https://www.nis.go.kr/': 'url:https://www.ncsc.go.kr/',
    'https://www.pgbouncer.org/changelog.html': 'github:pgbouncer/pgbouncer',
    'https://datatracker.ietf.org/doc/draft-connolly-cfrg-xwing-kem-11/': 'url:https://eprint.iacr.org/2024/039',
    'https://openssl-library.org/': 'url:https://openssl-library.org/news/vulnerabilities-3.5',
    'https://cyclonedx.org/': 'url:https://cyclonedx.org/docs/1.6/json',
    'https://www.rfc-editor.org/info/rfc9849': 'url:https://datatracker.ietf.org/doc/draft-ietf-tls-esni',
}


class NodePgDefenseV0230Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.snap = cls.catalog['snapshots'][PLUGIN]
        cls.sources = {s['id']: s for s in cls.catalog['sources']}

    def setUp(self):
        if self.snap['version'] != VERSION:
            self.skipTest('The v0.23.0 registration applies to the Node PG Defense v0.23.0 pin.')

    def test_snapshot_and_every_npd_row_pin_the_v0230_commit(self):
        self.assertEqual(self.snap['commit'], COMMIT)
        self.assertEqual(self.snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{COMMIT}')
        prefix = f'https://github.com/Technoetic/{PLUGIN}/blob/{COMMIT}/'
        rows = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] == PLUGIN:
                    for row in use['evidence']:
                        rows += 1
                        self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        counts = self.catalog['countsByPlugin'][PLUGIN]
        self.assertEqual(rows, counts['citations'])
        self.assertEqual(
            (counts['paper'], counts['project'], counts['article'], counts['format'],
             counts['total'], counts['citations'], counts['shared']),
            COUNTS,
        )

    def test_all_43_new_sources_have_unique_procedural_artwork(self):
        self.assertEqual(len(NEW), 43)
        art = json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))
        by_sid = {a['sourceId']: a for a in art['assets']}
        for sid in NEW:
            with self.subTest(source=sid):
                source = self.sources[sid]
                self.assertEqual([u['plugin'] for u in source['uses']], [PLUGIN])
                self.assertIn('docs/references.md', {row['file'] for row in source['uses'][0]['evidence']})
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')
                self.assertIn(sid, by_sid)
                self.assertEqual(by_sid[sid]['generationMode'], 'procedural 3D')
                self.assertGreaterEqual(by_sid[sid]['index'], 618)
                self.assertTrue((ROOT / by_sid[sid]['output']).is_file())

    def test_cross_axis_sources_gain_node_pg_defense_uses(self):
        for sid, expected_plugins in CROSS_AXIS.items():
            with self.subTest(source=sid):
                plugins = {u['plugin'] for u in self.sources[sid]['uses']}
                self.assertLessEqual(expected_plugins, plugins)
                npd_use = next(u for u in self.sources[sid]['uses'] if u['plugin'] == PLUGIN)
                self.assertTrue(npd_use['evidence'])

    def test_new_aliases_resolve_to_registered_works(self):
        for address, sid in ALIASES.items():
            with self.subTest(address=address):
                result = find_matches(self.catalog, address)
                self.assertEqual(result['status'], 'known')
                self.assertEqual([m['id'] for m in result['matches']], [sid])


if __name__ == '__main__':
    unittest.main()
