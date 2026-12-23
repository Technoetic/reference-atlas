import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog

SHA = '7ee3667c3e3603af1e9d9d3623c64fab82a69e7f'  # repinned by v0.13.0 sync
PREFIX = f'https://github.com/Technoetic/EPCIS-CBV/blob/{SHA}/'
ADDED = {
    'github:astra-project/astra-spec': (797, 'SINGLE FAULT', 2),  # second epcis row added by v0.12.0
    'url:https://www.anthropic.com/research/progress-on-flashprove': (798, 'SEALED RULES', 1),
    'github:cloudspannerecosystem/spannercg': (799, 'BLAST RADIUS', 1),
}


class EpcisV0100Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.data['sources']}
        cls.cards = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def test_pin_and_counts(self):
        snap = self.data['snapshots']['epcis']
        self.assertEqual((snap['version'], snap['commit']), ('v0.13.0', SHA))
        rows = [row for s in self.sources.values() for u in s['uses']
                if u['plugin'] == 'epcis' for row in u['evidence']]
        self.assertEqual(len(rows), 102)
        for row in rows:
            self.assertTrue(row['url'].startswith(PREFIX), row['url'])
        metrics = self.data['countsByPlugin']['epcis']
        self.assertEqual([metrics[x] for x in ('paper', 'project', 'article', 'format', 'total', 'shared')],
                         [20, 29, 24, 14, 87, 18 + int('bqa' in self.data['snapshots'])])

    def test_new_sources_have_cards_and_evidence(self):
        for sid, (index, label, evidence_rows) in ADDED.items():
            with self.subTest(sid=sid):
                source = self.sources[sid]
                uses = [u for u in source['uses'] if u['plugin'] == 'epcis']
                self.assertEqual(len(uses), 1)
                self.assertEqual(len(uses[0]['evidence']), evidence_rows)
                for row in uses[0]['evidence']:
                    self.assertTrue(row['url'].startswith(PREFIX + 'docs/references.md#L'))
                self.assertIn('v0.10.0', source['note'])
                card = self.cards[sid]
                self.assertEqual((card['index'], card['label']), (index, label))
                self.assertEqual(card['dimensions'], [960, 640])
                self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(),
                                 card['sha256'])
                self.assertEqual(find_matches(self.data, source['url'])['status'], 'known')


if __name__ == '__main__':
    unittest.main()
