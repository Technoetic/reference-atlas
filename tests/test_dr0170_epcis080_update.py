import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import find_matches, repository, validate_catalog
from update_dr0170_epcis080_references import prepare

DR = 'decision-router'
EPCIS = 'epcis'
DR_COMMIT = '478a600ec16af1cc2cf3994b9384cd22c35446d8'  # repinned by v0.22.0 sync
EPCIS_COMMIT = '7ee3667c3e3603af1e9d9d3623c64fab82a69e7f'  # repinned by v0.13.0 sync
DR_COUNTS = (78, 30, 15, 2, 125, 214, 26)
EPCIS_COUNTS = (20, 29, 24, 14, 87, 102, 20)  # shared +1: semantic v0.64.0 cites axionMultiPhysics

HYDRA_PDF = 'url:https://r2cdn.perplexity.ai/research/perplexity-hydra-1.pdf'
HYDRA_REPO = 'github:perplexityai/hydra'
VIA_ALIGN = 'github:anthropics/via-align'

NEW = {
    HYDRA_PDF: dict(kind='paper', index=762, label='GROUP MEAN REWARD',
                    slug='card-762-group-mean-reward.webp',
                    uses={DR: {'docs/references.md': 147, 'docs/deviations.md': 522},
                          EPCIS: {'docs/references.md': 40}}),
    HYDRA_REPO: dict(kind='project', index=763, label='BUDGET MILESTONES',
                     slug='card-763-budget-milestones.webp',
                     uses={DR: {'docs/references.md': 148},
                           EPCIS: {'docs/references.md': 40}}),
}


class DecisionRouterV0170EpcisV080Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))
        cls.sources = {s['id']: s for s in cls.catalog['sources']}
        cls.art = {a['sourceId']: a for a in json.loads(
            (ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))['assets']}

    def test_pins_and_counts(self):
        for plugin, version, commit, repo, counts in (
            (DR, 'v0.22.0', DR_COMMIT, 'decision-router', DR_COUNTS),
            (EPCIS, 'v0.13.0', EPCIS_COMMIT, 'epcis-cbv', EPCIS_COUNTS),
        ):
            with self.subTest(plugin=plugin):
                snap = self.catalog['snapshots'][plugin]
                self.assertEqual((snap['version'], snap['commit']), (version, commit))
                self.assertEqual(repository(plugin), repo)
                self.assertEqual(snap['url'].replace('/EPCIS-CBV/', '/epcis-cbv/'), f'https://github.com/Technoetic/{repo}/tree/{commit}')
                prefix = f'https://github.com/Technoetic/{repo}/blob/{commit}/'
                rows = 0
                for source in self.catalog['sources']:
                    for use in source['uses']:
                        if use['plugin'] != plugin:
                            continue
                        for row in use['evidence']:
                            rows += 1
                            self.assertTrue(row['url'].replace('/EPCIS-CBV/', '/epcis-cbv/').startswith(prefix), (source['id'], row['url']))
                got = self.catalog['countsByPlugin'][plugin]
                self.assertEqual(rows, got['citations'])
                self.assertEqual(
                    (got['paper'], got['project'], got['article'], got['format'],
                     got['total'], got['citations'], got['shared']),
                    counts,
                )

    def test_hydra_sources_share_two_uses_with_dedicated_procedural_artwork(self):
        for sid, spec in NEW.items():
            with self.subTest(source=sid):
                source = self.sources[sid]
                self.assertEqual(source['kind'], spec['kind'])
                self.assertEqual([(u['plugin'], u['role']) for u in source['uses']],
                                 [(DR, 'reference'), (EPCIS, 'reference')])
                for use in source['uses']:
                    commit = DR_COMMIT if use['plugin'] == DR else EPCIS_COMMIT
                    repo = 'decision-router' if use['plugin'] == DR else 'epcis-cbv'
                    found = {row['file']: row['line'] for row in use['evidence']}
                    self.assertEqual(found, spec['uses'][use['plugin']])
                    for row in use['evidence']:
                        self.assertEqual(
                            row['url'].replace('/EPCIS-CBV/', '/epcis-cbv/'),
                            f'https://github.com/Technoetic/{repo}/blob/{commit}/{row["file"]}#L{row["line"]}')
                self.assertIn('v0.17.0', source['note'])
                self.assertIn('v0.8.0', source['note'])
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'known')
                card = self.art[sid]
                self.assertEqual(card['generationMode'], 'procedural 3D')
                self.assertEqual((card['index'], card['label'], card['output']),
                                 (spec['index'], spec['label'], 'media/cards/' + spec['slug']))
                self.assertEqual(card['dimensions'], [960, 640])
                self.assertEqual(card['generationReferenceUrls'], [source['url']])
                self.assertEqual(card['currentEvidenceUrls'],
                                 [e['url'] for u in source['uses'] for e in u['evidence']])
                self.assertEqual(hashlib.sha256((ROOT / card['output']).read_bytes()).hexdigest(), card['sha256'])
                self.assertEqual(sum(a['sha256'] == card['sha256'] for a in self.art.values()), 1)

    def test_hydra_sub_page_urls_resolve_to_their_repository(self):
        for url, sid in (
            ('https://github.com/perplexityai/hydra/blob/main/src/step_budget.rs', HYDRA_REPO),
            ('https://github.com/anthropics/via-align/blob/main/METHODS.md', VIA_ALIGN),
            ('https://github.com/anthropics/via-align/blob/main/README.md', VIA_ALIGN),
        ):
            result = find_matches(self.catalog, url)
            self.assertEqual(result['status'], 'known')
            self.assertEqual([item['id'] for item in result['matches']], [sid])

    def test_via_align_gains_decision_router_and_epcis_uses(self):
        source = self.sources[VIA_ALIGN]
        self.assertEqual([(u['plugin'], u['role']) for u in source['uses']],
                         [('node-pg-defense', 'reference'), (DR, 'reference'),
                          (EPCIS, 'reference'), ('agentic-vault', 'reference')])
        uses = {u['plugin']: {r['file']: r['line'] for r in u['evidence']} for u in source['uses']}
        self.assertEqual(uses[DR], {'docs/references.md': 149, 'docs/deviations.md': 528})
        self.assertEqual(uses[EPCIS], {'docs/references.md': 41})
        self.assertIn('v0.17.0', source['note'])
        self.assertIn('v0.8.0', source['note'])
        card = self.art[VIA_ALIGN]
        self.assertEqual(len(card['generationEvidenceUrls']), 2)
        self.assertEqual(card['currentEvidenceUrls'],
                         [e['url'] for u in source['uses'] for e in u['evidence']])

    def test_previous_pins_left_the_active_snapshots(self):
        registry = (ROOT / 'data/registry.source.json').read_text(encoding='utf8')
        for old in ('fb98af9f244b8580a02c7428bc2265266fd28843',
                    'd102aa993f8d60d86b72ee90d2f880173763b641'):
            self.assertNotIn(old, registry)

    def test_migration_rejects_reapplying_to_an_updated_snapshot(self):
        registry = json.loads((ROOT / 'data/registry.source.json').read_bytes())
        with self.assertRaisesRegex(ValueError, 'Expected'):
            prepare(registry, {}, lambda *_: self.fail('must validate the starting snapshot first'))


if __name__ == '__main__':
    unittest.main()
