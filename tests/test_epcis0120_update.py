import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
import update_epcis0120_references as update

SHA = '7ee3667c3e3603af1e9d9d3623c64fab82a69e7f'  # repinned by v0.13.0 sync
PRIOR_SHA = '5488a86f78fd122c10cfdc77cb3953ff3be71b72'
PREFIX = f'https://github.com/Technoetic/EPCIS-CBV/blob/{SHA}/'
NEW_SOURCE = 'url:https://untp.unece.org/docs/design-patterns/ChainOfCustody'
# Existing sources that gained an epcis use (or a second epcis row) in
# v0.11.0/v0.12.0, with the exact docs/references.md lines now pinned.
ADDED_USES = {
    'url:https://math.mit.edu/~drew/openai-bsd': [160],
    'github:openai/math': [162],
    'github:astra-project/astra-spec': [149, 172],
}
# The only repinned citations whose line moved, both in docs/cbv.md.
MOVED = {
    'url:https://ref.gs1.org/standards/tds/2.3.0': [('docs/references.md', 49), ('docs/cbv.md', 219)],
    'url:https://semiceu.github.io/Core-Business-Vocabulary/releases/2.3.0':
        [('docs/references.md', 68), ('docs/cbv.md', 261)],
}


class EpcisV0120Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.data['sources']}

    def epcis_use(self, sid):
        uses = [u for u in self.sources[sid]['uses'] if u['plugin'] == 'epcis']
        self.assertEqual(len(uses), 1)
        return uses[0]

    def test_pin_and_counts(self):
        snap = self.data['snapshots']['epcis']
        self.assertEqual((snap['version'], snap['commit']), ('v0.13.0', SHA))
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/EPCIS-CBV/tree/{SHA}')
        rows = [row for s in self.sources.values() for u in s['uses']
                if u['plugin'] == 'epcis' for row in u['evidence']]
        self.assertEqual(len(rows), 102)
        for row in rows:
            self.assertEqual(row['url'], f"{PREFIX}{row['file']}#L{row['line']}")
        metrics = self.data['countsByPlugin']['epcis']
        self.assertEqual([metrics[x] for x in ('paper', 'project', 'article', 'format', 'total', 'shared')],
                          [20, 29, 24, 14, 87, 18 + int('bqa' in self.data['snapshots'])])

    def test_new_source_has_cited_evidence(self):
        source = self.sources[NEW_SOURCE]
        self.assertEqual(source['kind'], 'article')
        self.assertEqual(source['title'], 'UNTP Chain of Custody')
        self.assertEqual([(u['plugin'], u['role']) for u in source['uses']],
                         [('epcis', 'reference')])
        rows = self.epcis_use(NEW_SOURCE)['evidence']
        self.assertEqual([(r['file'], r['line']) for r in rows],
                         [('docs/references.md', 171)])
        self.assertIn('v0.12.0', source['note'])
        self.assertEqual(find_matches(self.data, source['url'])['status'], 'known')

    def test_existing_sources_gain_epcis_uses(self):
        for sid, lines in ADDED_USES.items():
            with self.subTest(sid=sid):
                use = self.epcis_use(sid)
                self.assertEqual(use['role'], 'reference')
                self.assertEqual([r['line'] for r in use['evidence']], lines)
                for row in use['evidence']:
                    self.assertEqual(row['file'], 'docs/references.md')
                    self.assertEqual(row['url'], f'{PREFIX}docs/references.md#L{row["line"]}')
                self.assertEqual(find_matches(self.data, self.sources[sid]['url'])['status'], 'known')

    def test_moved_citations_follow_the_new_pin(self):
        for sid, locations in MOVED.items():
            with self.subTest(sid=sid):
                rows = self.epcis_use(sid)['evidence']
                self.assertEqual([(r['file'], r['line']) for r in rows], locations)

    def test_prior_pin_left_the_registry_and_migration_rejects_repeat(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        self.assertNotIn(PRIOR_SHA, json.dumps(registry))
        with self.assertRaisesRegex(ValueError, 'Expected epcis v0.10.0'):
            update.prepare(registry, {'epcis': SHA},
                           lambda *_: self.fail('must validate the starting snapshot first'))


if __name__ == '__main__':
    unittest.main()
