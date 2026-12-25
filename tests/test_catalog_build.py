"""From the registry to the published catalogue: which records get a card, what is counted, what the CSV holds."""
import csv
import io
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_catalog import build, exclusions, publish, read_json, to_csv, write_json
from catalog_rules import CatalogError
from documents import blob
from reference_identity import find_matches, repository

COMMITS = {'agentic-vault': 'a' * 40, 'epcis': 'b' * 40}
FILE = 'docs/references.md'
PAPER, CODE, LOST, NAME = 'arxiv:2601.00012', 'github:some/code', 'url:https://example.org/lost', 'name:a study somewhere'


def places(plugin, *lines):
    return [{'file': FILE, 'line': line, 'url': blob(plugin, COMMITS[plugin], FILE, line)} for line in lines]


def use(plugin, *lines):
    return {'plugin': plugin, 'role': 'reference', 'evidence': [{**place, 'excerpt': 'A quotation.'} for place in places(plugin, *lines)]}


def record(key, kind, title, *uses, url=None, **more):
    return {'id': key, 'kind': kind, 'title': title, 'url': url, 'keys': [key], 'aliases': [], 'tags': [], 'uses': list(uses), **more}


def address(key, see):
    return {'keys': [key], 'title': key, 'reason': 'tool', 'see': see, 'uses': [{'plugin': 'epcis', 'evidence': places('epcis', 20)}]}


def registry():
    return {'schemaVersion': 1,
            'snapshots': {plugin: {'version': 'v1.0.0', 'commit': commit, 'url': f'https://github.com/Technoetic/{repository(plugin)}/tree/{commit}'} for plugin, commit in COMMITS.items()},
            'cited': [address('github:some/tool', LOST), address('github:some/other', CODE)],
            'sources': [
                record(CODE, 'project', 'Some code', use('epcis', 9), url='https://github.com/some/code', related=[PAPER]),
                record(PAPER, 'paper', 'A memory', use('agentic-vault', 1, 2), use('epcis', 3), url='https://arxiv.org/abs/2601.00012', related=[CODE, LOST]),
                record(LOST, 'article', 'Lost page', use('epcis', 5), url='https://example.org/lost', keys=[LOST, 'name:lost page'], related=[PAPER]),
                record(NAME, 'research-name', 'A study somewhere', use('agentic-vault', 7))]}


def lost(key=LOST, **change):
    source = next(source for source in registry()['sources'] if source['id'] == key)
    return {'id': key, 'url': source['url'], 'title': source['title'], 'reason': 'http-404', 'checkedAt': '2026-12-01', **change}


class Cards(unittest.TestCase):
    def setUp(self):
        self.registry = registry()
        self.catalog = publish(self.registry, {LOST: lost()})
        self.cards = {source['id']: source for source in self.catalog['sources']}

    def test_a_lost_page_and_a_mere_name_get_no_card(self):
        self.assertEqual(set(self.cards), {PAPER, CODE})
        self.assertEqual(self.registry, registry(), 'the registry must keep every record')

    def test_a_lookup_still_says_where_they_were_seen(self):
        rows = {row['reason']: row for row in self.catalog['cited']}
        self.assertEqual(rows['gone'], {'keys': [LOST], 'title': 'Lost page', 'reason': 'gone', 'see': None, 'uses': [{'plugin': 'epcis', 'evidence': places('epcis', 5)}]})
        self.assertEqual((rows['named']['keys'], rows['named']['uses']), ([NAME], [{'plugin': 'agentic-vault', 'evidence': places('agentic-vault', 7)}]))
        for text, reason in (('https://www.example.org/lost/', 'gone'), ('A study somewhere', 'named')):
            found = find_matches(self.catalog, text)
            self.assertEqual((found['status'], [row['reason'] for row in found['cited']]), ('cited', [reason]))

    def test_a_mere_name_answers_for_the_number_it_is_known_by(self):
        records = registry()
        next(source for source in records['sources'] if source['id'] == NAME)['keys'].append('arxiv:2601.99999')
        catalog = publish(records, {LOST: lost()})
        self.assertEqual([row['keys'] for row in catalog['cited'] if row['reason'] == 'named'], [[NAME, 'arxiv:2601.99999']])
        found = find_matches(catalog, 'https://arxiv.org/abs/2601.99999')
        self.assertEqual((found['status'], found['basis'], [row['title'] for row in found['cited']]), ('cited', 'identifier', ['A study somewhere']))

    def test_nothing_points_at_a_record_without_a_card(self):
        self.assertEqual(self.cards[PAPER]['related'], [CODE])
        self.assertEqual([row['see'] for row in self.catalog['cited'][:2]], [None, CODE])
        alone, = publish(registry(), {LOST: lost(), CODE: lost(CODE)})['sources']
        self.assertNotIn('related', alone)

    def test_counts_are_those_of_the_cards(self):
        self.assertEqual(self.catalog['counts'], {'paper': 1, 'project': 1, 'article': 0, 'format': 0, 'total': 2, 'shared': 1, 'citations': 4})
        self.assertEqual(self.catalog['countsByPlugin'], {
            'agentic-vault': {'paper': 1, 'project': 0, 'article': 0, 'format': 0, 'total': 1, 'shared': 1, 'citations': 2},
            'epcis': {'paper': 1, 'project': 1, 'article': 0, 'format': 0, 'total': 2, 'shared': 1, 'citations': 2}})

    def test_the_order_does_not_depend_on_the_registry(self):
        data = registry()
        data['sources'].append(record('arxiv:2601.00011', 'paper', 'a map', use('epcis', 11), url='https://arxiv.org/abs/2601.00011'))
        first = publish(data, {})
        data['sources'].reverse()
        self.assertEqual(publish(data, {})['sources'], first['sources'])
        self.assertEqual([source['title'] for source in first['sources'] if source['kind'] == 'paper'], ['a map', 'A memory'])


class Exclusions(unittest.TestCase):
    def test_one_that_does_not_match_the_registry_is_refused(self):
        unknown = 'arxiv:2601.00099'
        for key, entry in ((LOST, lost(url='https://example.org/other')), (LOST, lost(title='Another page')), (unknown, lost(id=unknown))):
            with self.subTest(entry), self.assertRaisesRegex(CatalogError, re.escape(key)):
                publish(registry(), {key: entry})

    def test_one_needs_a_lost_address_and_a_day(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'data').mkdir()
            for change in ({'reason': 'http-403'}, {'reason': None}, {'checkedAt': None}, {'checkedAt': '1 December'}):
                write_json(root / 'data/excluded-sources.json', {'sources': [lost(**change)]})
                with self.subTest(change), self.assertRaisesRegex(CatalogError, re.escape(LOST)):
                    exclusions(root)


class Spreadsheet(unittest.TestCase):
    def test_a_line_for_each_card_with_all_its_places(self):
        catalog = publish(registry(), {LOST: lost()})
        rows = list(csv.DictReader(io.StringIO(to_csv(catalog))))
        self.assertEqual([row['id'] for row in rows], [source['id'] for source in catalog['sources']])
        for row, source in zip(rows, catalog['sources']):
            self.assertEqual(row['plugins'].split('; '), [use['plugin'] for use in source['uses']])
            self.assertEqual(row['evidence_urls'].split('; '), [place['url'] for use in source['uses'] for place in use['evidence']])

    def test_no_cell_starts_a_formula(self):
        for start in '=+-@\t\r':
            with self.subTest(start):
                self.assertIn(f"'{start}SUM(A1)", to_csv({'sources': [record(PAPER, 'paper', f'{start}SUM(A1)', use('epcis', 1))]}))
        self.assertNotIn("'", to_csv({'sources': [record(PAPER, 'paper', 'a=b - c', use('epcis', 1))]}))


class PublishedFiles(unittest.TestCase):
    def test_they_are_what_a_build_of_the_registry_writes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'data').mkdir()
            for name in ('registry.source.json', 'excluded-sources.json'):
                shutil.copy(ROOT / 'data' / name, root / 'data')
            build(root)
            for name in ('catalog.json', 'catalog.csv'):
                self.assertTrue((root / 'data' / name).read_bytes() == (ROOT / 'data' / name).read_bytes(), f'{name} is not a build of the registry: run scripts/registry.py build')

    def test_every_exclusion_tells_how_it_was_checked(self):
        for entry in read_json(ROOT / 'data/excluded-sources.json')['sources']:
            self.assertTrue(entry['checks'] and all(check.strip() for check in entry['checks']), entry['id'])

    def test_they_hold_no_credential_local_path_or_mail_address(self):
        private = re.compile(r'(?<![a-z])[a-z]:[\\/](?!/)|[\w.%+-]+@[a-z0-9.-]+\.[a-z]{2,}|\b(?:gh[opsu]_|github_pat_|op_u_|sk-)[a-z0-9_]{16,}', re.I)
        for path in sorted((ROOT / 'data').glob('*.json')):
            found = private.search(json.dumps(read_json(path), ensure_ascii=False))
            self.assertIsNone(found, f'{path.name}: {found}')


if __name__ == '__main__':
    unittest.main()
