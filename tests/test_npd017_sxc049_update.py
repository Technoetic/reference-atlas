"""Verify Reference Atlas pinning for node-pg-defense v0.17.0 and semantic-crosscheck v0.49.0."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class AppliedNpd017Sxc049Tests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf-8'))
        self.sources = {s['id']: s for s in self.catalog['sources']}

    def test_snapshots_pin_exact_published_commits(self):
        for plugin in ('node-pg-defense', 'semantic-crosscheck'):
            snap = self.catalog['snapshots'][plugin]
            self.assertRegex(snap['commit'], r'^[a-f0-9]{40}$')
            self.assertEqual(snap['url'], f"https://github.com/Technoetic/{plugin}/tree/{snap['commit']}")

    def test_new_node_pg_defense_sources_registered_with_bound_citations(self):
        expected_npd = [
            'url:https://nodejs.org/en/blog/vulnerability/december-2026-security-releases',
            'url:https://eprint.iacr.org/2023/1933',
            'url:https://eprint.iacr.org/2020/1525',
            'url:https://www.rfc-editor.org/info/rfc10082',
            'url:https://eprint.iacr.org/2026/2414',
            'url:https://www.rfc-editor.org/info/rfc9846',
            'url:https://www.rfc-editor.org/info/rfc9909',
            'url:https://www.rfc-editor.org/info/rfc9814',
            'url:https://www.rfc-editor.org/info/rfc9882',
            'url:https://www.nsa.gov/Cybersecurity/Quantum',
            'url:https://www.rfc-editor.org/info/rfc10073',
            'url:https://www.rfc-editor.org/info/rfc10042',
        ]
        for sid in expected_npd:
            with self.subTest(source=sid):
                entry = self.sources[sid]
                use = next(u for u in entry['uses'] if u['plugin'] == 'node-pg-defense')
                self.assertTrue(use['evidence'])
                for row in use['evidence']:
                    self.assertEqual(row['file'], 'docs/references.md')
                    self.assertIn(self.catalog['snapshots']['node-pg-defense']['commit'], row['url'])
                    self.assertLessEqual(len(row['excerpt']), 220)

    def test_new_semantic_crosscheck_sources_registered_with_bound_citations(self):
        expected_sxc = [
            ('arxiv:1806.04649', 'docs/releases/v0.49.0.md'),
            ('arxiv:1910.07820', 'docs/releases/v0.49.0.md'),
            ('arxiv:2610.03447', 'docs/releases/v0.49.0.md'),
            ('arxiv:2602.19363', 'docs/releases/v0.49.0.md'),
            ('arxiv:2412.10544', 'docs/releases/v0.49.0.md'),
            ('github:ontop/ontop', 'docs/releases/v0.48.0.md'),
            ('github:rdflib/pyshacl', 'docs/releases/v0.48.0.md'),
            ('github:liveontologies/elk-reasoner', 'docs/releases/v0.48.0.md'),
            ('doi:10.4018/ijswis.2014040102', 'docs/releases/v0.48.0.md'),
            ('github:sdm-tib/trav-shacl', 'docs/releases/v0.48.0.md'),
            ('github:rdf-ext/shacl-engine', 'docs/releases/v0.48.0.md'),
        ]
        for sid, rel_file in expected_sxc:
            with self.subTest(source=sid):
                entry = self.sources[sid]
                use = next(u for u in entry['uses'] if u['plugin'] == 'semantic-crosscheck')
                self.assertTrue(use['evidence'])
                self.assertIn(rel_file, {row['file'] for row in use['evidence']})
                for row in use['evidence']:
                    self.assertIn(self.catalog['snapshots']['semantic-crosscheck']['commit'], row['url'])
                    self.assertLessEqual(len(row['excerpt']), 220)

    def test_bioq_and_astroq_promoted_to_shared_and_differentiated(self):
        for sid in ('url:https://bioq.bio/docs', 'url:https://astroq.ai3discovery.com/docs'):
            entry = self.sources[sid]
            plugins = {u['plugin'] for u in entry['uses']}
            # The three original axes stay; Decision Router v0.11.0 also cites both pages.
            self.assertLessEqual({'agentic-vault', 'semantic-crosscheck', 'node-pg-defense'}, plugins)
            self.assertLessEqual(plugins, {'agentic-vault', 'semantic-crosscheck', 'node-pg-defense',
                                           'agentic-vault-decision-router'})
            self.assertIn('v0.49.0', entry['note'])
            self.assertIn('v0.17.0', entry['note'])
        openssl = self.sources['url:https://openssl-library.org/news/vulnerabilities-3.5']
        self.assertIn('CVE-2026-84786', openssl['note'])


if __name__ == '__main__':
    unittest.main()
