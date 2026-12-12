"""Exercise displayed identifiers and the public release ledger."""
from copy import deepcopy
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from reference_identity import canonical_key, find_matches, validate_catalog
from release_history import changes


class DiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8')))

    def test_all_identifiers_round_trip(self):
        for source in self.catalog['sources']:
            for key in [source['id'], *source['keys']]:
                result = find_matches(self.catalog, key)
                self.assertEqual(result['status'], 'possible' if key.startswith('name:') else 'known', key)
                self.assertIn(source, result['matches'], key)
            if source.get('sourceLinkType') == 'citation':
                self.assertEqual(find_matches(self.catalog, source['url'])['status'], 'possible')

    def test_reject_malformed_keys(self):
        for key in ['url:javascript:input', 'url:foo', 'github:../foo', 'github:a/b/branch', 'github:@/foo', 'name:']:
            self.assertIsNone(canonical_key(key), key)

    def test_no_unpinned_history(self):
        catalog = deepcopy(self.catalog)
        entry = next(row for s in catalog['sources'] for use in s['uses']
                     for row in use['evidence'] if row.get('historical'))
        self.assertRaises(ValueError, validate_catalog, {**catalog, 'historicalSnapshots': {}})
        future = deepcopy(catalog)
        future['historicalSnapshots']['agentic-vault'][0]['version'] = 'v99.1.0'
        for source in future['sources']:
            for use in source['uses']:
                for row in use['evidence']:
                    if row.get('historical'):
                        row['version'] = 'v99.1.0'
        self.assertRaises(ValueError, validate_catalog, future)
        entry['version'] = 'v99.1.0'
        self.assertRaises(ValueError, validate_catalog, catalog)
        del entry['historical']
        self.assertRaises(ValueError, validate_catalog, catalog)

    def test_ledger_compares_sets_not_net_growth_and_deduplicates_same_revision(self):
        old = {'updatedAt': '2026-03-01T17:00:00Z', 'snapshots': {'semantic-crosscheck': {'version': 'v1.0.0'}},
               'sources': [{'id': 'one', 'kind': 'paper'}]}
        latest = deepcopy(old)
        latest['snapshots']['semantic-crosscheck']['version'] = 'v1.0.1'
        latest['sources'][0]['id'] = 'two'
        latest['sources'].append({'id':'draft', 'kind':'research-name'})
        self.assertEqual(changes([latest,latest,old]), [{
            'date':'2026-03-02', 'versions':{'semantic-crosscheck':['v1.0.0','v1.0.1']},
            'added':['two'], 'removed':1, 'total':1
        }])

    def test_scheduled_jobs_use_immutable_actions_and_protected_promotion(self):
        for path in (ROOT / '.github/workflows').glob('*.yml'):
            for pin in re.findall(r'uses:\s*([^\s]+)',path.read_text(encoding='utf8')):
                self.assertRegex(pin,r'^[\w/-]+@[a-f0-9]{40}$')
        workflow=(ROOT / '.github/workflows/pages.yml').read_text(encoding='utf8')
        self.assertIn('needs: build',workflow.split('  promote:\n',1)[1].split('  deploy:\n')[0])
        self.assertIn('force=false',workflow)
        self.assertIn('github-actions[bot]',workflow)
        self.assertIn('gh workflow run pages.yml --ref main --repo',workflow)
