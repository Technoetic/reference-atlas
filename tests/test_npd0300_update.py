"""Validate Node PG Defense evidence links independently of the migration logic."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
from update_npd0300_references import AFTER, BEFORE, PLUGIN, prepare

CARDS = [
    'url:https://nodejs.org/api/crypto.html',
    'github:dsse-lf/dsse',
    'github:secure-systems-lab/go-securesystemslib',
    'github:sigstore/sigstore-js',
    'url:https://www.usenix.org/conference/usenixsecurity19/presentation/torres-arias',
    'github:in-toto/attestation',
    'url:https://pages.nist.gov/800-63-4/sp800-63b.html',
    'url:https://theupdateframework.github.io/papers/survivable-key-compromise-ccs2010.pdf',
    'url:https://theupdateframework.io/docs/security',
    'url:https://nodejs.org/api/sqlite.html',
    'url:https://www.sqlite.org/lang_transaction.html',
    'url:https://www.sqlite.org/atomiccommit.html',
    'url:https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/nikitin',
]
ALIASES = {
    'https://csrc.nist.gov/pubs/fips/204/final': 'url:https://csrc.nist.gov/publications/detail/fips/204/final',
    'https://github.com/secure-systems-lab/dsse': 'github:dsse-lf/dsse',
    'https://doi.org/10.6028/NIST.SP.800-63B-4': CARDS[6],
    'https://csrc.nist.gov/pubs/sp/800/63/b/4/final': CARDS[6],
    'https://doi.org/10.1145/1866307.1866315': CARDS[7],
    'https://nodejs.org/docs/latest-v24.x/api/crypto.html': CARDS[0],
}


class NodeEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['index']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())['assets']}

    def test_release_and_all_citations(self):
        snap = self.catalog['snapshots'][PLUGIN]
        self.assertEqual((snap['version'], snap['commit']), AFTER)
        rows = [(s['id'], r) for s in self.sources.values() for u in s['uses'] if u['plugin'] == PLUGIN
                for r in u['evidence']]
        self.assertEqual(len(rows), 325)
        self.assertEqual(len({sid for sid, _ in rows}), 244)
        self.assertEqual(len({(sid, r['url']) for sid, r in rows}), len(rows))
        for _, row in rows:
            self.assertEqual(row['url'], f'https://github.com/Technoetic/{PLUGIN}/blob/{AFTER[1]}/'
                                         f'{row["file"]}#L{row["line"]}')
            self.assertNotIn(BEFORE[1], row['url'])

    def test_disjoint_artwork_for_each_added_identity(self):
        for index, sid in enumerate(CARDS, 806):
            with self.subTest(index=index):
                source = self.sources[sid]
                use, = source['uses']
                self.assertEqual(use['plugin'], PLUGIN)
                self.assertEqual(use['role'], 'background' if index == 818 else 'reference')
                self.assertEqual(len(use['evidence']), {806: 3, 807: 2, 811: 2}.get(index, 1))
                card = self.art[index]
                self.assertEqual(card['sourceId'], sid)
                self.assertEqual(card['generationReferenceUrls'], [source['url']])
                self.assertEqual(card['dimensions'], [960, 640])
                self.assertEqual(card['generationMode'], 'procedural 3D')
                self.assertEqual(card['generationEvidenceUrls'], [r['url'] for r in use['evidence']])
                self.assertEqual(card['currentEvidenceUrls'], card['generationEvidenceUrls'])
                self.assertEqual(card['sha256'], hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest())
                self.assertEqual(sum(a['sha256'] == card['sha256'] for a in self.art.values()), 1)

    def test_aliases_and_earlier_evidence_designs(self):
        for url, expected in ALIASES.items():
            result = find_matches(self.catalog, url)
            self.assertEqual(result['status'], 'known')
            self.assertEqual([s['id'] for s in result['matches']], [expected])
        for index, role in ((797, 'reference'), (798, 'background'), (800, 'reference'), (803, 'reference')):
            source = self.sources[self.art[index]['sourceId']]
            use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
            self.assertEqual(use['role'], role)
            self.assertEqual(len(use['evidence']), 1)
            self.assertEqual(use['evidence'][0]['file'],
                             'docs/evidence-file-verification.md' if index == 803 else 'docs/report-comparison.md')
            self.assertIn(use['evidence'][0]['url'], self.art[index]['currentEvidenceUrls'])
            self.assertNotIn(use['evidence'][0]['url'], self.art[index]['generationEvidenceUrls'])

    def test_prevents_double_import(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        with self.assertRaisesRegex(ValueError, 'Expected Node PG Defense'):
            prepare(registry, lambda _: self.fail('check source snapshot before reading upstream'))


if __name__ == '__main__':
    unittest.main()
