"""From an address in a document to a card in the catalogue, and what the tool refuses on the way."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import registry as tool
from catalog_rules import CatalogError
from documents import blob
from reference_identity import find_matches, repository

COMMITS = {'agentic-vault': 'a' * 40, 'epcis': 'b' * 40}
OLD, NEW = 'arxiv:2601.00012', 'arxiv:2602.00034'
HOME = 'url:https://memory.example.org/paper'
DOCUMENTS = {
    'agentic-vault': {
        'docs/references.md': ['The memory follows [Example Memory](https://arxiv.org/abs/2601.00012).', '', 'The search follows [New Search](https://arxiv.org/abs/2602.00034).'],
        'docs/guide.md': ['New Search (arXiv:2602.00034) also ranks the notes.', '', 'New Search (arXiv:2602.00034) again.'],
        'docs/more.md': ['Read arXiv:2602.00034 for the proof.'],
        'docs/releases/v1.md': ['This release adds arXiv:2602.00034.']},
    'epcis': {'README.md': ['Events are sorted as in arXiv:2602.00034.', '', 'They are kept as in arXiv:2601.00012.', '', 'Install it with https://github.com/some/tool first.']}}
FACTS = {'kind': 'paper', 'title': 'New Search', 'year': 2026, 'yearBasis': 'first-version', 'firstAuthor': 'Ada Lovelace', 'authorCount': 2}
SUMMARY, PURPOSE = '노트에서 필요한 부분을 찾아 순서대로 늘어놓는 방법을 제안한 논문', '노트를 찾아 순서대로 보여 주는 기능에 이 방법을 넣었습니다.'


class Documents:
    def __init__(self, checkouts=None):
        pass

    def at(self, plugin, commit):
        assert commit == COMMITS[plugin]
        return DOCUMENTS[plugin]


def quoted(plugin, file, line):
    return {'file': file, 'line': line, 'url': blob(plugin, COMMITS[plugin], file, line), 'excerpt': DOCUMENTS[plugin][file][line - 1]}


def registry():
    return {'schemaVersion': 1, 'updatedAt': '2026-01-01T00:00:00+00:00',
            'topics': [{'name': '기타', 'text': '다른 주제에 들지 않는 자료'}, {'name': '에이전트 기억·검색', 'text': '장기 기억, 검색'}],
            'snapshots': {plugin: {'version': 'v1.0.0', 'commit': commit, 'url': f'https://github.com/Technoetic/{repository(plugin)}/tree/{commit}'} for plugin, commit in COMMITS.items()},
            'cited': [],
            'sources': [{'id': OLD, 'kind': 'paper', 'title': 'Example Memory', 'url': 'https://arxiv.org/abs/2601.00012', 'year': 2026, 'yearBasis': 'first-version',
                         'summary': '지난 대화에서 필요한 기억을 골라 오는 방법을 제안한 논문', 'tags': ['에이전트 기억·검색'], 'keys': [OLD], 'aliases': ['Exmem'],
                         'uses': [{'plugin': 'agentic-vault', 'role': 'reference', 'status': 'applied', 'purpose': '지난 기록에서 필요한 노트를 골라 오는 기능에 넣었습니다.',
                                   'evidence': [quoted('agentic-vault', 'docs/references.md', 1)]}]}]}


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.sheet = self.root / 'sheet.json'
        for name in ('data', 'docs', 'src/screens'):
            (self.root / name).mkdir(parents=True)
        self.write('data/registry.source.json', registry())
        self.write('data/excluded-sources.json', {'schemaVersion': 1, 'policy': 'test', 'sources': []})
        self.write('docs/artwork.json', {'covers': [{'number': 1, 'source': OLD, 'caption': 'MEMORY', 'file': 'media/cards/card-1-memory.webp'}]})
        for name, stand_in in (('Documents', Documents), ('release_history.write', lambda root: self.lists.append(root))):
            target = patch(f'registry.{name}', stand_in)
            target.start()
            self.addCleanup(target.stop)
        self.lists, self.asked = [], []

    def write(self, name, value):
        (self.root / name).write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')

    def read(self, name):
        return json.loads((self.root / name).read_text(encoding='utf-8'))

    def ask(self, address):
        self.asked.append(address)
        return FACTS if '2602.00034' in address else None

    def run_tool(self, *words):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = tool.main([*map(str, words)], self.root, self.ask)
        return code, out.getvalue() + err.getvalue()

    def cards(self, *command):
        self.assertEqual(self.run_tool(*command, '--out', self.sheet)[0], 0)
        return {card['id']: card for card in self.read('sheet.json')['cards']}

    def apply(self, *cards):
        self.write('sheet.json', {'cards': cards})
        return self.run_tool('apply', self.sheet)

    def refused(self, *cards, say):
        before = (self.root / 'data/registry.source.json').read_bytes()
        code, said = self.apply(*cards)
        self.assertNotEqual(code, 0)
        self.assertIn(say, said)
        self.assertEqual((self.root / 'data/registry.source.json').read_bytes(), before)
        self.assertFalse((self.root / 'data/catalog.json').exists())


class Scan(Case):
    def test_one_draft_for_each_address_with_facts_and_quotations(self):
        cards = self.cards('scan')
        self.assertEqual(set(cards), {OLD, NEW, 'github:some/tool'})
        draft = cards[NEW]
        self.assertEqual({name: draft[name] for name in FACTS}, FACTS)
        self.assertEqual([draft[name] for name in ('url', 'keys', 'summary', 'tags', 'reason', 'see')], ['https://arxiv.org/abs/2602.00034', [NEW], '', [], '', ''])
        self.assertEqual([(use['plugin'], use['status'], use['purpose']) for use in draft['uses']], [('agentic-vault', '', ''), ('epcis', '', '')])
        # The reference list first, one line per file, three at most, so the release note stays out.
        self.assertEqual([(row['file'], row['line']) for row in draft['uses'][0]['evidence']], [('docs/references.md', 3), ('docs/guide.md', 1), ('docs/more.md', 1)])
        self.assertEqual(draft['uses'][1]['evidence'], [quoted('epcis', 'README.md', 1)])
        self.assertEqual(len(self.asked), 2)

    def test_a_known_source_gets_a_blank_use_and_keeps_its_text(self):
        card = self.cards('scan')[OLD]
        self.assertEqual([(use['plugin'], use['purpose']) for use in card['uses']], [('agentic-vault', registry()['sources'][0]['uses'][0]['purpose']), ('epcis', '')])
        self.assertEqual(card['summary'], registry()['sources'][0]['summary'])

    def test_nobody_answers(self):
        draft = self.cards('scan')['github:some/tool']
        self.assertEqual([draft[name] for name in ('kind', 'title', 'year')], ['project', '', None])

    def test_the_worksheet_lists_what_may_be_written(self):
        self.cards('scan')
        sheet = self.read('sheet.json')
        self.assertEqual(list(sheet['topics']), ['기타', '에이전트 기억·검색'])
        self.assertIn('applied', sheet['statuses'])
        self.assertIn('tool', sheet['reasons'])
        self.assertNotIn('gone', sheet['reasons'])


class Apply(Case):
    def filled(self):
        cards = self.cards('scan')
        for use in cards[NEW]['uses'] + cards[OLD]['uses'][1:]:
            use.update(status='applied', purpose=PURPOSE)
        cards[NEW].update(summary=SUMMARY, tags=['에이전트 기억·검색'])
        cards['github:some/tool'].update(title='some/tool', reason='tool')
        return cards

    def test_the_whole_way(self):
        code, said = self.apply(*self.filled().values())
        self.assertEqual(code, 0, said)
        self.assertIn('카드 2장, 인용 6곳', said)
        self.assertTrue(said.rstrip().endswith(NEW), 'the card without a picture is named')
        catalog, records = self.read('data/catalog.json'), self.read('data/registry.source.json')
        self.assertEqual([source['id'] for source in catalog['sources']], [OLD, NEW])
        self.assertEqual(find_matches(catalog, 'arXiv:2602.00034v2')['status'], 'known')
        self.assertNotIn('reason', records['sources'][1])
        self.assertGreater(records['updatedAt'], '2026-01-01T00:00:00+00:00')
        self.assertEqual(catalog['updatedAt'], records['updatedAt'])
        self.assertIn('2602.00034', (self.root / 'data/catalog.csv').read_text(encoding='utf-8-sig'))
        self.assertIn(OLD, (self.root / 'src/screens/artwork-index.mjs').read_text(encoding='utf-8'))
        self.assertEqual(self.lists, [self.root])
        self.assertEqual(self.run_tool('check', '--quotations'), (0, '문제가 없습니다.\n'))
        self.assertEqual(self.cards('scan'), {})

    def test_a_reason_makes_an_address_row(self):
        self.apply(*self.filled().values())
        address = {name: value for name, value in quoted('epcis', 'README.md', 5).items() if name != 'excerpt'}
        self.assertEqual(self.read('data/registry.source.json')['cited'],
                         [{'keys': ['github:some/tool'], 'title': 'some/tool', 'reason': 'tool', 'see': None, 'uses': [{'plugin': 'epcis', 'evidence': [address]}]}])

    def test_blanks_are_refused(self):
        for name, value, say in (('summary', '', 'empty summary'), ('tags', [], 'one to three known topics'), ('tags', ['없는 주제'], 'one to three known topics'), ('title', '', 'empty title')):
            with self.subTest(name):
                cards = self.filled()
                cards[NEW][name] = value
                self.refused(*cards.values(), say=say)
        cards = self.filled()
        cards[NEW]['uses'][0]['purpose'] = ''
        self.refused(*cards.values(), say='empty purpose')

    def test_poor_words_are_listed(self):
        cards = self.filled()
        cards[NEW]['summary'] = '노트를 찾는 논문'
        cards[NEW]['uses'][0]['purpose'] = PURPOSE[:-1]
        self.refused(*cards.values(), say='고칠 것 2건')

    def test_unknown_fields_and_a_reason_on_a_card_are_refused(self):
        cards = self.filled()
        self.refused({**cards[NEW], 'notes': 'x'}, say='unknown field notes')
        self.refused({**cards[OLD], 'reason': 'tool'}, say='already has a card')
        self.refused({**cards[NEW], 'see': 'arxiv:2603.00001'}, say='arxiv:2603.00001')


class SameSource(Case):
    def joined(self, **more):
        card = {'id': HOME, 'kind': 'article', 'title': 'Example Memory, the project page', 'url': HOME[4:], 'year': None, 'summary': '', 'tags': [], 'keys': [HOME], 'aliases': ['EXMEM'],
                'uses': [{'plugin': 'agentic-vault', 'role': 'reference', 'status': '', 'purpose': '', 'evidence': [quoted('agentic-vault', 'docs/references.md', 1), quoted('agentic-vault', 'docs/more.md', 1)]},
                         {'plugin': 'epcis', 'role': 'reference', 'status': 'partial', 'purpose': PURPOSE, 'evidence': [quoted('epcis', 'README.md', 3)]}], 'see': OLD, **more}
        code, said = self.apply(card)
        self.assertEqual(code, 0, said)
        return self.read('data/registry.source.json')['sources']

    def test_a_second_address_joins_the_card(self):
        record, = self.joined()
        self.assertEqual(record['keys'], [OLD, HOME])
        self.assertEqual(sorted(record['aliases']), ['Example Memory, the project page', 'Exmem'])
        self.assertEqual([(row['file'], row['line']) for row in record['uses'][0]['evidence']], [('docs/references.md', 1), ('docs/more.md', 1)])
        self.assertEqual(record['uses'][0]['purpose'], registry()['sources'][0]['uses'][0]['purpose'])
        self.assertEqual((record['uses'][1]['plugin'], record['uses'][1]['status']), ('epcis', 'partial'))
        self.assertEqual(find_matches(self.read('data/catalog.json'), HOME[4:])['matches'][0]['id'], OLD)

    def test_two_cards_become_one_and_nobody_points_at_the_old_one(self):
        data = registry()
        other = {**data['sources'][0], 'id': HOME, 'title': 'Example Memory, the project page', 'kind': 'article', 'url': HOME[4:], 'year': None, 'keys': [HOME], 'aliases': [], 'related': [NEW]}
        del other['yearBasis']
        third = {**data['sources'][0], 'id': NEW, 'title': 'New Search', 'url': 'https://arxiv.org/abs/2602.00034', 'keys': [NEW], 'aliases': [], 'related': [HOME]}
        data['sources'] += [other, third]
        self.write('data/registry.source.json', data)
        card = self.cards('open', HOME)[HOME]
        card['see'] = OLD
        code, said = self.apply(card)
        self.assertEqual(code, 1, 'the card it joined does not point back yet')
        self.assertIn('does not point back', said)
        old = self.cards('open', OLD)[OLD]
        old['related'] = [NEW]
        code, said = self.apply(old, card)
        self.assertEqual(code, 0, said)
        records = {source['id']: source for source in self.read('data/registry.source.json')['sources']}
        self.assertEqual((set(records), records[NEW]['related'], records[OLD]['related']), ({OLD, NEW}, [OLD], [NEW]))


class Existing(Case):
    def test_open_and_change(self):
        card = self.cards('open', OLD)[OLD]
        card['summary'] = SUMMARY
        self.assertEqual(self.apply(card)[0], 0)
        expected = registry()['sources'][0] | {'summary': SUMMARY}
        self.assertEqual(self.read('data/registry.source.json')['sources'], [expected])

    def test_an_unknown_name(self):
        code, said = self.run_tool('open', 'arxiv:2603.00001')
        self.assertEqual(code, 2)
        self.assertIn('없는 이름입니다', said)

    def test_a_lost_page_leaves_the_cards_and_comes_back(self):
        self.assertEqual(self.run_tool('gone', OLD, 404)[0], 0)
        entry, = self.read('data/excluded-sources.json')['sources']
        self.assertEqual((entry['id'], entry['reason']), (OLD, 'http-404'))
        catalog = self.read('data/catalog.json')
        self.assertEqual((catalog['sources'], [row['reason'] for row in catalog['cited']]), ([], ['gone']))
        self.assertEqual(self.run_tool('back', OLD)[0], 0)
        self.assertEqual(self.read('data/excluded-sources.json')['sources'], [])
        self.assertEqual(len(self.read('data/catalog.json')['sources']), 1)
        self.assertEqual(self.run_tool('gone', NEW, 404)[0], 2)

    def test_check_names_the_problem(self):
        data = registry()
        data['sources'][0]['uses'][0]['evidence'][0]['excerpt'] = 'Words that nobody wrote.'
        self.write('data/registry.source.json', data)
        self.assertEqual(self.run_tool('check')[0], 0)
        code, said = self.run_tool('check', '--quotations')
        self.assertEqual(code, 1)
        self.assertIn('the quotation is not in the document', said)


class Joining(unittest.TestCase):
    def test_a_missing_partner_is_refused(self):
        card = registry()['sources'][0] | {'related': ['arxiv:2603.00001']}
        with self.assertRaises(CatalogError):
            tool.merge(registry(), [card])


if __name__ == '__main__':
    unittest.main()
