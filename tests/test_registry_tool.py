"""From an address in a document to a card in the catalogue, and what the tool refuses on the way."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import warnings
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import registry as tool
from documents import blob
from metadata import Asker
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
JOURNAL = '10.1145/3000001.3000002'
ARXIV_PAGE = ('<meta name="citation_title" content="New Search" /><meta name="citation_author" content="Lovelace, Ada" /><meta name="citation_author" content="Hopper, Grace" />'
              '<meta name="citation_date" content="2026/02/03" />')
SUMMARY, PURPOSE = '노트에서 필요한 부분을 찾아 순서대로 늘어놓는 방법을 제안한 논문', '노트를 찾아 순서대로 보여 주는 기능에 이 방법을 넣었습니다.'


class NoTime:
    """A clock that never makes a test wait."""

    def monotonic(self):
        return 0

    def sleep(self, seconds):
        pass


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
        for name, stand_in in (('Documents', Documents), ('release_history.write', lambda root: self.lists.append(root)), ('release_history.commits', lambda root: ['a' * 40])):
            target = patch(f'registry.{name}', stand_in)
            target.start()
            self.addCleanup(target.stop)
        self.lists, self.asked, self.pages = [], [], {}

    def write(self, name, value):
        (self.root / name).write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')

    def read(self, name):
        return json.loads((self.root / name).read_text(encoding='utf-8'))

    def get(self, url, accept='*/*'):
        """The publishers: one arXiv record, and whatever a test puts into self.pages."""
        self.asked.append(url)
        page = {'https://arxiv.org/abs/2602.00034': ARXIV_PAGE, **self.pages}.get(url)
        if page is None:
            raise HTTPError(url, 404, 'no', {}, None)
        return page if isinstance(page, str) else json.dumps(page)

    def run_tool(self, *words):
        out, err = io.StringIO(), io.StringIO()
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', ResourceWarning)
            with redirect_stdout(out), redirect_stderr(err):
                code = tool.main([*map(str, words)], self.root, Asker(self.get, NoTime()))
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
        self.assertEqual(self.asked.count('https://api.github.com/repos/some/tool'), 1)

    def test_a_paper_gets_its_other_official_number(self):
        self.pages = {'https://arxiv.org/abs/2602.00034': ARXIV_PAGE + f'<meta name="citation_doi" content="{JOURNAL}" />',
                      'https://api.crossref.org/works/10.1145%2F3000001.3000002': {'message': {'title': ['New search.']}}}
        self.assertEqual(self.cards('scan')[NEW]['keys'], [NEW, 'doi:' + JOURNAL])
        self.pages['https://api.crossref.org/works/10.1145%2F3000001.3000002']['message']['title'] = ['Another paper']
        self.assertEqual(self.cards('scan')[NEW]['keys'], [NEW])

    def test_two_numbers_of_one_paper_make_one_draft_or_lead_to_the_card(self):
        self.pages = {'https://arxiv.org/abs/2602.00034': ARXIV_PAGE + f'<meta name="citation_doi" content="{JOURNAL}" />',
                      'https://api.crossref.org/works/10.1145%2F3000001.3000002': {'message': {'title': ['New Search']}},
                      f'https://api.semanticscholar.org/graph/v1/paper/DOI:{JOURNAL}?fields=title,externalIds': {'title': 'New Search', 'externalIds': {'ArXiv': '2602.00034', 'DOI': JOURNAL}}}
        cites = {**DOCUMENTS, 'epcis': {'README.md': [f'Events are sorted as in https://doi.org/{JOURNAL}.']}}
        with patch.dict(DOCUMENTS, cites):
            draft = self.cards('scan')[NEW]
            self.assertEqual([use['plugin'] for use in draft['uses']], ['agentic-vault', 'epcis'])
            data = registry()
            data['sources'][0].update(id=NEW, keys=[NEW], url='https://arxiv.org/abs/2602.00034')
            data['sources'][0]['uses'][0]['evidence'] = [quoted('agentic-vault', 'docs/references.md', 3)]
            self.write('data/registry.source.json', data)
            self.assertEqual(self.cards('scan')['doi:' + JOURNAL]['see'], NEW)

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
        for name, value, say in (('summary', '', 'summary: 비어 있습니다'), ('tags', [], '서로 다른 주제를 1~3개'), ('tags', ['모르는 주제'], '없는 주제입니다: 모르는 주제'), ('title', '', 'title: 비어 있습니다')):
            with self.subTest(name):
                cards = self.filled()
                cards[NEW][name] = value
                self.refused(*cards.values(), say=say)
        cards = self.filled()
        cards[NEW]['uses'][0]['purpose'] = ''
        self.refused(*cards.values(), say='uses[agentic-vault].purpose: 비어 있습니다')

    def test_every_problem_of_every_card_is_listed_at_once(self):
        cards = self.cards('scan')
        cards[NEW]['tags'] = ['없던 주제']
        said = self.apply(*cards.values())[1]
        for text in (f'  {NEW}\n', '  github:some/tool\n', f'  {OLD}\n', '없는 주제입니다: 없던 주제', 'summary: 비어 있습니다', 'title: 비어 있습니다', 'uses[epcis].purpose: 비어 있습니다', 'uses[epcis].status: 비어 있습니다'):
            self.assertIn(text, said)
        self.assertNotRegex(said, r'(?i)\b(is|has|needs|must|unknown|empty)\b')

    def test_poor_words_are_listed(self):
        cards = self.filled()
        cards[NEW]['summary'] = '노트를 찾는 논문'
        cards[NEW]['uses'][0]['purpose'] = PURPOSE[:-1]
        self.refused(*cards.values(), say='고칠 것 2건')

    def test_a_card_of_no_usual_shape_does_not_hide_the_others(self):
        cards = self.filled()
        cards[NEW]['title'] = None
        cards[OLD]['summary'] = ''
        said = self.apply(*cards.values())[1]
        for text in ('title: 비어 있습니다', 'summary: 비어 있습니다', '고칠 것 2건'):
            self.assertIn(text, said)

    def test_unknown_fields_and_a_reason_on_a_card_are_refused(self):
        cards = self.filled()
        self.refused({**cards[NEW], 'notes': 'x'}, say='notes: 모르는 칸입니다: "x"')
        self.refused({**cards[OLD], 'reason': 'tool'}, say='이미 카드가 있는 자료입니다')
        self.refused({**cards[NEW], 'see': 'arxiv:2603.00001'}, say='이어 붙일 카드가 없습니다: arxiv:2603.00001')
        self.refused({**cards[NEW], 'reason': 'tool'}, say='카드의 글도 적혀 있습니다(summary, tags')

    def test_a_broken_sheet_is_named_with_the_place(self):
        for text, say in (('{"cards": [\n  {"id": "a",}]}', 'sheet.json 2행'), ('{}', 'sheet.json: cards 목록이 없습니다'), ('{"cards": [{}]}', 'sheet.json: cards의 항목마다 id')):
            with self.subTest(text):
                self.sheet.write_text(text, encoding='utf-8')
                code, said = self.run_tool('apply', self.sheet)
                self.assertEqual(code, 2)
                self.assertIn(say, said)

    def test_a_sheet_from_before_a_release_moves_to_the_new_lines(self):
        cards, data = self.filled(), registry()
        old, new = COMMITS['epcis'], 'c' * 40
        self.addCleanup(patch.dict(COMMITS, {'epcis': new}).stop)
        patch.dict(COMMITS, {'epcis': new}).start()
        with patch.dict(DOCUMENTS, {'epcis': {'README.md': ['A new first line.', '', *DOCUMENTS['epcis']['README.md']]}}):
            data['snapshots']['epcis'].update(version='v1.1.0', commit=new, url=data['snapshots']['epcis']['url'].replace(old, new))
            self.write('data/registry.source.json', data)
            code, said = self.apply(*cards.values())
            self.assertEqual(code, 0, said)
            self.assertIn('인용문 3곳을 새 릴리스의 줄로', said)
            records = {source['id']: source for source in self.read('data/registry.source.json')['sources']}
            self.assertEqual(records[NEW]['uses'][1]['evidence'], [quoted('epcis', 'README.md', 3)])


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
        self.assertIn('그 카드의 related에 이 카드가 없습니다', said)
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

    def test_a_bare_name_gets_the_number_it_is_known_by(self):
        data = registry()
        name = {'id': 'name:other study', 'kind': 'research-name', 'title': 'Other Study', 'url': None, 'year': None, 'tags': ['기타'], 'keys': ['name:other study'], 'aliases': [],
                'uses': [{'plugin': 'epcis', 'role': 'unresolved', 'evidence': [quoted('epcis', 'README.md', 5)]}]}
        data['sources'].append(name)
        self.write('data/registry.source.json', data)
        cards = self.cards('open', name['id'])
        cards[name['id']]['keys'].append('arxiv:2603.00056')
        code, said = self.apply(*cards.values())
        self.assertEqual(code, 0, said)
        self.assertEqual(self.read('data/registry.source.json')['sources'][1], {**name, 'keys': ['name:other study', 'arxiv:2603.00056']})
        self.assertEqual(find_matches(self.read('data/catalog.json'), 'arXiv:2603.00056')['status'], 'cited')

    def test_changed_facts_are_printed(self):
        card = self.cards('open', 'https://arxiv.org/pdf/2601.00012v3')[OLD]
        self.assertNotIn('이미 있던 카드에서', self.apply(card)[1])
        card.update(title='Example Memorry', firstAuthor='Ada Lovelace', keys=[OLD, HOME])
        card['uses'][0]['status'] = 'partial'
        said = self.apply(card)[1]
        for text in ('title: Example Memory → Example Memorry', 'firstAuthor: (없음) → Ada Lovelace', f'keys: {OLD} → {OLD}, {HOME}', 'uses[agentic-vault].status: applied → partial'):
            self.assertIn(text, said)

    def test_the_publisher_is_asked_again(self):
        page = '<meta name="citation_title" content="Example Memory" /><meta name="citation_author" content="Hopper, Grace" /><meta name="citation_date" content="2026/01/02" /><meta name="citation_doi" content="{}" />'
        self.pages = {'https://arxiv.org/abs/2601.00012': page.format(JOURNAL), 'https://api.crossref.org/works/10.1145%2F3000001.3000002': {'message': {'title': ['Example memory']}}}
        code, said = self.run_tool('check', '--facts', OLD)
        self.assertEqual(code, 0, 'a difference is for a person to judge')
        for text in ('firstAuthor: (없음) → Grace Hopper', f'keys: 빠진 번호 doi:{JOURNAL}', '카드 1장: 다른 것 1장'):
            self.assertIn(text, said)
        self.assertNotIn('title:', said)
        self.pages = {}
        said = self.run_tool('check', '--facts')[1]
        self.assertIn(f'다른 것 0장(대장 → 발행처), 확인하지 못함 1장\n  {OLD}\n', said)

    def commit(self):
        for words in (['init', '-q'], ['add', 'data'], ['-c', 'user.name=t', '-c', 'user.email=t@example.org', 'commit', '-qm', 'before', '--no-gpg-sign']):
            subprocess.run(['git', '-C', str(self.root), *words], check=True, capture_output=True)

    def test_only_cards_that_changed_since_a_revision_are_asked_about(self):
        data = registry()
        old, = data['sources']
        data['sources'] = [{**old, 'id': f'arxiv:2601.0{at:04}', 'keys': [f'arxiv:2601.0{at:04}'], 'url': f'https://arxiv.org/abs/2601.0{at:04}', 'title': f'Study {at}', 'aliases': []} for at in range(100, 170)]
        self.write('data/registry.source.json', data)
        self.commit()
        same, summary, year, basis, author, count, keys, title, *_ = data['sources']
        summary['summary'] = SUMMARY
        year['year'], basis['yearBasis'], author['firstAuthor'], count['authorCount'], title['title'] = 2025, 'published', 'Ada Lovelace', 3, 'Another study'
        keys['keys'].append('doi:10.1145/1')
        data['sources'].append({**old, 'aliases': []})
        self.write('data/registry.source.json', data)
        said = self.run_tool('check', '--facts', '--since', 'HEAD')[1]
        wanted = [source['url'] for source in (year, basis, author, count, keys, title, old)]
        self.assertEqual([url for url in dict.fromkeys(self.asked) if url.startswith('https://arxiv.org/')], wanted)
        self.assertIn('발행처에 물은 카드 7장', said)
        self.assertNotIn('나머지', said)
        self.assertIn('발행처에 물은 카드 0장', self.run_tool('check', '--facts', same['id'], '--since', 'HEAD')[1])
        for source in data['sources']:
            source['year'] = 2024
        # A page without a number behind it waits until the others were asked.
        same.update(id='url:https://example.org/page', keys=['url:https://example.org/page'], url='https://example.org/page')
        self.write('data/registry.source.json', data)
        said = self.run_tool('check', '--facts', '--since', 'HEAD')[1]
        self.assertIn('나머지 11장은 묻지 않았습니다', said)
        self.assertIn('발행처에 물은 카드 60장', said)
        self.assertNotIn('https://example.org/page', self.asked)

    def test_a_revision_that_cannot_be_read_is_named(self):
        self.commit()
        for ref in ('no-such-branch', '--output=lost'):
            with self.subTest(ref):
                code, said = self.run_tool('check', '--facts', f'--since={ref}')
                self.assertEqual((code, self.asked), (2, []))
                self.assertIn(f'이 판의 대장을 읽지 못했습니다: {ref}', said)
        with self.assertRaises(SystemExit):
            self.run_tool('check', '--since', 'HEAD')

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

    def files(self):
        return {str(path.relative_to(self.root)): path.read_bytes() for path in sorted(self.root.rglob('*')) if path.is_file() and path != self.sheet}

    def test_without_the_history_of_git_no_file_changes(self):
        card = self.cards('open', OLD)[OLD]
        self.write('sheet.json', {'cards': [card | {'aliases': ['Exmem', 'Example Recall']}]})
        before = self.files()
        with patch('registry.release_history.commits', side_effect=ValueError('갱신 이력을 셀 git 이력이 없습니다')):
            for words in (('apply', self.sheet), ('gone', OLD, 404), ('back', OLD), ('build',)):
                with self.subTest(words[0]):
                    code, said = self.run_tool(*words)
                    self.assertEqual((code, self.files()), (2, before))
                    self.assertIn('git 이력이 없습니다', said)

    def test_a_card_that_was_taken_down_is_put_back_before_its_title_changes(self):
        self.run_tool('gone', OLD, 404)
        card, before = self.cards('open', OLD)[OLD] | {'title': 'Another Memory'}, self.files()
        code, said = self.apply(card)
        self.assertEqual((code, self.files()), (2, before))
        self.assertIn('registry.py back', said)
        self.run_tool('back', OLD)
        self.assertEqual(self.apply(card)[0], 0)

    def test_check_names_the_problem(self):
        data = registry()
        data['sources'][0]['uses'][0]['evidence'][0]['excerpt'] = 'Words that nobody wrote.'
        self.write('data/registry.source.json', data)
        self.assertEqual(self.run_tool('check')[0], 0)
        code, said = self.run_tool('check', '--quotations')
        self.assertEqual(code, 1)
        self.assertIn('인용문이 문서에 없습니다', said)


class Joining(Case):
    def test_a_missing_partner_is_refused(self):
        self.refused(registry()['sources'][0] | {'related': ['arxiv:2603.00001']}, say='다른 카드의 id만 적습니다')


if __name__ == '__main__':
    unittest.main()
