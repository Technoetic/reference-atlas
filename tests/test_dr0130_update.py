import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog

PLUGIN = 'agentic-vault-decision-router'
COMMIT = '0e7ffc98e79afed364adbaff1eb764a8b5b15ca2'
COUNTS = (71, 24, 12, 2, 109, 171)

NEW = {
    'doi:10.1287/opre.2021.2135': 'docs/deviations.md',
    'url:https://scikit-learn.org/1.8/modules/calibration.html': 'docs/deviations.md',
    'github:betacal/python': 'docs/deviations.md',
    'url:https://pypi.org/project/dcurves/0.0.3': 'docs/deviations.md',
    'github:st-tech/zr-obp': 'docs/deviations.md',
    'github:gostevehoward/confseq': 'docs/deviations.md',
    'arxiv:1211.0025': 'docs/deviations.md',
    'arxiv:1511.00213': 'docs/deviations.md',
    'github:ip200/venn-abers': 'docs/references.md',
    'github:ptocca/vennabers': 'docs/references.md',
    'arxiv:2011.10124': 'docs/deviations.md',
    'arxiv:2611.05835': 'docs/deviations.md',
    'arxiv:2610.11074': 'docs/references.md',
    'github:aangelopoulos/ltt': 'docs/references.md',
    'github:scikit-learn-contrib/mapie': 'docs/references.md',
    'arxiv:1710.04087': 'docs/deviations.md',
    'arxiv:2112.12777': 'docs/deviations.md',
    'github:varir/scikit-hubness': 'docs/deviations.md',
    'arxiv:2203.03532': 'docs/deviations.md',
    'arxiv:2105.01714': 'docs/references.md',
    'arxiv:2307.16895': 'docs/references.md',
    'arxiv:2106.00170': 'docs/references.md',
    'github:online-ml/river': 'docs/references.md',
    'arxiv:1507.02646': 'docs/deviations.md',
    'arxiv:1612.01205': 'docs/deviations.md',
    'arxiv:2102.09540': 'docs/deviations.md',
    'arxiv:2210.10768': 'docs/deviations.md',
    'github:vowpalwabbit/estimators': 'docs/references.md',
}

EXISTING = {
    'arxiv:2110.01052': 2,
    'doi:10.1214/23-sts894': 2,
    'url:https://bioq.bio/docs': 6,
    'url:https://astroq.ai3discovery.com/docs': 10,
}

ALIASES = {
    'https://bioq.bio/llms-full.txt': 'url:https://bioq.bio/docs',
    'https://astroq.us/docs#post-controls-sample': 'url:https://astroq.ai3discovery.com/docs',
    'https://astroq.us/docs#get-revisit': 'url:https://astroq.ai3discovery.com/docs',
    'https://astroq.us/docs#get-ready': 'url:https://astroq.ai3discovery.com/docs',
}


class DecisionRouterV0130Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.snap = cls.catalog['snapshots'].get(PLUGIN)
        cls.sources = {s['id']: s for s in cls.catalog['sources']}

    def setUp(self):
        if not self.snap or self.snap['version'] != 'v0.13.0':
            self.skipTest('The v0.13.0 registration applies to the Decision Router v0.13.0 pin.')

    def test_snapshot_and_every_router_row_pin_the_v0130_commit(self):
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
            (counts['paper'], counts['project'], counts['article'], counts['format'], counts['total'], counts['citations']),
            COUNTS,
        )

    def test_new_sources_have_one_router_use_and_unique_artwork(self):
        art = json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))
        by_sid = {a['sourceId']: a for a in art['assets']}
        for sid, document in NEW.items():
            with self.subTest(source=sid):
                source = self.sources[sid]
                self.assertEqual([u['plugin'] for u in source['uses']], [PLUGIN])
                files = {row['file'] for row in source['uses'][0]['evidence']}
                self.assertIn(document, files)
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')
                self.assertIn(sid, by_sid)
                self.assertTrue((ROOT / by_sid[sid]['output']).is_file())

    def test_cross_axis_sources_gain_router_uses(self):
        for sid, rows in EXISTING.items():
            with self.subTest(source=sid):
                uses = [u for u in self.sources[sid]['uses'] if u['plugin'] == PLUGIN]
                self.assertEqual(len(uses), 1)
                self.assertEqual(len(uses[0]['evidence']), rows)
                self.assertGreater(len(self.sources[sid]['uses']), 1)

    def test_new_aliases_resolve_to_registered_works(self):
        for address, sid in ALIASES.items():
            with self.subTest(address=address):
                result = find_matches(self.catalog, address)
                self.assertEqual(result['status'], 'known')
                self.assertEqual([m['id'] for m in result['matches']], [sid])


if __name__ == '__main__':
    unittest.main()
