"""Add the semantic-crosscheck v0.46.0 (Survey of Surveys DR3) source and repin the v0.45.0 citations.

The +1 source is a paper with no commissioned card artwork yet; registering it must leave the
text-fallback rule intact. The +2 citations (release note, changelog) are mapped 1:1.
"""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import update_sxc0460_references as updater  # noqa: E402

PRIOR, NEW, AV, NPD = 'a' * 40, 'b' * 40, 'c' * 40, 'd' * 40
PREFIX = 'https://github.com/Technoetic/semantic-crosscheck/blob/'
SOI = 'arxiv:2110.09316'
DR3 = 'arxiv:2611.07936'
RELEASE = updater.RELEASE
CHANGELOG = updater.CHANGELOG
SOI_RELEASE = '### 0.46.0'
TRIAGE = 'docs/disagreement-triage.md'
TRIAGE_LINE = ('each other when no instrument is the reference (Survey of Surveys, arXiv '
               '[2110.09316](https://arxiv.org/abs/2110.09316); the same idea underlies')
TRIAGE_100 = TRIAGE_LINE.replace('2110.09316', '2110.0100')
PRIOR_ROW = ('each other when no instrument is the reference (Survey of Surveys, arXiv '
             '[2110.09316](https://arxiv.org/abs/2110.09316); the same idea underlies')
DR3_LINE = ('Survey of Surveys Data Release 3 (arXiv [2611.07936](https://arxiv.org/abs/2611.07936), '
            'submitted 2026-11-05):')
CHANGE_LINE = ('the three-cornered hat (Survey of Surveys, arXiv 2110.09316). This release takes the '
               'other half from Survey of Surveys Data Release 3 (arXiv 2611.07936).')
CHANGE_XX = CHANGE_LINE.replace('2110.09316', '2601.0001')
CHANGE_2059 = ('the three-cornered hat (Survey of Surveys, arXiv 2110.2059). This release takes the '
               'other half from Survey of Surveys Data Release 3 (arXiv 2611.07936).')
SOI_OLD_ROW = ('each other when no instrument is the reference (Survey of Surveys, arXiv '
               '[2110.09316](https://arxiv.org/abs/2110.09316); the same idea underlies')


def fixture():
    av = {'file': 'README.md', 'line': 1, 'url': 'https://github.com/Technoetic/agentic-vault/blob/'
                                                  + AV + '/README.md#L1', 'excerpt': 'Agentic-vault use.'}
    prior = {'file': TRIAGE, 'line': 2, 'url': PREFIX + PRIOR + '/' + TRIAGE + '#L2', 'excerpt': TRIAGE_LINE}
    dr3 = {'file': CHANGELOG, 'line': 2,
           'url': PREFIX + PRIOR + '/' + CHANGELOG + '#L2',
           'excerpt': CHANGE_XX}
    # The source's v0.45.0 row keeps its own pin text; v0.46.0 only extends the note.
    sources = [
        {'id': SOI, 'kind': 'paper', 'title': 'Survey of Surveys I', 'url': 'https://arxiv.org/abs/2110.09316',
         'year': 2021, 'keys': [SOI], 'aliases': [], 'tags': ['검증'], 'note': 'Prior note.',
         'uses': [{'plugin': 'semantic-crosscheck', 'role': 'reference',
                   'evidence': [dict(prior), dict(dr3)]}]},
        {'id': 'github:example/prior', 'kind': 'project', 'title': 'Prior', 'url': 'https://github.com/example/prior',
         'year': None, 'keys': ['github:example/prior'], 'aliases': [], 'tags': [], 'note': 'Kept.',
         'uses': [{'plugin': 'agentic-vault', 'role': 'reference', 'evidence': [av]}]},
    ]
    registry = {'schemaVersion': 1, 'updatedAt': 'before', 'sources': sources, 'snapshots': {
        'agentic-vault': {'name': 'Agentic Vault', 'version': 'v0.68.0', 'commit': AV},
        'node-pg-defense': {'name': 'Node PG Defense', 'version': 'v0.14.0', 'commit': NPD},
        'semantic-crosscheck': {'name': 'Semantic Crosscheck', 'version': 'v0.45.0', 'commit': 'e26716e14ebb4661071dc3445e6d48dada9f844e'}}}
    art = {'count': 1, 'assets': [{'sourceId': 'github:example/prior', 'prompt': 'Unique prompt.',
                                   'sha256': 'image-hash', 'generationEvidenceUrls': [av['url'], prior['url']],
                                   'evidenceUrls': [av['url'], prior['url']],
                                   'currentEvidenceUrls': [av['url'], prior['url']]}]}
    texts = {
        'README.md': ['Agentic-vault use.'],
        TRIAGE: ['## 1', TRIAGE_LINE],
        RELEASE: ['# v0.46.0', '## Why', DR3_LINE, SOI_OLD_ROW, '## References',
                  '- Differentiation: 2110.09316 (already cited), 2611.07936 (new).'],
        CHANGELOG: ['# Changelog', CHANGE_XX, CHANGE_LINE],
    }
    return registry, art, texts


class PrepareTests(unittest.TestCase):
    def prepare(self, registry, art, texts, commit=NEW):
        def read_lines(file):
            if file not in texts:
                raise LookupError(file)
            return texts[file]
        with mock.patch.object(updater, 'datetime', wraps=updater.datetime):
            return updater.prepare(registry, art, commit, read_lines)

    def test_keeps_inputs_untouched_and_repins_every_sxc_row(self):
        registry, art, texts = fixture()
        before = copy.deepcopy((registry, art))
        revised, images, report = self.prepare(registry, art, dict(texts))
        expected = copy.deepcopy(before)
        self.assertEqual(art['assets'][0]['prompt'], expected[1]['assets'][0]['prompt'])
        self.assertEqual(art['assets'][0]['sha256'], expected[1]['assets'][0]['sha256'])
        self.assertEqual(art['assets'][0]['generationEvidenceUrls'][0],
                         expected[1]['assets'][0]['generationEvidenceUrls'][0])
        soi_before = expected[0]['sources'][0]
        soi_after = registry['sources'][0]
        self.assertTrue(soi_after['note'].startswith(soi_before['note']))
        self.assertEqual(soi_after['aliases'], soi_before['aliases'])
        self.assertEqual(registry['sources'][1], expected[0]['sources'][1])
        self.assertEqual(registry['snapshots'].keys(), expected[0]['snapshots'].keys())
        # The applied registry gains one source and a new updatedAt; nothing older is rewritten.
        self.assertEqual([s['id'] for s in registry['sources']][-1:], [DR3])
        self.assertNotEqual(registry['updatedAt'], expected[0]['updatedAt'])
        self.assertEqual(report['rebound'], 2)
        for source in revised['sources']:
            for use in source['uses']:
                if use['plugin'] != 'semantic-crosscheck':
                    continue
                for row in use['evidence']:
                    self.assertEqual(row['url'], f"{PREFIX}{NEW}/{row['file']}#L{row['line']}")
        soi = next(s for s in revised['sources'] if s['id'] == SOI)
        rows = soi['uses'][0]['evidence']
        self.assertEqual([r['file'] for r in rows], [TRIAGE, CHANGELOG, RELEASE, CHANGELOG])
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]['line'], 2)
        self.assertEqual(rows[2]['line'], 4)
        self.assertTrue(soi['note'].startswith('Prior note. '))
        self.assertEqual(report['updated_existing'], {SOI: 2})
        self.assertEqual(report['added'], {DR3: 1})
        self.assertEqual(set(images['assets'][0]['generationEvidenceUrls']),
                         {images['assets'][0]['generationEvidenceUrls'][0], PREFIX + NEW + '/' + TRIAGE + '#L2'})
        self.assertEqual(images['assets'][0]['prompt'], 'Unique prompt.')

    def test_new_source_carries_its_identity_and_one_reference_row(self):
        revised, _, _ = self.prepare(*fixture())
        dr3 = next(s for s in revised['sources'] if s['id'] == DR3)
        self.assertEqual(dr3['kind'], 'paper')
        self.assertEqual(dr3['year'], 2026)
        self.assertEqual(dr3['url'], 'https://arxiv.org/abs/2611.07936')
        self.assertEqual(dr3['keys'], [DR3])
        self.assertEqual(len(dr3['uses']), 1)
        self.assertEqual(dr3['uses'][0]['plugin'], 'semantic-crosscheck')
        self.assertEqual(dr3['uses'][0]['role'], 'reference')
        self.assertEqual([r['line'] for r in dr3['uses'][0]['evidence']], [3])
        self.assertEqual(dr3['uses'][0]['evidence'][0]['excerpt'], DR3_LINE)
        self.assertIn('no code, data or results are copied.', dr3['note'])
        self.assertIn('2110.09316', dr3['note'])
        self.assertEqual(revised['snapshots']['semantic-crosscheck'],
                         {'name': 'Semantic Crosscheck', 'version': 'v0.46.0', 'commit': NEW,
                          'url': 'https://github.com/Technoetic/semantic-crosscheck/tree/' + NEW})
        self.assertEqual(revised['snapshots']['node-pg-defense']['version'], 'v0.14.0')

    def test_citations_must_be_single_lines(self):
        cases = {
            '2110 release': (RELEASE, SOI, 'arXiv [2110.09316](https://arxiv.org/abs/2110.09316)'),
            '2110 changelog': (CHANGELOG, SOI, 'arXiv 2110.09316'),
            '2611 release': (RELEASE, DR3, 'arXiv [2611.07936](https://arxiv.org/abs/2611.07936)'),
        }
        for name, (file, label, needle) in cases.items():
            with self.subTest(name):
                texts = dict(fixture()[2])
                texts[file] = texts[file] + [needle]
                registry, art, _ = fixture()
                with self.assertRaisesRegex(ValueError, 'Expected one citation of ' + label):
                    self.prepare(registry, art, texts)
        # The 2110 row repins by fragment match; the 2611 anchor sits on a line that also carries
        # the 2110 row's pin rotation, so the search reports 0 lines there.
        registry, art, texts = fixture()
        texts[RELEASE] = ['# v0.46.0', '## Why', DR3_LINE, SOI_OLD_ROW, SOI_OLD_ROW,
                          DR3_LINE.replace('Data Release 3 ', 'Data Release 3: ')]
        with self.assertRaisesRegex(ValueError, r'found 2'):
            self.prepare(registry, art, texts)

    def test_baseline_and_sibling_snapshots_are_enforced(self):
        for plugin, version in (('agentic-vault', 'v0.67.0'), ('node-pg-defense', 'v0.12.1'),
                                ('semantic-crosscheck', 'v0.44.0')):
            registry, art, texts = fixture()
            registry['snapshots'][plugin]['version'] = version
            with self.subTest(plugin=plugin), self.assertRaises(ValueError):
                self.prepare(registry, art, texts)

    def test_an_already_registered_source_is_refused(self):
        registry, art, texts = fixture()
        registry['sources'][1]['keys'].append(DR3)
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.prepare(registry, art, texts)

    def test_second_apply_over_the_same_commit_reports_the_duplicate_anchor(self):
        revised, images, report = self.prepare(*fixture())
        self.assertEqual(report["added"], {DR3: 1})
        revised["snapshots"]["semantic-crosscheck"].update(version="v0.45.0", commit="e26716e14ebb4661071dc3445e6d48dada9f844e")
        texts = fixture()[2]
        texts[RELEASE] = texts[RELEASE] + [SOI_OLD_ROW, DR3_LINE]
        with self.assertRaisesRegex(ValueError, "found 2"):
            self.prepare(revised, images, texts)

    def test_artwork_block_is_unchanged_apart_from_pins(self):
        revised_registry, images, _ = self.prepare(*fixture())
        self.assertEqual(revised_registry['sources'][0]['uses'][0]['evidence'][:2][0]['file'], TRIAGE)
        self.assertEqual(images['count'], 1)
        self.assertEqual({a['sourceId'] for a in images['assets']}, {'github:example/prior'})


class AppliedCatalogTests(unittest.TestCase):
    def test_applied_catalog_publishes_the_new_source_and_keeps_the_old_pin_history(self):
        catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf-8'))
        snapshot = catalog['snapshots']['semantic-crosscheck']
        self.assertRegex(snapshot['version'], r'^v\d+\.\d+\.\d+$')
        self.assertRegex(snapshot['commit'], r'^[0-9a-f]{40}$')
        sources = {s['id']: s for s in catalog['sources']}
        dr3 = sources[DR3]
        self.assertEqual(dr3['kind'], 'paper')
        self.assertEqual(dr3['year'], 2026)
        self.assertEqual(dr3['title'], 'Survey of Surveys Data Release 3. Homogenised stellar parameters '
                                      'across nine spectroscopic surveys')
        use = next(u for u in dr3['uses'] if u['plugin'] == 'semantic-crosscheck')
        self.assertEqual(use['role'], 'reference')
        self.assertTrue(use['evidence'])
        for row in use['evidence']:
            self.assertEqual(row['file'], RELEASE)
            self.assertIn(snapshot['commit'], row['url'])
            self.assertIn('2611.07936', row['excerpt'])
        soi = sources[SOI]
        soi_files = {row['file'] for u in soi['uses'] if u['plugin'] == 'semantic-crosscheck'
                     for row in u['evidence']}
        self.assertEqual(soi_files, {TRIAGE, 'docs/releases/v0.45.0.md', RELEASE, CHANGELOG})
        self.assertIn('v0.46.0', soi['note'])
        expected_sxc_citations = {'v0.55.0': 331, 'v0.56.0': 338, 'v0.57.0': 354, 'v0.59.0': 360, 'v0.60.0': 370, 'v0.64.0': 400, 'v0.65.0': 405}.get(snapshot['version'], 285)
        self.assertEqual(catalog['countsByPlugin']['semantic-crosscheck']['citations'], expected_sxc_citations)


if __name__ == '__main__':
    unittest.main()
