import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog

PLUGIN = 'agentic-vault-decision-router'

# Sources first cited by Decision Router v0.7.0 to v0.11.0 and registered with the v0.11.0 pin
# (scripts/update_dr0110_references.py), with the router document each must cite.
NEW = {
    'arxiv:2603.22455': 'docs/references.md',
    'arxiv:2611.21384': 'docs/references.md',
    'arxiv:2402.19313': 'docs/references.md',
    'arxiv:2602.10178': 'docs/references.md',
    'arxiv:2611.24324': 'docs/references.md',
    'arxiv:2508.21141': 'docs/references.md',
    'arxiv:2610.23249': 'docs/references.md',
    'arxiv:2510.02554': 'docs/references.md',
    'doi:10.1145/3143561': 'docs/deviations.md',
    'doi:10.1002/sim.8086': 'docs/deviations.md',
    'arxiv:2608.00183': 'docs/deviations.md',
    'arxiv:2510.00202': 'docs/deviations.md',
    'github:routeworks/routerarena': 'docs/references.md',
    'url:https://docs.python.org/3/library/random.html': 'docs/references.md',
    'arxiv:2604.00136': 'docs/deviations.md',
    'arxiv:2210.11934': 'docs/deviations.md',
    'github:gitleaks/gitleaks': 'THIRD_PARTY_NOTICES.md',
    'github:yelp/detect-secrets': 'THIRD_PARTY_NOTICES.md',
    'arxiv:2509.04664': 'README.md',
    'arxiv:2407.18370': 'docs/deviations.md',
    'arxiv:2605.27752': 'docs/deviations.md',
    'url:https://peps.python.org/pep-0578': 'docs/deviations.md',
    'doi:10.1016/j.cosrev.2010.09.009': 'docs/deviations.md',
    'doi:10.21105/joss.01891': 'docs/deviations.md',
    'arxiv:2504.19793': 'docs/references.md',
    'arxiv:2506.08837': 'docs/references.md',
    'arxiv:2608.09140': 'docs/references.md',
    'arxiv:2601.07206': 'docs/references.md',
    'arxiv:2611.34112': 'docs/references.md',
    # Cited as arXiv:astro-ph/0405033; keyed by DOI because old-style arXiv identifiers are not parsed.
    'doi:10.1103/physrevlett.93.211301': 'docs/references.md',
}
# Existing cross-axis sources that gained a router use, with the number of router rows.
EXISTING = {
    'arxiv:2510.09023': 3,
    'arxiv:2612.11578': 3,
    'github:google-research/symmetric-q-stability-lean': 2,
    'arxiv:2503.01747': 1,
    'url:https://bioq.bio/docs': 4,
    'url:https://astroq.ai3discovery.com/docs': 4,
}
# Other addresses of registered works (an address the router cites, an anchor on one, or a preprint).
ALIASES = {
    'https://www.unicode.org/reports/tr39/tr39-34.html': 'url:https://www.unicode.org/reports/tr39',
    'https://bioq.bio/mcp.md#dependency': 'url:https://bioq.bio/docs',
    'https://astroq.us/docs#get-object': 'url:https://astroq.ai3discovery.com/docs',
    'https://arxiv.org/abs/1712.03198': 'doi:10.1002/sim.8086',
}


class DecisionRouterV0110Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.snap = cls.catalog['snapshots'].get(PLUGIN)
        cls.sources = {s['id']: s for s in cls.catalog['sources']}

    def setUp(self):
        if not self.snap or self.snap['version'] != 'v0.11.0':
            self.skipTest('The v0.11.0 registration applies to the Decision Router v0.11.0 pin.')

    def test_snapshot_and_every_router_row_pin_the_release_commit(self):
        commit = COMMIT
        self.assertEqual(self.snap['commit'], commit)
        self.assertEqual(self.snap['url'], f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
        prefix = f'https://github.com/Technoetic/{PLUGIN}/blob/{commit}/'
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
            (counts['paper'], counts['project'], counts['article'], counts['format'], counts['total'], counts['citations']),
            COUNTS,
        )

    def test_new_sources_have_one_router_use_citing_their_document(self):
        for sid, document in NEW.items():
            with self.subTest(source=sid):
                source = self.sources[sid]
                self.assertEqual([u['plugin'] for u in source['uses']], [PLUGIN])
                files = {row['file'] for row in source['uses'][0]['evidence']}
                self.assertIn(document, files)
                self.assertIn('Decision Router v0.11.0', source['note'])
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')

    def test_cross_axis_sources_gain_a_router_use(self):
        for sid, rows in EXISTING.items():
            with self.subTest(source=sid):
                uses = [u for u in self.sources[sid]['uses'] if u['plugin'] == PLUGIN]
                self.assertEqual(len(uses), 1)
                self.assertEqual(len(uses[0]['evidence']), rows)
                self.assertGreater(len(self.sources[sid]['uses']), 1)
                self.assertIn('Decision Router v0.11.0', self.sources[sid]['note'])

    def test_other_addresses_resolve_to_the_registered_work(self):
        for address, sid in ALIASES.items():
            with self.subTest(address=address):
                result = find_matches(self.catalog, address)
                self.assertEqual(result['status'], 'known')
                self.assertEqual([m['id'] for m in result['matches']], [sid])


COMMIT = 'f69cdcf21087f74dadaa9693620acb1fbf329185'
COUNTS = (53, 13, 11, 2, 79, 113)

if __name__ == '__main__':
    unittest.main()
