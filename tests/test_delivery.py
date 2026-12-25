import json
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_catalog import merge_sources, metrics
from reference_identity import repository

# AV paper, project+format, article, catalog sources, catalog citations.
EXPECTED_COVERAGE={
    ('v0.40.1','v0.19.1'):(42,33,0,102,165),
    ('v0.41.0','v0.19.1'):(42,34,1,104,169),
    ('v0.41.0','v0.20.0'):(42,34,1,104,173),
    ('v0.42.0','v0.20.0'):(44,37,1,109,181),
    ('v0.43.0','v0.20.0'):(50,49,5,131,233),
    ('v0.43.0','v0.21.0'):(50,49,5,137,246),
    ('v0.43.0','v0.21.1'):(50,49,5,137,246),
    ('v0.44.0','v0.21.1'):(53,49,5,140,250),
    ('v0.45.0','v0.21.1'):(56,50,5,144,256),
    ('v0.45.1','v0.21.1'):(56,50,5,144,256),
    ('v0.46.0','v0.21.1'):(56,53,5,147,264),
    ('v0.47.0','v0.21.1'):(56,53,7,149,269),
    ('v0.47.0','v0.24.0'):(56,53,7,153,277),
    ('v0.48.0','v0.24.0'):(56,56,18,167,303),
    ('v0.49.0','v0.24.0'):(56,57,18,168,308),
    ('v0.50.0','v0.24.0'):(56,57,22,172,316),
    ('v0.50.0','v0.27.0'):(56,57,22,178,326),
    ('v0.51.0','v0.27.0'):(56,57,24,180,328),
    ('v0.52.0','v0.27.0'):(60,57,29,189,343),
    ('v0.52.0','v0.28.0'):(60,57,29,190,350),
    ('v0.52.1','v0.28.0'):(60,57,29,190,350),
    ('v0.53.0','v0.28.0'):(62,60,29,195,359),
    ('v0.53.0','v0.29.0'):(62,60,29,195,359),
    ('v0.53.0','v0.30.0'):(62,60,29,196,362),
    ('v0.54.0','v0.30.0'):(62,62,29,197,367),
    ('v0.54.0','v0.31.0'):(62,62,29,205,390),
    ('v0.54.1','v0.31.0'):(64,64,29,209,399),
    ('v0.54.1','v0.31.1'):(64,64,29,220,428),
    ('v0.54.1','v0.32.0'):(64,64,29,227,446),
    ('v0.56.0','v0.32.0'):(64,66,29,229,450),
    ('v0.56.0','v0.33.0'):(64,66,29,229,453),
    ('v0.57.0','v0.33.0'):(64,67,29,230,455),
    ('v0.57.0','v0.34.0'):(64,67,29,233,463),
    ('v0.58.0','v0.34.0'):(70,67,29,239,475),
    ('v0.58.0','v0.35.0'):(70,67,29,245,488),
    ('v0.59.0','v0.35.0'):(70,68,29,246,491),
    ('v0.59.0','v0.36.0'):(70,68,29,246,494),
    ('v0.60.0','v0.36.0'):(74,69,29,251,506),
    ('v0.60.0','v0.36.0','v0.2.0+docs'):(74,69,29,268,527),
    ('v0.60.0','v0.36.0','v0.3.0'):(74,69,29,268,552),
    ('v0.60.0','v0.37.0','v0.3.0'):(74,69,29,276,577),
    ('v0.61.0','v0.37.0','v0.3.0'):(82,71,32,286,610),
    ('v0.61.0','v0.37.0','v0.4.0'):(82,71,32,321,645),
    ('v0.62.0','v0.38.0','v0.5.0'):(82,72,32,322,655),
    ('v0.63.0','v0.38.0','v0.5.0'):(88,73,35,332,685),
    ('v0.63.0','v0.39.0','v0.5.0'):(88,73,35,344,700),
    ('v0.64.0','v0.39.0','v0.5.0'):(91,74,42,355,732),
    ('v0.65.0','v0.39.0','v0.5.0'):(91,75,42,356,736),
    ('v0.65.0','v0.39.0','v0.7.0'):(91,75,42,362,742),
    ('v0.65.0','v0.40.0','v0.7.0'):(91,75,42,367,747),
    ('v0.66.0','v0.40.0','v0.7.0'):(92,76,42,369,755),
    ('v0.66.0','v0.41.0','v0.8.0'):(92,76,42,370,761),
    ('v0.67.0','v0.41.0','v0.8.0'):(94,76,52,382,810),
    ('v0.67.0','v0.42.0','v0.8.0'):(94,76,52,388,820),
    ('v0.67.0','v0.43.0','v0.8.0'):(94,76,52,389,822),
    ('v0.68.0','v0.43.0','v0.8.0'):(94,77,52,389,825),
    ('v0.68.0','v0.43.0','v0.11.0'):(94,77,52,411,856),
    ('v0.68.0','v0.43.0','v0.12.1'):(94,77,52,414,859),
    ('v0.68.0','v0.44.0','v0.12.1'):(94,77,52,416,861),
    ('v0.68.0','v0.45.0','v0.12.1'):(94,77,52,418,866),
    ('v0.68.0','v0.45.0','v0.14.0'):(94,77,52,419,867),
    ('v0.68.0','v0.46.0','v0.14.0'):(94,77,52,420,870),
    ('v0.68.0','v0.46.0','v0.15.1'):(94,77,52,433,885),
    ('v0.68.0','v0.46.0','v0.15.1','v0.2.1'):(94,77,52,438,899),
    ('v0.68.0','v0.49.0','v0.17.0','v0.2.1'):(94,77,52,461,928),
    ('v0.68.0','v0.49.0','v0.17.0','v0.3.0'):(94,77,52,485,957),
    ('v0.68.0','v0.49.0','v0.17.0','v0.4.0'):(94,77,52,485,957),
    ('v0.74.0','v0.51.0','v0.19.0','v0.6.0'):(105,78,56,515,1010),
    ('v0.75.0','v0.51.0','v0.19.0','v0.6.0'):(106,79,57,518,1014),
    ('v0.75.0','v0.52.0','v0.19.0','v0.6.0'):(106,79,57,519,1023),
    ('v0.76.0','v0.52.0','v0.19.0','v0.6.0'):(112,80,58,527,1038),
    ('v0.76.0','v0.52.0','v0.19.0','v0.11.0'):(112,80,58,557,1103),
    ('v0.76.0','v0.52.0','v0.19.0','v0.11.0','v0.2.0'):(112,80,58,592,1147),
    ('v0.76.0','v0.52.0','v0.19.0','v0.13.0','v0.2.0'):(112,80,58,620,1205),
    ('v0.76.0','v0.52.0','v0.23.0','v0.13.0','v0.4.0'):(112,80,58,663,1278),
    ('v0.76.0','v0.55.0','v0.23.0','v0.13.0','v0.4.0'):(112,80,58,681,1324),
    ('v0.76.0','v0.55.0','v0.23.0','v0.14.0','v0.4.0'):(112,80,58,686,1336),
    ('v0.76.0','v0.55.0','v0.24.0','v0.14.0','v0.6.0'):(112,80,58,719,1390),
    ('v0.80.0','v0.56.0','v0.24.0','v0.14.0','v0.6.0'):(122,80,58,731,1418),
    ('v0.81.0','v0.56.0','v0.24.0','v0.14.0','v0.6.0'):(122,81,58,732,1423),
    ('v0.81.0','v0.56.0','v0.24.0','v0.15.0','v0.6.0'):(122,81,58,732,1423),
    ('v0.81.0','v0.56.0','v0.25.0','v0.15.0','v0.6.0'):(122,81,58,744,1438),
    ('v0.81.0','v0.56.0','v0.25.0','v0.15.0','v0.7.0'):(122,81,58,747,1441),
    ('v0.81.0','v0.56.0','v0.25.0','v0.16.0','v0.7.0'):(122,81,58,748,1444),
    ('v0.81.0','v0.57.0','v0.25.0','v0.16.0','v0.7.0'):(122,81,58,758,1460),
    ('v0.82.0','v0.57.0','v0.25.0','v0.16.0','v0.7.0'):(124,83,59,763,1473),
    ('v0.82.0','v0.57.0','v0.26.0','v0.16.0','v0.7.0'):(124,83,59,764,1475),
    ('v0.82.0','v0.57.0','v0.26.0','v0.17.0','v0.8.0'):(124,83,59,766,1483),
    ('v0.82.0','v0.59.0','v0.26.0','v0.17.0','v0.8.0'):(124,83,59,768,1489),
    ('v0.82.0','v0.59.0','v0.26.0','v0.18.1','v0.8.0'):(124,83,59,769,1491),
    ('v0.82.0','v0.59.0','v0.27.0','v0.18.1','v0.8.0'):(124,83,59,774,1505),
    ('v0.82.0','v0.59.0','v0.27.0','v0.18.1','v0.9.0'):(124,83,59,791,1527),
    ('v0.82.0','v0.60.0','v0.27.0','v0.18.1','v0.9.0'):(124,83,59,799,1537),
    ('v0.82.0','v0.60.0','v0.27.0','v0.18.1','v0.10.0'):(124,83,59,802,1540),
    ('v0.82.0','v0.60.0','v0.27.0','v0.19.0','v0.10.0'):(124,83,59,804,1555),
    ('v0.83.0','v0.60.0','v0.27.0','v0.19.0','v0.10.0'):(126,86,61,805,1572),
    ('v0.84.0','v0.60.0','v0.27.0','v0.19.0','v0.10.0'):(126,87,62,807,1580),
    ('v0.84.0','v0.60.0','v0.27.0','v0.20.0','v0.10.0'):(126,87,62,808,1584),
    ('v0.84.0','v0.60.0','v0.27.0','v0.21.0','v0.10.0'):(126,87,62,808,1586),
    ('v0.84.0','v0.60.0','v0.27.0','v0.22.0','v0.10.0'):(126,87,62,808,1586),
    ('v0.84.0','v0.60.0','v0.27.0','v0.22.0','v0.12.0'):(126,87,62,809,1590),
    ('v0.84.0','v0.60.0','v0.30.0','v0.22.0','v0.12.0'):(126,87,62,822,1617),
    ('v0.84.0','v0.60.0','v0.30.0','v0.22.0','v0.13.0'):(126,87,62,823,1618),
    ('v0.84.0','v0.64.0','v0.30.0','v0.22.0','v0.13.0'):(126,87,62,843,1649),
    ('v0.85.0','v0.64.0','v0.30.0','v0.22.0','v0.13.0'):(126,88,63,844,1656),
    ('v0.85.0','v0.64.0','v0.30.0','v0.22.0','v0.14.1'):(126,88,63,854,1668),
    ('v0.85.0','v0.65.0','v0.30.0','v0.22.0','v0.14.1'):(126,88,63,856,1673),
}

class DeliveryTests(unittest.TestCase):
    def test_workflow_actions_are_full_immutable_commits(self):
        text=(ROOT/'.github/workflows/pages.yml').read_text(encoding='utf8')
        pins=re.findall(r'uses:\s*([^\s]+)',text)
        self.assertEqual(len(pins),4)
        for pin in pins:self.assertRegex(pin,r'^[A-Za-z0-9_/-]+@[0-9a-f]{40}$')

    def test_registry_counts_have_not_lost_pinned_plugin_coverage(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        audited = merge_sources(registry['sources'])
        withheld = [s for s in audited if s['kind'] == 'research-name']
        # Dead-link exclusions leave the public catalog but stay in the audit registry, so pinned
        # coverage below is counted over published plus excluded sources.
        excluded_ids = {entry['id'] for entry in json.loads((ROOT / 'data/excluded-sources.json').read_text(encoding='utf8'))['sources']}
        retired = [s for s in audited if s['id'] in excluded_ids]
        self.assertEqual(catalog['sources'], [s for s in audited if s['kind'] != 'research-name' and s['id'] not in excluded_ids])

        def coverage(plugin):
            rows = [s for s in catalog['sources'] + retired if any(u['plugin'] == plugin for u in s['uses'])]
            counts = metrics(rows)
            counts['citations'] = sum(len(u['evidence']) for s in rows for u in s['uses'] if u['plugin'] == plugin)
            return counts
        self.assertEqual(catalog['counts']['total'], len(catalog['sources']))
        self.assertEqual(catalog['counts'], metrics(catalog['sources']))
        for plugin, counts in catalog['countsByPlugin'].items():
            source_count = sum(any(use['plugin'] == plugin for use in source['uses']) for source in catalog['sources'])
            uses = [use for source in catalog['sources'] for use in source['uses'] if use['plugin'] == plugin]
            self.assertEqual(counts['total'], source_count)
            self.assertEqual(counts['citations'], sum(len(use['evidence']) for use in uses))
        has_npd='node-pg-defense' in catalog['snapshots']
        axes = ('agentic-vault', 'semantic-crosscheck', 'node-pg-defense', 'decision-router', 'epcis')
        versions = tuple(catalog['snapshots'][plugin]['version'] for plugin in axes if plugin in catalog['snapshots'])
        self.assertEqual(set(catalog['countsByPlugin']), set(catalog['snapshots']))
        # A pin-only refresh can advance any axis without adding a record.
        # Require exact counts for curated milestones and the last baseline for pin-only updates.
        baseline=('v0.82.0','v0.57.0','v0.26.0','v0.17.0','v0.8.0')
        expected=EXPECTED_COVERAGE.get(versions,EXPECTED_COVERAGE[baseline])
        av=coverage('agentic-vault')
        self.assertEqual(av['paper'],expected[0])
        self.assertEqual(av['project']+av['format'],expected[1])
        self.assertEqual(av.get('article',0),expected[2])
        # Historical coverage includes the name-only rows retained in the audit registry.
        legacy = [{**row, 'uses': [use for use in row['uses'] if use['plugin'] != 'bqa']}
                  for row in audited if any(use['plugin'] != 'bqa' for use in row['uses'])]
        self.assertEqual((len(legacy), metrics(legacy)['citations']), expected[3:])
        sxc=coverage('semantic-crosscheck')
        sxc_coverage={'v0.19.1':(13,26,41,3),'v0.20.0':(13,28,45,5),
                      'v0.21.0':(14,34,58,5),'v0.21.1':(14,34,58,5),
                      'v0.24.0':(15,38,66,5),
                      'v0.27.0':(15,44,76,5),
                      'v0.28.0':(16,45,83,5),'v0.29.0':(16,45,83,5),
                      'v0.30.0':(16,46,86,6 if versions[0]=='v0.54.0' else 5),
                      'v0.31.0':(21,55,109,7),
                      'v0.31.1':(23,69,138,10),
                      'v0.32.0':(28,76,156,10),
                      'v0.33.0':(28,77,159,11),
                      'v0.34.0':(28,80,167,11),
                      'v0.35.0':(30,86,180,11),
                      'v0.36.0':(30,87,183,36 if versions[2:]==('v0.3.0',) else 16 if has_npd else 12),
                      'v0.37.0':(34,98,208,40 if versions[0]=='v0.61.0' else 37 if versions[2:]==('v0.3.0',) else 17 if has_npd else 13),
                      'v0.38.0':(34,99,212,41),
                      'v0.39.0':(36,112,227,42),'v0.40.0':(38,117,232,42),
                      'v0.41.0':(39,120,235,45),'v0.42.0':(42,126,245,45),'v0.43.0':(42,128,247,47 if versions[0]=='v0.68.0' else 46),
                      'v0.44.0':(42,130,249,47),
                      'v0.45.0':(44,132,254,47),'v0.46.0':(45,133,257,50 if len(versions) == 4 else 47),
                      'v0.49.0':(51,144,271,55 if versions[3:] in {('v0.3.0',), ('v0.4.0',)} else 52),
                      'v0.52.0':(53,154,287,62 if len(versions)==5 and versions[2]=='v0.23.0' else 60 if len(versions)==5 and versions[3]=='v0.13.0' else 59 if len(versions)==5 else 58 if versions[3:]==('v0.11.0',) else 57),
                      'v0.55.0':(59,173,333,63),
                      'v0.56.0':(59,175,340,63),
                      'v0.57.0':(65,185,356,66),'v0.59.0':(65,188,362,68 if versions[-1]=='v0.9.0' else 67),
                      'v0.60.0':(71,196,372,75 if versions[-1] in ('v0.12.0','v0.13.0') else 74 if versions[0] in ('v0.83.0','v0.84.0') else 71 if versions[3:]==('v0.19.0','v0.10.0') else 68),
                      'v0.64.0':(83,224,403,77),'v0.65.0':(83,226,408,77)}
        sxc_withheld = [s for s in withheld if any(u['plugin'] == 'semantic-crosscheck' for u in s['uses'])]
        sxc_withheld_rows = sum(len(u['evidence']) for s in sxc_withheld for u in s['uses']
                                if u['plugin'] == 'semantic-crosscheck')
        audit_shared = metrics(legacy)['shared']
        self.assertEqual((sxc['paper'], sxc['total'] + len(sxc_withheld),
                          sxc['citations'] + sxc_withheld_rows, audit_shared), sxc_coverage.get(versions[1], (51,151,278,55)))
        if has_npd:
            npd=coverage('node-pg-defense')
            npd_coverage={'v0.2.0+docs':(2,5,14,21,21,4),'v0.3.0':(13,14,19,46,46,29),'v0.4.0':(13,24,44,81,81,29),'v0.5.0':(13,25,44,82,83,31 if versions[1]=='v0.39.0' else 30),'v0.7.0':(15,28,45,88,89,31),
                          'v0.8.0':(16,29,46,91,92,34),'v0.11.0':(19,43,51,113,123,34),
                          'v0.12.1':(19,43,54,116,126,34),
                          'v0.14.0':(19,44,54,117,127,34),  # project+format: RFC 9579 is a format
                          'v0.15.1':(21,49,60,130,142,34),  # +13 control-49 sources (2 paper, 1 project, 6 article, 4 format)
                          'v0.17.0':(24,56,64,144,157,36),  # +12 new (3 paper, 7 format, 2 article) + 2 shared BioQ/AstroQ + OpenSSL CVE-2026-84786
                          'v0.23.0':(32,92,71,195,240,41),  # +43 new (7 paper, 17 project, 12 format, 7 article) + 4 cross-axis shared + v0.20..v0.23 rows
                          'v0.24.0':(38,95,76,209,267,41),  # +14 new (6 paper, 2 project, 1 format, 5 article) + 12 existing-source v0.24.0 rows
                          'v0.25.0':(43,96,82,221,282,41),  # +12 new and 2 existing-source rows
                          'v0.26.0':(43,97,82,222,284,43 if versions[1]=='v0.59.0' else 42),  # via-align and two pinned citations
                          'v0.27.0':(47,97,83,227,298,43),
                          'v0.30.0':(51,103,90,244,325,47)}
            self.assertEqual(
                (npd['paper'], npd['project']+npd['format'], npd['article'], npd['total'], npd['citations'], npd['shared']),
                npd_coverage.get(versions[2], (24,61,63,148,167,37 if len(versions)==5 else 36)),
            )
        self.assertEqual(sum(x['citations'] for x in catalog['countsByPlugin'].values()),catalog['counts']['citations'])

    def test_npd014_registers_the_pkcs12_mac_rfc_with_a_runtime_citation(self):
        catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8'))
        snap = catalog['snapshots']['node-pg-defense']
        self.assertRegex(snap['commit'], r'^[a-f0-9]{40}$')
        self.assertEqual(snap['url'], f"https://github.com/Technoetic/node-pg-defense/tree/{snap['commit']}")
        sources = {source['id']: source for source in catalog['sources']}
        rfc = sources['url:https://www.rfc-editor.org/rfc/rfc9579']
        self.assertEqual(rfc['kind'], 'format')
        use = next(u for u in rfc['uses'] if u['plugin'] == 'node-pg-defense')
        self.assertEqual(use['role'], 'reference')
        self.assertTrue(use['evidence'])
        # The RFC 9579 citation stays on the v0.14.0 receipt that established it.
        self.assertTrue(any(
            row['file'] == 'docs/releases/v0.14.0.md'
            and 'PBMAC1' in row['excerpt']
            for row in use['evidence']))
        self.assertIn('pkcs12MacFamily', rfc['note'])
        # Every node-pg-defense citation moved with the snapshot pin (docs rows) or records a
        # release receipt; both are bound to the currently pinned commit.
        pin = snap['commit']
        for source in catalog['sources']:
            for use in source['uses']:
                if use['plugin'] != 'node-pg-defense':
                    continue
                for row in use['evidence']:
                    self.assertIn(pin, row['url'])

    def test_dead_link_exclusions_are_documented_and_absent_from_public_data(self):
        excluded = json.loads((ROOT / 'data/excluded-sources.json').read_text(encoding='utf8'))
        registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf8'))
        audited = {s['id']: s for s in merge_sources(registry['sources'])}
        catalog_text = (ROOT / 'data/catalog.json').read_text(encoding='utf8')
        published = {s['id'] for s in json.loads(catalog_text)['sources']}
        csv_text = (ROOT / 'data/catalog.csv').read_text(encoding='utf-8-sig')
        self.assertTrue(excluded['sources'])
        for entry in excluded['sources']:
            with self.subTest(entry['id']):
                self.assertIn(entry['id'], audited)
                self.assertEqual(entry['url'], audited[entry['id']]['url'])
                self.assertEqual(entry['title'], audited[entry['id']]['title'])
                self.assertIn(entry['reason'], {'http-404', 'http-410'})
                self.assertRegex(entry['checkedAt'], r'^\d{4}-\d{2}-\d{2}$')
                self.assertTrue(entry['checks'])
                self.assertNotIn(entry['id'], published)
                self.assertNotIn(entry['url'], catalog_text)
                self.assertNotIn(entry['url'], csv_text)

    def test_v042_coverage_adds_two_papers_three_projects_and_eight_citations_without_rewriting_history(self):
        self.assertEqual(EXPECTED_COVERAGE[('v0.40.1','v0.19.1')],(42,33,0,102,165))
        self.assertEqual(EXPECTED_COVERAGE[('v0.41.0','v0.19.1')],(42,34,1,104,169))
        prior=EXPECTED_COVERAGE[('v0.41.0','v0.20.0')]
        self.assertEqual(prior,(42,34,1,104,173))
        revised=EXPECTED_COVERAGE[('v0.42.0','v0.20.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(2,3,0,5,8))

    def test_v043_coverage_adds_22_cards_and_52_citations_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.42.0','v0.20.0')]
        self.assertEqual(prior,(44,37,1,109,181))
        revised=EXPECTED_COVERAGE[('v0.43.0','v0.20.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(6,12,4,22,52))

    def test_v046_coverage_adds_three_format_cards_and_eight_citations_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.45.1','v0.21.1')]
        self.assertEqual(prior,(56,50,5,144,256))
        revised=EXPECTED_COVERAGE[('v0.46.0','v0.21.1')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(0,3,0,3,8))

    def test_every_source_has_public_commit_bound_evidence(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        for source in catalog['sources']:
            for use in source['uses']:
                snapshot=catalog['snapshots'][use['plugin']]
                for evidence in use['evidence']:
                    pin=snapshot['commit']
                    if evidence.get('historical'):
                        history=catalog['historicalSnapshots'][use['plugin']]
                        previous,=[entry for entry in history if entry['version']==evidence['version']]
                        pin=previous['commit']
                        self.assertNotEqual(pin,snapshot['commit'])
                    expected=f"https://github.com/Technoetic/{repository(use['plugin'])}/blob/{pin}/{evidence['file']}#L{evidence['line']}"
                    prefix=f"https://github.com/Technoetic/{repository(use['plugin'])}/"
                    self.assertEqual(evidence['url'][:len(prefix)].lower(),prefix.lower())
                    self.assertEqual(evidence['url'][len(prefix):],expected[len(prefix):])
                    self.assertGreater(evidence['line'],0)
                    self.assertLessEqual(len(evidence['excerpt']),220)

    def test_sxc042_sources_keep_their_public_identities_and_cited_roles(self):
        catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8'))
        sources = {source['id']: source for source in catalog['sources']}
        release = 'docs/releases/v0.42.0.md'
        expected = [
            ('url:https://www.rfc-editor.org/rfc/rfc3339', 'format', 'reference', 'rfc3339#section-5.6'),
            ('github:dateutil/dateutil', 'project', 'reference', 'a78cbd81d5d03b5f126eb36edb92bca78972c804'),
            ('doi:10.1007/s11334-015-0266-2', 'paper', 'background', '10.1007/s11334-015-0266-2'),
            ('doi:10.6028/nist.ir.7878', 'paper', 'reference', '10.6028/nist.ir.7878'),
            ('github:stripe/pg-schema-diff', 'project', 'reference', '9ada4710c28718312557c84cca1be4b2557eed54'),
            ('doi:10.14778/3311880.3311882', 'paper', 'background', '10.14778/3311880.3311882'),
        ]
        for identity, kind, role, token in expected:
            with self.subTest(identity=identity):
                entry = sources[identity]
                self.assertEqual(entry['kind'], kind)
                use = next(use for use in entry['uses'] if use['plugin'] == 'semantic-crosscheck')
                if catalog['snapshots']['semantic-crosscheck']['version'] == 'v0.42.0':
                    self.assertEqual(use['role'], role)
                    evidence = next(row for row in use['evidence'] if row['file'] == release)
                    self.assertIn(token, evidence['excerpt'].lower())
        rfc_keys = sources['url:https://www.rfc-editor.org/rfc/rfc3339']['keys']
        self.assertIn('doi:10.17487/rfc3339', rfc_keys)
        self.assertIn('url:https://datatracker.ietf.org/doc/html/rfc3339', rfc_keys)
        self.assertIn('url:https://nvlpubs.nist.gov/nistpubs/ir/2012/NIST.IR.7878.pdf',
                      sources['doi:10.6028/nist.ir.7878']['keys'])

    def test_sxc043_sources_keep_their_public_identities_and_cited_roles(self):
        catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8'))
        sources = {source['id']: source for source in catalog['sources']}
        release = 'docs/releases/v0.43.0.md'
        fm = sources['github:anthropics/formal-math']
        self.assertEqual(fm['kind'], 'project')
        self.assertIn('url:https://github.com/anthropics/formal-math/tree/main/isp-hilbert-spaces', fm['keys'])
        fm_use = next(use for use in fm['uses'] if use['plugin'] == 'semantic-crosscheck')
        self.assertEqual(fm_use['role'], 'reference')
        fm_ev = next(row for row in fm_use['evidence'] if row['file'] == release)
        self.assertIn('6bb031d7ecd6f25331359cd20e5d4333f389da9b', fm_ev['excerpt'].lower())
        bp = sources['url:https://antigravity.google/docs/build-plugins']
        bp_plugins = {use['plugin'] for use in bp['uses']}
        expected_plugins = {'agentic-vault', 'semantic-crosscheck'}
        if 'decision-router' in catalog['snapshots']:
            expected_plugins.add('decision-router')
        self.assertEqual(bp_plugins, expected_plugins)
        bp_use = next(use for use in bp['uses'] if use['plugin'] == 'semantic-crosscheck')
        self.assertEqual(bp_use['role'], 'reference')
        self.assertTrue(any(row['file'] == release for row in bp_use['evidence']))

    def test_sxc044_sources_keep_their_public_identities_and_cited_roles(self):
        catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8'))
        snap = catalog['snapshots']['semantic-crosscheck']
        # The snapshot pin moves with each release; the v0.44.0 rows are still cited from the same lines.
        self.assertRegex(snap['commit'], r'^[a-f0-9]{40}$')
        self.assertEqual(snap['url'], f"https://github.com/Technoetic/semantic-crosscheck/tree/{snap['commit']}")
        sources = {source['id']: source for source in catalog['sources']}
        release = 'docs/releases/v0.44.0.md'

        bioq = sources['url:https://bioq.bio/docs']
        self.assertEqual(bioq['kind'], 'article')
        self.assertIn('url:https://bioq.bio/engine.md', bioq['keys'])
        bioq_use = next(use for use in bioq['uses'] if use['plugin'] == 'semantic-crosscheck')
        self.assertEqual(bioq_use['role'], 'reference')
        bioq_ev = next(row for row in bioq_use['evidence'] if row['file'] == release)
        self.assertEqual(bioq_ev['line'], 20)
        self.assertIn('https://bioq.bio/docs', bioq_ev['excerpt'])

        astroq = sources['url:https://astroq.ai3discovery.com/docs']
        self.assertEqual(astroq['kind'], 'article')
        astroq_use = next(use for use in astroq['uses'] if use['plugin'] == 'semantic-crosscheck')
        self.assertEqual(astroq_use['role'], 'reference')
        astroq_ev = next(row for row in astroq_use['evidence'] if row['file'] == release)
        self.assertEqual(astroq_ev['line'], 21)
        self.assertIn('https://astroq.ai3discovery.com/docs', astroq_ev['excerpt'])

    def test_sxc045_disagreement_sources_keep_their_public_identities_and_cited_roles(self):
        catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8'))
        sources = {source['id']: source for source in catalog['sources']}

        for sid, commit_needle in (
            ('arxiv:2110.09316', 'https://arxiv.org/abs/2110.09316'),
            ('arxiv:1309.7129', 'https://arxiv.org/abs/1309.7129'),
        ):
            source = sources[sid]
            self.assertEqual(source['kind'], 'paper')
            self.assertEqual(source['year'], 2021 if sid.endswith('09316') else 2013)
            self.assertIn(commit_needle, source['url'])
            use = next(use for use in source['uses'] if use['plugin'] == 'semantic-crosscheck')
            self.assertEqual(use['role'], 'reference')
            self.assertTrue(use['evidence'])
            for row in use['evidence']:
                self.assertIn(catalog['snapshots']['semantic-crosscheck']['commit'], row['url'])
        soi = sources['arxiv:2110.09316']
        self.assertEqual(
            {row['file'] for use in soi['uses'] if use['plugin'] == 'semantic-crosscheck'
             for row in use['evidence']},
            {'docs/disagreement-triage.md', 'docs/releases/v0.45.0.md', 'docs/releases/v0.46.0.md', 'CHANGELOG.md'},
        )
        self.assertIn('three-cornered-hat', soi['note'])

        # The v0.44.0 sources keep their identity and gain the v0.45.0 citation.
        bioq = sources['url:https://bioq.bio/docs']
        bioq_use = next(use for use in bioq['uses'] if use['plugin'] == 'semantic-crosscheck')
        self.assertEqual(bioq_use['role'], 'reference')
        self.assertTrue(any(row['file'] == 'docs/releases/v0.45.0.md' for row in bioq_use['evidence']))
        astroq = sources['url:https://astroq.ai3discovery.com/docs']
        astroq_use = next(use for use in astroq['uses'] if use['plugin'] == 'semantic-crosscheck')
        self.assertTrue(any(row['file'] == 'docs/releases/v0.45.0.md' for row in astroq_use['evidence']))

    def test_av068_promotes_formal_math_to_two_axis_shared_source(self):
        catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8'))
        snap = catalog['snapshots']['agentic-vault']
        self.assertRegex(snap['commit'], r'^[a-f0-9]{40}$')
        self.assertEqual(snap['url'], f"https://github.com/Technoetic/agentic-vault/tree/{snap['commit']}")
        sources = {source['id']: source for source in catalog['sources']}
        fm = sources['github:anthropics/formal-math']
        self.assertEqual({use['plugin'] for use in fm['uses']}, {'semantic-crosscheck', 'agentic-vault'})
        av_use = next(use for use in fm['uses'] if use['plugin'] == 'agentic-vault')
        self.assertEqual(av_use['role'], 'reference')
        self.assertEqual(
            {row['file'] for row in av_use['evidence']},
            {'docs/releases/v0.68.0.md', 'docs/verification/v0.68.0.md', 'README.md'},
        )
        rel_ev = next(row for row in av_use['evidence'] if row['file'] == 'docs/releases/v0.68.0.md')
        self.assertEqual(rel_ev['line'], 3)
        self.assertIn(snap['commit'] + '/docs/releases/v0.68.0.md#L3', rel_ev['url'])
        self.assertIn('6bb031d7ecd6f25331359cd20e5d4333f389da9b', rel_ev['excerpt'].lower())
        art = json.loads((ROOT / 'docs/card-artwork-unique-prompts.json').read_text(encoding='utf8'))
        card = next(a for a in art['assets'] if a['sourceId'] == 'github:anthropics/formal-math')
        self.assertEqual(card['index'], 389)
        self.assertEqual(card['output'], 'media/cards/card-389-anthropics-formal-math.webp')
        self.assertEqual(len(card['generationEvidenceUrls']), 1)
        self.assertEqual(len(card['currentEvidenceUrls']), 4)

    def test_npd011_registers_pqc_standards_kats_and_knvd_2026_matrix(self):
        catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf8'))
        snap = catalog['snapshots']['node-pg-defense']
        # The snapshot pin moves with each release; the v0.11.0 rows are still cited from the same lines.
        self.assertRegex(snap['commit'], r'^[a-f0-9]{40}$')
        self.assertEqual(snap['url'], f"https://github.com/Technoetic/node-pg-defense/tree/{snap['commit']}")
        sources = {source['id']: source for source in catalog['sources']}
        expected = [
            ('url:https://csrc.nist.gov/publications/detail/fips/203/final', 'format', 'reference'),
            ('url:https://csrc.nist.gov/publications/detail/fips/204/final', 'format', 'reference'),
            ('url:https://csrc.nist.gov/publications/detail/fips/205/final', 'format', 'reference'),
            ('url:https://csrc.nist.gov/publications/detail/sp/800-227/final', 'format', 'reference'),
            ('url:https://csrc.nist.gov/publications/detail/sp/800-38d/final', 'format', 'reference'),
            ('url:https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf', 'article', 'reference'),
            ('url:https://eprint.iacr.org/2024/039', 'paper', 'reference'),
            ('url:https://eprint.iacr.org/2022/268', 'paper', 'reference'),
            ('url:https://eprint.iacr.org/2020/1456', 'paper', 'background'),
            ('github:usnistgov/acvp-server', 'project', 'reference'),
            ('github:c2sp/wycheproof', 'project', 'reference'),
            ('github:c2sp/cctv', 'project', 'reference'),
            ('github:pq-code-package/mlkem-native', 'project', 'reference'),
            ('github:pq-code-package/mldsa-native', 'project', 'reference'),
            ('url:https://www.rfc-editor.org/info/rfc9180', 'format', 'reference'),
            ('url:https://datatracker.ietf.org/doc/draft-ietf-hpke-pq', 'article', 'reference'),
            ('url:https://www.rfc-editor.org/info/rfc9266', 'format', 'reference'),
            ('url:https://www.rfc-editor.org/info/rfc9881', 'format', 'reference'),
            ('url:https://www.rfc-editor.org/info/rfc9935', 'format', 'reference'),
            ('url:https://datatracker.ietf.org/doc/draft-ietf-uta-pqc-app', 'article', 'reference'),
            ('url:https://openssl-library.org/news/vulnerabilities-3.5', 'article', 'reference'),
            ('url:https://nodejs.org/en/blog/vulnerability/november-2026-security-releases', 'article', 'reference'),
        ]
        for sid, kind, role in expected:
            with self.subTest(source=sid):
                entry = sources[sid]
                self.assertEqual(entry['kind'], kind)
                use = next(u for u in entry['uses'] if u['plugin'] == 'node-pg-defense')
                self.assertEqual(use['role'], role)
                files = {'docs/references.md'}
                if sid in {'url:https://csrc.nist.gov/publications/detail/fips/204/final',
                           'url:https://www.rfc-editor.org/info/rfc9881'}:
                    files.add('docs/evidence-file-verification.md')
                self.assertEqual({ev['file'] for ev in use['evidence']}, files)
                for ev in use['evidence']:
                    self.assertEqual(ev['url'], f"https://github.com/Technoetic/node-pg-defense/blob/"
                                                f"{snap['commit']}/{ev['file']}#L{ev['line']}")
        knvd = sources['url:https://knvd.krcert.or.kr/info/cve']
        knvd_use = next(u for u in knvd['uses'] if u['plugin'] == 'node-pg-defense')
        self.assertGreaterEqual(len(knvd_use['evidence']), 4)
        self.assertIn('url:https://knvd.krcert.or.kr/info/vuln/notice/detail?id=6b0fcbadfb29608ce113ce04', knvd['keys'])
        self.assertIn('doi:10.6028/nist.fips.204', sources['url:https://csrc.nist.gov/publications/detail/fips/204/final']['keys'])
        self.assertIn('url:https://openssl-library.org/news/secadv/20261201.txt', sources['url:https://openssl-library.org/news/vulnerabilities-3.5']['keys'])

    def test_v047_coverage_adds_the_release_cited_cards_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.46.0','v0.21.1')]
        self.assertEqual(prior,(56,53,5,147,264))
        revised=EXPECTED_COVERAGE[('v0.47.0','v0.21.1')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(0,0,2,2,5))

    def test_public_data_has_no_local_paths_or_credentials(self):
        text=(ROOT/'data/catalog.json').read_text(encoding='utf8')
        pattern=r'(?i)(?<![A-Za-z])[a-z]:[\\/]|[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|op_u_[A-Za-z0-9]+|sk-[A-Za-z0-9]{16,}'
        self.assertIsNone(re.search(pattern,text),'A credential or local path was found in public data')

    def test_v048_coverage_adds_the_release_cited_cards_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.47.0','v0.24.0')]
        self.assertEqual(prior,(56,53,7,153,277))
        revised=EXPECTED_COVERAGE[('v0.48.0','v0.24.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(0,3,11,14,26))

    def test_v049_coverage_adds_one_project_and_five_citations_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.48.0','v0.24.0')]
        self.assertEqual(prior,(56,56,18,167,303))
        revised=EXPECTED_COVERAGE[('v0.49.0','v0.24.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(0,1,0,1,5))

    def test_v050_coverage_adds_four_article_cards_and_eight_citations_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.49.0','v0.24.0')]
        self.assertEqual(prior,(56,57,18,168,308))
        revised=EXPECTED_COVERAGE[('v0.50.0','v0.24.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(0,0,4,4,8))

    def test_sxc027_coverage_adds_six_cards_and_ten_citations_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.50.0','v0.24.0')]
        self.assertEqual(prior,(56,57,22,172,316))
        revised=EXPECTED_COVERAGE[('v0.50.0','v0.27.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(0,0,0,6,10))

    def test_v051_coverage_adds_two_article_cards_and_two_citations_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.50.0','v0.27.0')]
        self.assertEqual(prior,(56,57,22,178,326))
        revised=EXPECTED_COVERAGE[('v0.51.0','v0.27.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(0,0,2,2,2))

    def test_v052_coverage_adds_four_paper_and_five_article_cards_and_fifteen_citations_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.51.0','v0.27.0')]
        self.assertEqual(prior,(56,57,24,180,328))
        revised=EXPECTED_COVERAGE[('v0.52.0','v0.27.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(4,0,5,9,15))

    def test_v0521_repin_keeps_every_card_and_citation_without_rewriting_history(self):
        prior=EXPECTED_COVERAGE[('v0.52.0','v0.28.0')]
        self.assertEqual(prior,(60,57,29,190,350))
        revised=EXPECTED_COVERAGE[('v0.52.1','v0.28.0')]
        self.assertEqual(tuple(new-old for old,new in zip(prior,revised)),(0,0,0,0,0))

    def test_v053_reference_pairs_point_to_the_feature_document_and_release(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['agentic-vault']['version']!='v0.53.0':
            self.skipTest('These citation locations describe the v0.53.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        expected={
            'doi:10.18653/v1/d19-1382':('paper','docs/ko-order-recall.md'),
            'github:google-research-datasets/paws':('project','docs/ko-order-recall.md'),
            'arxiv:2611.02017':('paper','docs/handoff-resume.md'),
            'github:miraclecsc/switch-swe':('project','docs/handoff-resume.md'),
            'github:simplistix/sybil':('project',None),
        }
        for identity,(kind,feature) in expected.items():
            with self.subTest(identity=identity):
                source=indexed[identity]
                self.assertEqual(source['kind'],kind)
                use,=source['uses']
                self.assertEqual((use['plugin'],use['role']),('agentic-vault','reference'))
                files=['docs/releases/v0.53.0.md']
                if feature:
                    files.append(feature)
                self.assertCountEqual([row['file'] for row in use['evidence']],files)
        self.assertEqual(set(indexed['doi:10.18653/v1/d19-1382']['keys']),
                         {'doi:10.18653/v1/d19-1382','arxiv:1908.11828','url:https://aclanthology.org/D19-1382'})

    def test_v054_references_cover_ecc_and_shared_connectome_record(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['agentic-vault']['version']!='v0.54.0':
            self.skipTest('These citation locations describe the v0.54.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        ecc=indexed['github:affaan-m/ecc']
        self.assertEqual(ecc['kind'],'project')
        self.assertEqual(set(ecc['keys']),{'github:affaan-m/ecc','github:affaan-m/everything-claude-code'})
        ecc_use,=ecc['uses']
        self.assertEqual((ecc_use['plugin'],ecc_use['role']),('agentic-vault','reference'))
        self.assertCountEqual(
            [row['file'] for row in ecc_use['evidence']],
            ['docs/releases/v0.54.0.md','skills/agentic-vault/scripts/vault_hook_wiring.py','skills/agentic-vault/scripts/vault_install_state.py'],
        )
        conn=indexed['doi:10.5281/zenodo.24361690']
        self.assertCountEqual([u['plugin'] for u in conn['uses']],['semantic-crosscheck','agentic-vault'])
        av_use=next(u for u in conn['uses'] if u['plugin']=='agentic-vault')
        self.assertCountEqual(
            [row['file'] for row in av_use['evidence']],
            ['docs/releases/v0.54.0.md','scripts/verify_release_claims.py'],
        )

    def test_sxc0310_references_cover_paired_stats_static_linters_and_shared_rulesets(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['semantic-crosscheck']['version']!='v0.31.0':
            self.skipTest('These citation locations describe the v0.31.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        papers=[
            'doi:10.1186/1471-2288-13-91',
            'doi:10.1002/(sici)1097-0258(19981130)17:22<2635::aid-sim954>3.0.co;2-c',
            'doi:10.1162/089976698300017197',
            'doi:10.1002/stvr.1486',
            'doi:10.1145/3243734.3243804',
        ]
        for pid in papers:
            with self.subTest(paper=pid):
                src=indexed[pid]
                self.assertEqual(src['kind'],'paper')
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('semantic-crosscheck','reference'))
                self.assertCountEqual(
                    [row['file'] for row in use['evidence']],
                    ['docs/releases/v0.31.0.md','THIRD_PARTY.md','docs/paired-release.md'],
                )
        for proj in ('github:astral-sh/ruff','github:astral-sh/ty','github:quarylabs/sqruff'):
            with self.subTest(project=proj):
                src=indexed[proj]
                self.assertEqual(src['kind'],'project')
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('semantic-crosscheck','reference'))
                self.assertCountEqual(
                    [row['file'] for row in use['evidence']],
                    ['docs/releases/v0.31.0.md','THIRD_PARTY.md'],
                )
        rulesets=indexed['url:https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets']
        self.assertCountEqual([u['plugin'] for u in rulesets['uses']],['agentic-vault','semantic-crosscheck'])
        sxc_use=next(u for u in rulesets['uses'] if u['plugin']=='semantic-crosscheck')
        self.assertCountEqual(
            [row['file'] for row in sxc_use['evidence']],
            ['docs/releases/v0.31.0.md','THIRD_PARTY.md'],
        )

    def test_v0541_references_cover_unicode_hardening_actionlint_and_pillai_reuse(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['agentic-vault']['version']!='v0.54.1':
            self.skipTest('These citation locations describe the v0.54.1 release')
        indexed={source['id']:source for source in catalog['sources']}
        for sid,kind,files in [
            ('url:https://www.usenix.org/conference/usenixsecurity23/presentation/boucher','paper',['docs/releases/v0.54.1.md','SECURITY.md']),
            ('url:https://www.unicode.org/reports/tr39','format',['docs/releases/v0.54.1.md','SECURITY.md']),
            ('arxiv:2106.09898','paper',['docs/releases/v0.54.1.md','SECURITY.md']),
            ('github:rhysd/actionlint','project',['docs/releases/v0.54.1.md','docs/release-integrity.md']),
        ]:
            with self.subTest(source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                av_use=next(u for u in src['uses'] if u['plugin']=='agentic-vault')
                self.assertEqual(av_use['role'],'reference')
                self.assertCountEqual([row['file'] for row in av_use['evidence']],files)
        pillai=indexed['url:https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai']
        av_use=next(u for u in pillai['uses'] if u['plugin']=='agentic-vault')
        self.assertCountEqual(
            [row['file'] for row in av_use['evidence']],
            ['docs/releases/v0.42.0.md','docs/releases/v0.54.1.md'],
        )

    def test_sxc0311_references_cover_archive_unicode_collation_sbom_and_ci_hygiene(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['semantic-crosscheck']['version']!='v0.31.1':
            self.skipTest('These citation locations describe the v0.31.1 release')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('url:https://reproducible-builds.org/specs/source-date-epoch','format',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('url:https://www.postgresql.org/docs/17/collation.html','article',['docs/releases/v0.31.1.md','THIRD_PARTY.md','docs/data-rules.md']),
            ('url:https://ecma-international.org/publications-and-standards/standards/ecma-424','format',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('url:https://docs.npmjs.com/cli/v11/commands/npm-sbom','article',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('github:cyclonedx/cyclonedx-python','project',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('github:zizmorcore/zizmor','project',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('github:pypa/pip-audit','project',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('doi:10.1145/3194164.3194186','paper',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('github:rohaquinlop/complexipy','project',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('github:jendrikseipp/vulture','project',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
            ('github:osprey-oss/deptry','project',['docs/releases/v0.31.1.md','THIRD_PARTY.md']),
        ]
        for sid,kind,files in expected_new:
            with self.subTest(source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('semantic-crosscheck','reference'))
                self.assertCountEqual([row['file'] for row in use['evidence']],files)
        for shared_id in (
            'url:https://www.usenix.org/conference/usenixsecurity23/presentation/boucher',
            'url:https://www.unicode.org/reports/tr39',
            'github:rhysd/actionlint',
        ):
            with self.subTest(shared=shared_id):
                src=indexed[shared_id]
                self.assertTrue({'agentic-vault','semantic-crosscheck'}.issubset({u['plugin'] for u in src['uses']}))
                sxc_use=next(u for u in src['uses'] if u['plugin']=='semantic-crosscheck')
                self.assertEqual(sxc_use['role'],'reference')
                self.assertCountEqual([row['file'] for row in sxc_use['evidence']],['docs/releases/v0.31.1.md','THIRD_PARTY.md'])

    def test_sxc0320_references_cover_rls_evalues_summarizability_and_function_boundary(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['semantic-crosscheck']['version']!='v0.32.0':
            self.skipTest('These citation locations describe the v0.32.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('url:https://www.postgresql.org/docs/17/ddl-rowsecurity.html','article',['docs/releases/v0.32.0.md','THIRD_PARTY.md']),
            ('url:https://www.postgresql.org/docs/17/catalog-pg-index.html','article',['docs/releases/v0.32.0.md','THIRD_PARTY.md']),
            ('doi:10.1093/jrsssb/qkae011','paper',['docs/releases/v0.32.0.md','THIRD_PARTY.md','docs/paired-release.md']),
            ('doi:10.1214/23-sts894','paper',['docs/releases/v0.32.0.md','THIRD_PARTY.md','docs/paired-release.md']),
            ('doi:10.1214/20-aos1991','paper',['docs/releases/v0.32.0.md','THIRD_PARTY.md','docs/paired-release.md']),
            ('doi:10.1016/j.datak.2009.07.010','paper',['docs/releases/v0.32.0.md','THIRD_PARTY.md','docs/semantic-preflight.md']),
            ('doi:10.1145/3689031.3696064','paper',['docs/releases/v0.32.0.md','THIRD_PARTY.md']),
        ]
        for sid,kind,files in expected_new:
            with self.subTest(source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('semantic-crosscheck','reference'))
                self.assertCountEqual([row['file'] for row in use['evidence']],files)
        self.assertEqual(set(indexed['doi:10.1093/jrsssb/qkae011']['keys']),{'doi:10.1093/jrsssb/qkae011','arxiv:1906.07801'})
        self.assertEqual(set(indexed['doi:10.1214/23-sts894']['keys']),{'doi:10.1214/23-sts894','arxiv:2210.01948'})
        self.assertEqual(set(indexed['doi:10.1214/20-aos1991']['keys']),{'doi:10.1214/20-aos1991','arxiv:1810.08240'})

    def test_av0560_references_cover_stock_team_harness_and_foldboost(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['agentic-vault']['version']!='v0.56.0':
            self.skipTest('These citation locations describe the v0.56.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('github:seulee26/stock-team-harness','project',['docs/releases/v0.55.0.md','README.md']),
            ('github:ai3inc/foldboost','project',['docs/releases/v0.56.0.md','README.md']),
        ]
        for sid,kind,files in expected_new:
            with self.subTest(source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                av_use=next(u for u in src['uses'] if u['plugin']=='agentic-vault')
                self.assertEqual(av_use['role'],'reference')
                self.assertCountEqual([row['file'] for row in av_use['evidence']],files)

    def test_sxc0330_references_cover_shared_foldboost(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['semantic-crosscheck']['version']!='v0.33.0':
            self.skipTest('These citation locations describe the v0.33.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        src=indexed['github:ai3inc/foldboost']
        self.assertEqual(src['kind'],'project')
        self.assertTrue({'agentic-vault','semantic-crosscheck'}.issubset({u['plugin'] for u in src['uses']}))
        sxc_use=next(u for u in src['uses'] if u['plugin']=='semantic-crosscheck')
        self.assertEqual(sxc_use['role'],'reference')
        self.assertCountEqual(
            [row['file'] for row in sxc_use['evidence']],
            ['docs/releases/v0.33.0.md','THIRD_PARTY.md','docs/paired-release.md'],
        )

    def test_sxc0340_references_cover_pg17_catalog_docs_and_pg_index_repin(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['semantic-crosscheck']['version']!='v0.34.0':
            self.skipTest('These citation locations describe the v0.34.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        for sid in (
            'url:https://www.postgresql.org/docs/17/catalog-pg-class.html',
            'url:https://www.postgresql.org/docs/17/catalog-pg-constraint.html',
            'url:https://www.postgresql.org/docs/17/ddl-partitioning.html',
        ):
            with self.subTest(source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],'article')
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('semantic-crosscheck','reference'))
                self.assertCountEqual(
                    [row['file'] for row in use['evidence']],
                    ['docs/releases/v0.34.0.md','THIRD_PARTY.md'],
                )
        pg_idx=indexed['url:https://www.postgresql.org/docs/17/catalog-pg-index.html']
        use,=pg_idx['uses']
        self.assertEqual(len(use['evidence']),4)
        self.assertCountEqual(
            [row['file'] for row in use['evidence']],
            ['docs/releases/v0.32.0.md','THIRD_PARTY.md','docs/releases/v0.34.0.md','THIRD_PARTY.md'],
        )

    def test_av0580_references_cover_hidden_markup_holm_ppi_and_skillcfi(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['agentic-vault']['version']!='v0.58.0':
            self.skipTest('These citation locations describe the v0.58.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        for sid in (
            'arxiv:2611.28763',
            'doi:10.2307/4615733',
            'doi:10.1126/science.adi6000',
            'arxiv:2311.01453',
            'arxiv:2601.18777',
            'arxiv:2611.24185',
        ):
            with self.subTest(source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],'paper')
                av_use=next(u for u in src['uses'] if u['plugin']=='agentic-vault')
                self.assertEqual(av_use['role'],'reference')
                self.assertCountEqual(
                    [row['file'] for row in av_use['evidence']],
                    ['docs/releases/v0.58.0.md','README.md'],
                )

    def test_sxc0350_references_cover_pg17_view_collation_symmetry_and_dominators(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['semantic-crosscheck']['version']!='v0.35.0':
            self.skipTest('These citation locations describe the v0.35.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('url:https://www.postgresql.org/docs/17/sql-createview.html','article',['docs/releases/v0.35.0.md','THIRD_PARTY.md']),
            ('url:https://www.postgresql.org/docs/17/rules-privileges.html','article',['docs/releases/v0.35.0.md','THIRD_PARTY.md']),
            ('url:https://www.postgresql.org/docs/17/catalog-pg-database.html','article',['docs/releases/v0.35.0.md','THIRD_PARTY.md']),
            ('url:https://www.postgresql.org/docs/17/catalog-pg-collation.html','article',['docs/releases/v0.35.0.md','THIRD_PARTY.md']),
            ('doi:10.1609/aaai.v39i11.33217','paper',['docs/releases/v0.35.0.md','THIRD_PARTY.md']),
            ('doi:10.1145/2950290.2950322','paper',['docs/releases/v0.35.0.md','THIRD_PARTY.md','docs/mutation-matrix.md']),
        ]
        for sid,kind,files in expected_new:
            with self.subTest(source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('semantic-crosscheck','reference'))
                self.assertCountEqual([row['file'] for row in use['evidence']],files)
        self.assertEqual(
            set(indexed['doi:10.1609/aaai.v39i11.33217']['keys']),
            {'doi:10.1609/aaai.v39i11.33217','arxiv:2502.10155'},
        )

    def test_av0590_references_cover_openai_math(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['agentic-vault']['version']!='v0.59.0':
            self.skipTest('These citation locations describe the v0.59.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        src=indexed['github:openai/math']
        self.assertEqual(src['kind'],'project')
        av_use=next(u for u in src['uses'] if u['plugin']=='agentic-vault')
        self.assertEqual(av_use['role'],'reference')
        self.assertCountEqual(
            [row['file'] for row in av_use['evidence']],
            ['docs/releases/v0.59.0.md','README.md','docs/note-lifecycle.md'],
        )

    def test_sxc0360_references_cover_shared_openai_math(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['semantic-crosscheck']['version']!='v0.36.0':
            self.skipTest('These citation locations describe the v0.36.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        src=indexed['github:openai/math']
        self.assertEqual(src['kind'],'project')
        self.assertTrue({'agentic-vault','semantic-crosscheck'}.issubset({u['plugin'] for u in src['uses']}))
        sxc_use=next(u for u in src['uses'] if u['plugin']=='semantic-crosscheck')
        self.assertEqual(sxc_use['role'],'reference')
        self.assertCountEqual(
            [row['file'] for row in sxc_use['evidence']],
            ['docs/releases/v0.36.0.md','THIRD_PARTY.md','docs/paired-release.md'],
        )

    def test_av0600_references_cover_hidden_comments_policy_drift_and_retired_notes(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        if catalog['snapshots']['agentic-vault']['version']!='v0.60.0':
            self.skipTest('These citation locations describe the v0.60.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        for sid,kind,files in [
            ('arxiv:2602.10498','paper',['docs/releases/v0.60.0.md','README.md']),
            ('arxiv:2611.32195','paper',['docs/releases/v0.60.0.md','README.md','docs/policy-drift.md']),
            ('arxiv:2611.01976','paper',['docs/releases/v0.60.0.md','README.md','docs/policy-drift.md']),
            ('arxiv:2605.14478','paper',['docs/releases/v0.60.0.md','README.md']),
            ('github:ccf/agentcairn','project',['docs/releases/v0.60.0.md','README.md']),
        ]:
            with self.subTest(source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                av_use=next(u for u in src['uses'] if u['plugin']=='agentic-vault')
                self.assertEqual(av_use['role'],'reference')
                self.assertCountEqual([row['file'] for row in av_use['evidence']],files)

    def test_npd020_references_cover_34_controls_and_four_shared_pg_docs(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        snap=catalog['snapshots'].get('node-pg-defense')
        self.assertIsNotNone(snap)
        if snap['version']!='v0.2.0+docs':
            self.skipTest('These citation locations describe the v0.2.0+docs snapshot')
        indexed={source['id']:source for source in catalog['sources']}
        shared_ids=[
            'url:https://www.postgresql.org/docs/17/rules-privileges.html',
            'url:https://www.postgresql.org/docs/17/ddl-rowsecurity.html',
            'url:https://www.postgresql.org/docs/17/sql-createview.html',
            'url:https://www.postgresql.org/support/versioning',
        ]
        for sid in shared_ids:
            with self.subTest(shared=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],'article')
                self.assertCountEqual([u['plugin'] for u in src['uses']],['semantic-crosscheck','node-pg-defense'])
                npd_use=next(u for u in src['uses'] if u['plugin']=='node-pg-defense')
                self.assertEqual(npd_use['role'],'reference')
                self.assertEqual([row['file'] for row in npd_use['evidence']],['docs/references.md'])
        new_items=[
            ('doi:10.1145/1111037.1111070','paper'),
            ('arxiv:2604.01131','paper'),
            ('github:owasp/asvs','project'),
            ('github:brianc/node-postgres','project'),
            ('github:pgbouncer/pgbouncer','project'),
            ('github:ts-safeql/safeql','project'),
            ('github:pgaudit/pgaudit','project'),
            ('url:https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html','article'),
            ('url:https://www.postgresql.org/docs/17/protocol-flow.html','article'),
            ('url:https://www.postgresql.org/docs/17/plpgsql-statements.html','article'),
            ('url:https://www.postgresql.org/docs/17/sql-createfunction.html','article'),
            ('url:https://www.postgresql.org/support/security/CVE-2024-4317','article'),
            ('url:https://www.postgresql.org/docs/17/sql-copy.html','article'),
            ('url:https://www.postgresql.org/docs/17/dblink.html','article'),
            ('url:https://www.postgresql.org/docs/17/role-attributes.html','article'),
            ('url:https://www.postgresql.org/docs/17/predefined-roles.html','article'),
            ('url:https://www.postgresql.org/docs/17/sql-altersystem.html','article'),
        ]
        for sid,kind in new_items:
            with self.subTest(new_source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                npd_use,=src['uses']
                self.assertEqual((npd_use['plugin'],npd_use['role']),('node-pg-defense','reference'))
                self.assertEqual([row['file'] for row in npd_use['evidence']],['docs/references.md'])

    def test_npd030_cross_links_25_existing_sources_including_five_tri_shared_bridges(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        snap=catalog['snapshots'].get('node-pg-defense')
        self.assertIsNotNone(snap)
        if snap['version']!='v0.3.0':
            self.skipTest('These citation locations describe the v0.3.0 snapshot')
        indexed={source['id']:source for source in catalog['sources']}
        tri_shared=[
            'url:https://www.usenix.org/conference/usenixsecurity23/presentation/boucher',
            'github:openai/math',
            'github:rhysd/actionlint',
            'url:https://www.unicode.org/reports/tr39',
            'url:https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets',
        ]
        for sid in tri_shared:
            with self.subTest(tri_shared=sid):
                src=indexed[sid]
                self.assertCountEqual(
                    [u['plugin'] for u in src['uses']],
                    ['agentic-vault','semantic-crosscheck','node-pg-defense'],
                )
                npd_use=next(u for u in src['uses'] if u['plugin']=='node-pg-defense')
                self.assertEqual(npd_use['role'],'reference')
                self.assertEqual([row['file'] for row in npd_use['evidence']],['docs/references.md'])
                self.assertTrue(npd_use['evidence'][0]['url'].startswith(
                    f"https://github.com/Technoetic/node-pg-defense/blob/{snap['commit']}/docs/references.md#L"
                ))

    def test_sxc0370_references_cover_pg17_ddmin_crash_consistency_and_holm(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        snap=catalog['snapshots']['semantic-crosscheck']
        if snap['version']!='v0.37.0':
            self.skipTest('These citation locations describe the v0.37.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('url:https://www.postgresql.org/docs/17/xfunc-volatility.html','article'),
            ('url:https://www.postgresql.org/docs/17/catalog-pg-proc.html','article'),
            ('url:https://www.postgresql.org/docs/17/catalog-pg-rewrite.html','article'),
            ('url:https://www.postgresql.org/docs/17/catalog-pg-depend.html','article'),
            ('url:https://www.postgresql.org/docs/17/catalog-pg-attribute.html','article'),
            ('github:mfvanek/pg-index-health','project'),
            ('doi:10.1109/32.988498','paper'),
            ('arxiv:2601.04689','paper'),
        ]
        for sid,kind in expected_new:
            with self.subTest(new_source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('semantic-crosscheck','reference'))
                self.assertCountEqual([row['file'] for row in use['evidence']],['docs/releases/v0.37.0.md','THIRD_PARTY.md'])
        pg_idx=indexed['url:https://www.postgresql.org/docs/17/catalog-pg-index.html']
        sxc_idx=next(u for u in pg_idx['uses'] if u['plugin']=='semantic-crosscheck')
        self.assertEqual(len(sxc_idx['evidence']),6)
        self.assertCountEqual(
            [row['file'] for row in sxc_idx['evidence']],
            ['docs/releases/v0.32.0.md','THIRD_PARTY.md','docs/releases/v0.34.0.md','THIRD_PARTY.md','docs/releases/v0.37.0.md','THIRD_PARTY.md'],
        )
        for sid in (
            'url:https://www.usenix.org/conference/osdi14/technical-sessions/presentation/pillai',
            'github:madthanu/alice',
        ):
            with self.subTest(tri_shared=sid):
                src=indexed[sid]
                self.assertCountEqual([u['plugin'] for u in src['uses']],['agentic-vault','semantic-crosscheck','node-pg-defense'])
                sxc_use=next(u for u in src['uses'] if u['plugin']=='semantic-crosscheck')
                self.assertCountEqual([row['file'] for row in sxc_use['evidence']],['docs/releases/v0.37.0.md','THIRD_PARTY.md'])
        holm=indexed['doi:10.2307/4615733']
        self.assertEqual(holm['url'],'https://www.jstor.org/stable/4615733')
        self.assertEqual(set(holm['keys']),{'doi:10.2307/4615733','url:https://www.jstor.org/stable/4615733'})
        self.assertCountEqual([u['plugin'] for u in holm['uses']],['agentic-vault','semantic-crosscheck'])
        sxc_holm=next(u for u in holm['uses'] if u['plugin']=='semantic-crosscheck')
        self.assertCountEqual(
            [row['file'] for row in sxc_holm['evidence']],
            ['docs/releases/v0.37.0.md','THIRD_PARTY.md','docs/paired-release.md'],
        )
        tri_shared_all=[s['id'] for s in catalog['sources'] if len(s['uses'])==3]
        self.assertEqual(len(tri_shared_all),7)

    def test_av0610_references_cover_cve_recall_hygiene_and_savi(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        snap=catalog['snapshots']['agentic-vault']
        if snap['version']!='v0.61.0':
            self.skipTest('These citation locations describe the v0.61.0 release')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2025-59536','article',3),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-21852','article',3),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2025-54136','article',3),
            ('github:perufitlife/dotclaude-security','project',3),
            ('arxiv:2610.13227','paper',2),
            ('arxiv:2603.12277','paper',2),
            ('arxiv:2507.06185','paper',2),
            ('arxiv:2606.15828','paper',3),
            ('arxiv:2604.03081','paper',3),
            ('github:cisco-ai-defense/skill-scanner','project',3),
        ]
        for sid,kind,ev_count in expected_new:
            with self.subTest(new_source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('agentic-vault','reference'))
                self.assertEqual(len(use['evidence']),ev_count)
                for row in use['evidence']:
                    self.assertTrue(row['url'].startswith(
                        f"https://github.com/Technoetic/agentic-vault/blob/{snap['commit']}/"
                    ))
        for sid in (
            'doi:10.1093/jrsssb/qkae011',
            'doi:10.1214/23-sts894',
            'doi:10.1214/20-aos1991',
        ):
            with self.subTest(savi_shared=sid):
                src=indexed[sid]
                self.assertCountEqual([u['plugin'] for u in src['uses']],['agentic-vault','semantic-crosscheck'])
                av_use=next(u for u in src['uses'] if u['plugin']=='agentic-vault')
                self.assertEqual(len(av_use['evidence']),2)
        if catalog['snapshots'].get('node-pg-defense',{}).get('version')=='v0.3.0':
            # The v0.61.0 snapshot published 280 sources; dead-link exclusions leave the public catalog
            # but stay in the audit registry, so they are added back for this snapshot total.
            excluded_ids={entry['id'] for entry in json.loads((ROOT/'data/excluded-sources.json').read_text(encoding='utf8'))['sources']}
            registry=json.loads((ROOT/'data/registry.source.json').read_text(encoding='utf8'))
            retired=[s for s in merge_sources(registry['sources']) if s['id'] in excluded_ids]
            self.assertEqual(catalog['counts']['total']+len(retired),280)
            self.assertEqual(catalog['counts']['citations']+metrics(retired)['citations'],603)
            self.assertEqual(catalog['counts']['shared']+metrics(retired)['shared'],40)

    def test_npd040_references_cover_tls_auth_drivers_and_knvd_cves(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        snap=catalog['snapshots'].get('node-pg-defense')
        self.assertIsNotNone(snap)
        if snap['version']!='v0.4.0':
            self.skipTest('These citation locations describe the v0.4.0 snapshot')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('github:porsager/postgres','project'),
            ('github:gajus/slonik','project'),
            ('github:kysely-org/kysely','project'),
            ('github:drizzle-team/drizzle-orm','project'),
            ('github:vitaly-t/pg-promise','project'),
            ('github:datalanche/node-pg-format','project'),
            ('github:timescale/pgspot','project'),
            ('github:supabase/splinter','project'),
            ('github:github/codeql','project'),
            ('github:semgrep/semgrep-rules','project'),
            ('url:https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html','article'),
            ('url:https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html','article'),
            ('url:https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html','article'),
            ('url:https://www.postgresql.org/docs/17/ssl-tcp.html','article'),
            ('url:https://www.postgresql.org/docs/17/auth-pg-hba-conf.html','article'),
            ('url:https://www.postgresql.org/docs/17/auth-password.html','article'),
            ('url:https://www.postgresql.org/docs/17/logicaldecoding-explanation.html','article'),
            ('url:https://node-postgres.com/features/ssl','article'),
            ('url:https://knvd.krcert.or.kr/info/cve','article'),
            ('url:https://www.postgresql.org/support/security/CVE-2025-1094','article'),
            ('url:https://www.postgresql.org/support/security/CVE-2025-8714','article'),
            ('url:https://www.postgresql.org/support/security/CVE-2025-8715','article'),
            ('url:https://www.postgresql.org/support/security/CVE-2026-18408','article'),
            ('url:https://www.postgresql.org/support/security/CVE-2026-6471','article'),
            ('url:https://www.postgresql.org/support/security/CVE-2026-15741','article'),
            ('url:https://www.postgresql.org/support/security/CVE-2026-120154','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-107350','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2025-29744','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-39356','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-30951','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-34220','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-44680','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-84993','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-104872','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2025-48757','article'),
        ]
        self.assertEqual(len(expected_new),35)
        for sid,kind in expected_new:
            with self.subTest(new_source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('node-pg-defense','reference'))
                self.assertEqual([row['file'] for row in use['evidence']],['docs/references.md'])
                self.assertTrue(use['evidence'][0]['url'].startswith(
                    f"https://github.com/Technoetic/node-pg-defense/blob/{snap['commit']}/docs/references.md#L"
                ))
        all_npd_uses=[
            (source['id'],use)
            for source in catalog['sources']
            for use in source['uses']
            if use['plugin']=='node-pg-defense'
        ]
        self.assertEqual(len(all_npd_uses),81)
        for sid,use in all_npd_uses:
            with self.subTest(pinned_npd=sid):
                self.assertEqual(use['role'],'reference')
                self.assertEqual([row['file'] for row in use['evidence']],['docs/references.md'])
                self.assertTrue(use['evidence'][0]['url'].startswith(
                    f"https://github.com/Technoetic/node-pg-defense/blob/{snap['commit']}/docs/references.md#L"
                ))
        excluded_ids={entry['id'] for entry in json.loads((ROOT/'data/excluded-sources.json').read_text(encoding='utf8'))['sources']}
        registry=json.loads((ROOT/'data/registry.source.json').read_text(encoding='utf8'))
        retired=[s for s in merge_sources(registry['sources']) if s['id'] in excluded_ids]
        self.assertEqual(catalog['counts']['total']+len(retired),315)
        self.assertEqual(catalog['counts']['citations']+metrics(retired)['citations'],638)
        self.assertEqual(catalog['counts']['shared']+metrics(retired)['shared'],40)
        tri_shared_all=[s['id'] for s in catalog['sources'] if len(s['uses'])==3]
        self.assertEqual(len(tri_shared_all),7)

    def test_shirudo_tri_axis_release_links_all_three_plugins(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        snaps=catalog['snapshots']
        if (snaps['agentic-vault']['version'],snaps['semantic-crosscheck']['version'],snaps['node-pg-defense']['version'])!=('v0.62.0','v0.38.0','v0.5.0'):
            self.skipTest('These assertions describe the v0.62.0 / v0.38.0 / v0.5.0 tri-axis snapshot')
        indexed={source['id']:source for source in catalog['sources']}
        shirudo=indexed['github:shirudo-dev/shirudo']
        self.assertEqual(shirudo['kind'],'project')
        self.assertEqual(shirudo['url'],'https://github.com/shirudo-dev/shirudo')
        self.assertCountEqual([u['plugin'] for u in shirudo['uses']],['agentic-vault','semantic-crosscheck','node-pg-defense'])
        total_ev=sum(len(u['evidence']) for u in shirudo['uses'])
        self.assertEqual(total_ev,10)
        for u in shirudo['uses']:
            snap=snaps[u['plugin']]
            prefix=f"https://github.com/Technoetic/{u['plugin']}/blob/{snap['commit']}/"
            for row in u['evidence']:
                self.assertTrue(row['url'].startswith(prefix))
        tri_shared=[s['id'] for s in catalog['sources'] if len(s['uses'])==3]
        self.assertEqual(len(tri_shared),8)
        self.assertIn('github:shirudo-dev/shirudo',tri_shared)
        self.assertEqual(catalog['counts']['total'],315)
        self.assertEqual(catalog['counts']['shared'],41)
        self.assertEqual(catalog['counts']['citations'],647)

    def test_av063_release_adds_ten_verified_primary_sources(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        snaps=catalog['snapshots']
        if (snaps['agentic-vault']['version'],snaps['semantic-crosscheck']['version'],snaps['node-pg-defense']['version'])!=('v0.63.0','v0.38.0','v0.5.0'):
            self.skipTest('These assertions describe the v0.63.0 / v0.38.0 / v0.5.0 snapshot')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('arxiv:2611.29546','paper'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2025-61260','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2025-54135','article'),
            ('url:https://nvd.nist.gov/vuln/detail/CVE-2025-53773','article'),
            ('arxiv:2611.02611','paper'),
            ('arxiv:2611.06585','paper'),
            ('github:paulgb/emoji-encoder','project'),
            ('arxiv:2611.11571','paper'),
            ('arxiv:2611.06545','paper'),
            ('arxiv:2611.03223','paper'),
        ]
        av_commit=snaps['agentic-vault']['commit']
        prefix=f"https://github.com/Technoetic/agentic-vault/blob/{av_commit}/"
        for sid,kind in expected_new:
            with self.subTest(new_source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('agentic-vault','reference'))
                self.assertEqual(len(use['evidence']),3)
                for row in use['evidence']:
                    self.assertTrue(row['url'].startswith(prefix))
        self.assertEqual(catalog['counts']['total'],325)
        self.assertEqual(catalog['counts']['shared'],41)
        self.assertEqual(catalog['counts']['citations'],677)
        self.assertEqual(catalog['countsByPlugin']['agentic-vault']['total'],195)
        self.assertEqual(catalog['countsByPlugin']['agentic-vault']['citations'],384)

    def test_sxc039_release_adds_twelve_verified_primary_sources_and_two_crosslinks(self):
        catalog=json.loads((ROOT/'data/catalog.json').read_text(encoding='utf8'))
        snaps=catalog['snapshots']
        if (snaps['agentic-vault']['version'],snaps['semantic-crosscheck']['version'],snaps['node-pg-defense']['version'])!=('v0.63.0','v0.39.0','v0.5.0'):
            self.skipTest('These assertions describe the v0.63.0 / v0.39.0 / v0.5.0 snapshot')
        indexed={source['id']:source for source in catalog['sources']}
        expected_new=[
            ('url:https://www.postgresql.org/docs/17/libpq-connect.html','article',1),
            ('url:https://www.postgresql.org/docs/17/libpq-envars.html','article',1),
            ('url:https://www.postgresql.org/docs/17/catalog-pg-trigger.html','article',1),
            ('url:https://www.postgresql.org/docs/17/rules-materializedviews.html','article',1),
            ('url:https://www.postgresql.org/docs/17/functions-math.html','article',1),
            ('url:https://www.postgresql.org/docs/17/functions-sequence.html','article',1),
            ('url:https://www.postgresql.org/docs/17/ddl-constraints.html','article',1),
            ('url:https://www.postgresql.org/docs/18/catalog-pg-constraint.html','article',1),
            ('url:https://www.postgresql.org/docs/18/ddl-generated-columns.html','article',1),
            ('url:https://www.postgresql.org/docs/18/functions-uuid.html','article',1),
            ('arxiv:2611.20969','paper',2),
            ('arxiv:2610.36418','paper',1),
        ]
        sxc_commit=snaps['semantic-crosscheck']['commit']
        prefix=f"https://github.com/Technoetic/semantic-crosscheck/blob/{sxc_commit}/"
        for sid,kind,ev_count in expected_new:
            with self.subTest(new_source=sid):
                src=indexed[sid]
                self.assertEqual(src['kind'],kind)
                use,=src['uses']
                self.assertEqual((use['plugin'],use['role']),('semantic-crosscheck','reference'))
                self.assertEqual(len(use['evidence']),ev_count)
                for row in use['evidence']:
                    self.assertTrue(row['url'].startswith(prefix))
        create_fn=indexed['url:https://www.postgresql.org/docs/17/sql-createfunction.html']
        self.assertCountEqual([u['plugin'] for u in create_fn['uses']],['node-pg-defense','semantic-crosscheck'])
        sxc_fn=next(u for u in create_fn['uses'] if u['plugin']=='semantic-crosscheck')
        self.assertEqual([row['file'] for row in sxc_fn['evidence']],['docs/releases/v0.39.0.md'])
        coll=indexed['url:https://www.postgresql.org/docs/17/collation.html']
        sxc_coll=next(u for u in coll['uses'] if u['plugin']=='semantic-crosscheck')
        self.assertEqual(len(sxc_coll['evidence']),4)
        self.assertIn('docs/releases/v0.39.0.md',[row['file'] for row in sxc_coll['evidence']])
        self.assertEqual(catalog['counts']['total'],337)
        self.assertEqual(catalog['counts']['shared'],42)
        self.assertEqual(catalog['counts']['citations'],692)
        self.assertEqual(catalog['countsByPlugin']['semantic-crosscheck']['total'],110)
        self.assertEqual(catalog['countsByPlugin']['semantic-crosscheck']['citations'],225)
        self.assertEqual(catalog['countsByPlugin']['node-pg-defense']['shared'],31)

if __name__=='__main__':unittest.main()
