import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog
from update_npd0270_references import PLUGIN, prepare
from update_npd0300_references import AFTER as CURRENT

NPD = 'node-pg-defense'
COMMIT = '7bbb17b50ec08d6c8cf1fda53f72e74cd0b3c77a'
NPD_COUNTS = (51, 60, 90, 43, 244, 325, 47)
CATALOG_COUNTS = (831, 1642)  # +1 source / +7 citations from agentic-vault v0.85.0 sync
REFERENCE_SHIFT = 18  # New evidence guidance precedes the unchanged v0.27 section.

NEW = {
    'url:https://eprint.iacr.org/2026/1147': (767, 'HYBRID SPAN', 9),
    'url:https://eprint.iacr.org/2025/1956': (768, 'SHUFFLED LEAK', 10),
    'url:https://eprint.iacr.org/2024/1522': (769, 'ABORTED SPIRAL', 11),
    'url:https://eprint.iacr.org/2025/2025': (770, 'SIX CHECKPOINTS', 12),
    'url:https://www.postgresql.org/support/security/CVE-2026-19385': (771, 'OVERFULL STACK', 17),
}

EXISTING_ROWS = {
    'url:https://bioq.bio/docs': {19},
    'url:https://astroq.ai3discovery.com/docs': {19},
    'url:https://openssl-library.org/news/vulnerabilities-3.5': {16},
    'url:https://knvd.krcert.or.kr/info/cve': {16},
    'github:brianc/node-postgres': {13, 14, 15, 18},
    'url:https://www.postgresql.org/about/news/postgresql-186-1711-1615-1519-1424-and-19-beta-3-released-3365': {17},
}


class NodePgDefenseV0270Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def test_pin_and_counts(self):
        snap = self.catalog['snapshots'][NPD]
        self.assertEqual((snap['version'], snap['commit']), CURRENT)
        self.assertEqual(snap['commit'], COMMIT)
        self.assertEqual(repository(NPD), 'node-pg-defense')
        self.assertEqual(snap['url'], f'https://github.com/Technoetic/node-pg-defense/tree/{COMMIT}')
        prefix = f'https://github.com/Technoetic/node-pg-defense/blob/{COMMIT}/'
        rows = 0
        for source in self.catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != NPD:
                    continue
                for row in use['evidence']:
                    rows += 1
                    self.assertTrue(row['url'].startswith(prefix), (source['id'], row['url']))
        got = self.catalog['countsByPlugin'][NPD]
        self.assertEqual(rows, got['citations'])
        self.assertEqual(
            (got['paper'], got['project'], got['article'], got['format'],
             got['total'], got['citations'], got['shared']),
            NPD_COUNTS,
        )
        legacy = [row for row in self.catalog['sources'] if any(use['plugin'] != 'bqa' for use in row['uses'])]
        citations = sum(len(use['evidence']) for row in legacy for use in row['uses'] if use['plugin'] != 'bqa')
        self.assertEqual((len(legacy), citations), CATALOG_COUNTS)

    def test_new_sources_have_cited_evidence_and_dedicated_procedural_artwork(self):
        self.assertEqual(len(NEW), 5)
        for sid, (index, label, line) in NEW.items():
            with self.subTest(source=sid):
                source = self.sources[sid]
                self.assertEqual([(u['plugin'], u['role']) for u in source['uses']],
                                 [(NPD, 'reference')])
                rows = source['uses'][0]['evidence']
                self.assertEqual([(r['file'], r['line']) for r in rows],
                                 [('docs/references.md', line + REFERENCE_SHIFT)])
                self.assertIn('v0.27.0', source['note'])
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')
                card = self.art[sid]
                self.assertEqual(card['generationMode'], 'procedural 3D')
                self.assertEqual((card['index'], card['label']), (index, label))
                self.assertEqual(card['dimensions'], [960, 640])
                self.assertEqual(card['output'],
                                 f'media/cards/card-{index}-{label.lower().replace(" ", "-")}.webp')
                self.assertEqual(card['generationReferenceUrls'], [source['url']])
                self.assertEqual(card['currentEvidenceUrls'], [r['url'] for r in rows])
                self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(),
                                 card['sha256'])
                self.assertEqual(sum(a['sha256'] == card['sha256'] for a in self.art.values()), 1)
        indices = [self.art[sid]['index'] for sid in NEW]
        self.assertEqual(sorted(indices), [767, 768, 769, 770, 771])

    def test_existing_sources_gain_the_new_rows_and_keys(self):
        for sid, lines in EXISTING_ROWS.items():
            with self.subTest(source=sid):
                use = next(u for u in self.sources[sid]['uses'] if u['plugin'] == NPD)
                found = {(r['file'], r['line']) for r in use['evidence']}
                for line in lines:
                    self.assertIn(('docs/references.md', line + REFERENCE_SHIFT), found)
                self.assertIn('v0.27.0', self.sources[sid]['note'])
        for url in ('https://bioq.bio/static/openapi.json', 'https://astroq.us/openapi.json',
                    'https://openssl-library.org/news/secadv/20261117.txt',
                    'https://openssl-library.org/news/secadv/20261124.txt',
                    'https://github.com/brianc/node-postgres/pull/3746',
                    'https://github.com/brianc/node-postgres/issues/3651'):
            with self.subTest(url=url):
                self.assertEqual(find_matches(self.catalog, url)['status'], 'known')

    def test_previous_pin_left_the_active_snapshot(self):
        registry = (ROOT / 'data/registry.source.json').read_text(encoding='utf8')
        self.assertNotIn('69d0e858a4cd9dc6f7b60bc6284da9fc139b8c21', registry)

    def test_migration_rejects_reapplying_to_an_updated_snapshot(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        with self.assertRaisesRegex(ValueError, 'Expected the pinned'):
            prepare(registry, lambda *_: self.fail('must validate the starting snapshot first'))


if __name__ == '__main__':
    unittest.main()
