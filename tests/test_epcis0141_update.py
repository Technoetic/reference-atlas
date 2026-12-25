import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
import update_epcis0141_references as update

SHA = '6f8512dc0a84ed0c1792c4d334e17f6c29a38825'
PRIOR_SHA = '7ee3667c3e3603af1e9d9d3623c64fab82a69e7f'
PREFIX = f'https://github.com/Technoetic/EPCIS-CBV/blob/{SHA}/'

NEW_SOURCES = {
    'url:https://www.rfc-editor.org/rfc/rfc8785': ('format', 191),
    'url:https://www.w3.org/TR/vc-data-integrity': ('format', 191),
    'url:https://www.w3.org/TR/vc-di-eddsa': ('format', 191),
    'url:https://www.rfc-editor.org/rfc/rfc9943': ('format', 192),
    'url:https://www.rfc-editor.org/rfc/rfc9942': ('format', 192),
    'arxiv:1509.07267': ('paper', 193),
    'github:ucum-org/ucum': ('project', 193),
    'arxiv:2312.08817': ('paper', 194),
    'arxiv:2110.08205': ('paper', 194),
    'arxiv:1304.6616': ('paper', 195),
}

ADDED_USES = {
    'url:https://bioq.bio/docs': 196,
    'github:qudt/qudt-public-repo': 193,
}


class EpcisV0141Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.data['sources']}

    def test_pin_and_counts(self):
        snap = self.data['snapshots']['epcis']
        self.assertEqual((snap['version'], snap['commit']), ('v0.14.1', SHA))
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/EPCIS-CBV/tree/{SHA}')
        rows = [row for s in self.sources.values() for u in s['uses']
                if u['plugin'] == 'epcis' for row in u['evidence']]
        self.assertEqual(len(rows), 114)
        for row in rows:
            self.assertEqual(row['url'], f"{PREFIX}{row['file']}#L{row['line']}")
        metrics = self.data['countsByPlugin']['epcis']
        self.assertEqual([metrics[x] for x in ('paper', 'project', 'article', 'format', 'total', 'shared')],
                         [24, 30, 24, 19, 97, 20])

    def test_new_sources_and_aliases_resolve_cleanly(self):
        for sid, (kind, line) in NEW_SOURCES.items():
            with self.subTest(sid=sid):
                source = self.sources[sid]
                self.assertEqual(source['kind'], kind)
                self.assertEqual([(u['plugin'], u['role']) for u in source['uses']],
                                 [('epcis', 'reference')])
                rows = source['uses'][0]['evidence']
                self.assertEqual([(r['file'], r['line']) for r in rows],
                                 [('docs/references.md', line)])
                self.assertEqual(find_matches(self.data, source['url'])['status'], 'known')
        # VOUnits secondary URL resolves to the same arxiv:1509.07267 record.
        vounits = find_matches(self.data, 'https://www.ivoa.net/documents/VOUnits/')
        self.assertEqual(vounits['status'], 'known')
        self.assertEqual(vounits['matches'][0]['id'], 'arxiv:1509.07267')

    def test_existing_sources_gain_v0140_evidence(self):
        for sid, line in ADDED_USES.items():
            with self.subTest(sid=sid):
                use = next(u for u in self.sources[sid]['uses'] if u['plugin'] == 'epcis')
                urls = [r['url'] for r in use['evidence']]
                self.assertIn(f'{PREFIX}docs/references.md#L{line}', urls)
                self.assertIn('v0.14.0', self.sources[sid]['note'])

    def test_prior_pin_left_the_registry_and_migration_rejects_repeat(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        self.assertNotIn(PRIOR_SHA, json.dumps(registry))
        with self.assertRaisesRegex(ValueError, 'Expected epcis v0.13.0'):
            update.prepare(registry, {'epcis': SHA},
                           lambda *_: self.fail('must validate the starting snapshot first'))


if __name__ == '__main__':
    unittest.main()
