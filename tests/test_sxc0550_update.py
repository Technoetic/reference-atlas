import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog

PLUGIN = 'semantic-crosscheck'
VERSION = 'v0.55.0'
COMMIT = 'aa8f90d36fc22524442b09f18a22564618efbe27'
COUNTS = (59, 58, 41, 13, 171, 331, 43)

NEW = [
    'github:oxigraph/oxigraph',
    'github:pwin/semopssystem',
    'url:https://www.w3.org/TR/shacl12-core',
    'url:https://www.w3.org/TR/shacl12-node-expr',
    'url:https://www.w3.org/TR/shacl12-inference-rules',
    'url:https://www.w3.org/TR/shacl12-sparql',
    'url:https://www.usenix.org/conference/osdi26/presentation/lin-li',
    'github:linli1724647576/valscope',
    'doi:10.1145/3802053',
    'doi:10.14778/3659437.3659445',
    'arxiv:2608.15709',
    'arxiv:2406.08018',
    'github:paolo7/shacl2fol',
    'arxiv:2508.00137',
    'github:de-tu-dresden-inf-lat/evee',
    'github:rudof-project/rudof',
    'url:https://www.postgresql.org/docs/18/functions-admin.html',
    'url:https://www.postgresql.org/docs/18/sql-set-transaction.html',
]

CROSS_AXIS = {
    'url:https://www.postgresql.org/docs/18/sql-createtable.html': {'epcis', PLUGIN},
    'url:https://bioq.bio/docs': {'agentic-vault', 'node-pg-defense', 'agentic-vault-decision-router', PLUGIN},
    'url:https://astroq.ai3discovery.com/docs': {'agentic-vault', 'node-pg-defense', 'agentic-vault-decision-router', PLUGIN},
}

ALIASES = {
    'https://pypi.org/project/pyoxigraph/': 'github:oxigraph/oxigraph',
    'https://pypi.org/project/shacl/': 'github:pwin/semopssystem',
}


class SemanticCrosscheckV0550Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.snap = cls.catalog['snapshots'][PLUGIN]
        cls.sources = {s['id']: s for s in cls.catalog['sources']}

    def setUp(self):
        if self.snap['version'] != VERSION:
            self.skipTest('The v0.55.0 registration applies to the Semantic Crosscheck v0.55.0 pin.')

    def test_snapshot_and_every_sxc_row_pin_the_v0550_commit(self):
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

    def test_all_18_new_sources_have_unique_procedural_artwork(self):
        self.assertEqual(len(NEW), 18)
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
                self.assertGreaterEqual(by_sid[sid]['index'], 661)
                self.assertTrue((ROOT / by_sid[sid]['output']).is_file())

    def test_cross_axis_sources_gain_semantic_crosscheck_uses(self):
        for sid, expected_plugins in CROSS_AXIS.items():
            with self.subTest(source=sid):
                plugins = {u['plugin'] for u in self.sources[sid]['uses']}
                self.assertLessEqual(expected_plugins, plugins)
                sxc_use = next(u for u in self.sources[sid]['uses'] if u['plugin'] == PLUGIN)
                self.assertTrue(sxc_use['evidence'])

    def test_new_aliases_resolve_to_registered_works(self):
        for address, sid in ALIASES.items():
            with self.subTest(address=address):
                result = find_matches(self.catalog, address)
                self.assertEqual(result['status'], 'known')
                self.assertEqual([m['id'] for m in result['matches']], [sid])


if __name__ == '__main__':
    unittest.main()
