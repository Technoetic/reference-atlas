"""The EPCIS & CBV release keeps historical references and adds independently addressable evidence."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, validate_catalog
import update_epcis090_references as update

SHA = '6f8512dc0a84ed0c1792c4d334e17f6c29a38825'  # repinned by v0.14.1 sync
PREFIX = f'https://github.com/Technoetic/EPCIS-CBV/blob/{SHA}/'
PINNED = {
    'arxiv:1609.03065': 123,
    'url:https://bioq.bio/docs': 132,
    'url:https://astroq.ai3discovery.com/docs': 133,
    'url:https://ref.gs1.org/standards/epcis/2.0.1': 134,
    'url:https://ref.gs1.org/standards/cbv/2.0.0': 136,
}
ADDED = [
    ('doi:10.1145/1559845.1559901', 119),
    ('arxiv:2007.08615', 120),
    ('doi:10.1016/j.eswa.2020.113287', 121),
    ('doi:10.1155/2014/535690', 122),
    ('arxiv:1207.5578', 124),
    ('arxiv:2510.19610', 125),
    ('doi:10.3233/sw-180310', 126),
    ('github:openlineage/openlineage', 127),
    ('github:iitdbgroup/pug', 128),
    ('github:ift-gftc/opentraceability', 129),
    ('github:dagrejs/graphlib', 130),
    ('github:lightkurve/lightkurve', 131),
    ('url:https://ref.gs1.org/guidelines/epcis-cbv/2.0.0', 135),
    ('url:https://service.unece.org/trade/uncefact/vocabulary/rec20', 137),
    ('github:mgh128/unitunity', 137),
    ('github:qudt/qudt-public-repo', 138),
    ('url:https://qudt.org/vocab/unit/V.html', 138),
]


class EpcisV090Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_bytes()))
        cls.sources = {s['id']: s for s in cls.data['sources']}
        manifest = json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_bytes())
        cls.cards = {card['sourceId']: card for card in manifest['assets']}

    def use(self, sid):
        uses = [u for u in self.sources[sid]['uses'] if u['plugin'] == 'epcis']
        self.assertEqual(len(uses), 1)
        return uses[0]

    def test_all_sources_and_citations_are_pinned(self):
        snap = self.data['snapshots']['epcis']
        self.assertEqual((snap['version'], snap['commit']), ('v0.14.1', SHA))
        rows = [row for s in self.sources.values() for u in s['uses']
                if u['plugin'] == 'epcis' for row in u['evidence']]
        self.assertEqual(len(rows), 114)
        for row in rows:
            self.assertEqual(row['url'], f"{PREFIX}{row['file']}#L{row['line']}")
        metrics = self.data['countsByPlugin']['epcis']
        self.assertEqual([metrics[x] for x in ('paper', 'project', 'article', 'format', 'total', 'shared')],
                         [24, 30, 24, 19, 97, 19 + int('bqa' in self.data['snapshots'])])

    def test_existing_uses_and_canonical_paper_aliases_survive(self):
        for sid, line in PINNED.items():
            urls = {r['url'] for r in self.use(sid)['evidence']}
            self.assertIn(f'{PREFIX}docs/references.md#L{line}', urls)
            self.assertIn('v0.9.0', self.sources[sid]['note'])
        for key in ('url:https://bioq.bio/docs', 'url:https://astroq.ai3discovery.com/docs'):
            self.assertEqual({u['plugin'] for u in self.sources[key]['uses']}, set(self.data['snapshots']) - {'bqa'})
        self.assertEqual({u['plugin'] for u in self.sources['arxiv:1609.03065']['uses']},
                         {'epcis', 'semantic-crosscheck'})
        for url in ('https://doi.org/10.1088/0004-637X/764/2/167', 'https://arxiv.org/abs/1207.5578v2',
                    'https://doi.org/10.1093/mnras/staf1842', 'https://github.com/Lightkurve/lightkurve.git'):
            self.assertEqual(find_matches(self.data, url)['status'], 'known', url)

    def test_new_cards_match_source_and_published_evidence(self):
        for index, (sid, line) in enumerate(ADDED, 772):
            with self.subTest(sid=sid):
                use = self.use(sid)
                self.assertEqual(use['role'], 'background' if sid == 'arxiv:1207.5578' else 'reference')
                url = f'{PREFIX}docs/references.md#L{line}'
                expected_urls = [url, f'{PREFIX}docs/references.md#L193'] if sid == 'github:qudt/qudt-public-repo' else [url]
                self.assertEqual([e['url'] for e in use['evidence']], expected_urls)
                card = self.cards[sid]
                self.assertEqual((card['index'], card['title']), (index, self.sources[sid]['title']))
                self.assertEqual(card['currentEvidenceUrls'], expected_urls)
                self.assertEqual(card['dimensions'], [960, 640])
                self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(), card['sha256'])

    def test_update_rejects_wrong_snapshot_and_ambiguous_evidence(self):
        with self.assertRaisesRegex(ValueError, 'v0.8.0'):
            update.prepare(self.data, None)
        lines = ['<a id="evidence-v090"></a>', '| [test](https://example.org) |']
        self.assertEqual(update.evidence(lambda _: lines, 'https://example.org')['line'], 2)
        with self.assertRaisesRegex(ValueError, 'Expected one'):
            update.evidence(lambda _: lines + lines[1:], 'https://example.org')


if __name__ == '__main__':
    unittest.main()
