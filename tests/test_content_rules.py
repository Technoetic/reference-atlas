"""Every rule about the words and facts of a card is broken once here, and the real registry breaks none."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from catalog_rules import validate_catalog
from content_rules import document_problems, record_problems
from documents import blob
from reference_identity import find_matches, name_key

A, B = 'a' * 40, 'b' * 40
AV = 'agentic-vault'
LINES = ['# Sources', '', 'The memory follows [Example Memory](https://arxiv.org/abs/2601.00012) and keeps every note.', '',
         'Install it with https://github.com/some/tool first.', '', 'Another sentence that is long enough to be cut somewhere in the middle.']


def row(line, excerpt, **more):
    return {'file': 'docs/references.md', 'line': line, 'url': blob(AV, A, 'docs/references.md', line), **({'excerpt': excerpt} if excerpt else {}), **more}


def card(number, title, **more):
    key = f'arxiv:2601.{number:05}'
    return {'id': key, 'kind': 'paper', 'title': title, 'url': f'https://arxiv.org/abs/{key[6:]}', 'year': 2026, 'yearBasis': 'first-version',
            'summary': '지난 대화에서 필요한 기억을 골라 오는 방법을 제안한 논문', 'tags': ['기타'], 'keys': [key], 'aliases': [f'Name {number}'],
            'uses': [{'plugin': AV, 'role': 'reference', 'status': 'applied', 'purpose': '지난 기록에서 필요한 노트를 골라 오는 기능에 넣었습니다.', 'evidence': [row(3, LINES[2])]}], **more}


def registry():
    return {'schemaVersion': 1, 'topics': [{'name': '기타', 'text': '다른 주제에 들지 않는 자료'}],
            'snapshots': {AV: {'version': 'v1.0.0', 'commit': A, 'url': f'https://github.com/Technoetic/agentic-vault/tree/{A}'}},
            'cited': [{'keys': ['github:some/tool'], 'title': 'some/tool', 'reason': 'tool', 'see': None, 'uses': [{'plugin': AV, 'evidence': [row(5, None)]}]}],
            'sources': [card(12, 'Example Memory')]}


class Documents:
    def __init__(self, lines=LINES, old=LINES):
        self.files = {A: {'docs/references.md': list(lines)}, B: {'docs/references.md': list(old)}}

    def at(self, plugin, commit):
        return self.files[commit]


class Records(unittest.TestCase):
    def broken(self, change, field):
        """`change` breaks a good registry; exactly this field must be reported."""
        data = registry()
        change(data['sources'][0], data)
        found = record_problems(data)
        self.assertEqual({at for _, at, _ in found}, {field}, found)

    def test_a_good_registry_has_no_problem(self):
        self.assertEqual(record_problems(validate_catalog(registry())), [])

    def test_a_page_without_a_card_leads_to_the_card_it_belongs_to(self):
        def lead(title, line, reason='part'):
            data = registry()
            data['cited'][0].update(title=title, reason=reason, see=data['sources'][0]['id'], uses=[{'plugin': AV, 'evidence': [row(line, None)]}])
            return [at for _, at, _ in record_problems(data)]
        self.assertEqual(lead('gh attestation verify', 5), ['see'])
        self.assertEqual(lead('GitHub Docs: a security page', 5), ['see'])
        # A word of the name, the same line of the document, or a number that says nothing.
        self.assertEqual(lead('Example notice of 2 May', 5), [])
        self.assertEqual(lead('gh attestation verify', 3), [])
        self.assertEqual(lead('CVE-2026-1001', 5, 'vulnerability'), [])

    def test_summaries_are_short_korean_phrases(self):
        for text in ('', '   ', 'A paper about memory that has no Korean', '짧은 논문', '기억을 고르는 방법을 ' * 9 + '다룬 논문', '기억을 골라 오는 방법을 제안한 논문입니다.', '기억을 골라 오는 방법을 제안한다',
                     '기억을  골라 오는 방법을 제안한 논문', '기억을 1~2번 골라 오는 방법을 제안한 논문', '`기억`을 골라 오는 방법을 제안한 논문', '기억의 영수증을 골라 오는 방법을 제안한 논문'):
            with self.subTest(text):
                self.broken(lambda source, _: source.update(summary=text), 'summary')

    def test_purposes_are_korean_sentences(self):
        for text in ('', '기능에 넣음', '지난 기록에서 필요한 노트를 골라 오는 기능에 넣었음', 'It was used for the search over notes.', '지난 기록에서 필요한 노트를 골라 오는 기능에 넣었습니다. ' * 6 + '넣었습니다.'):
            with self.subTest(text):
                self.broken(lambda source, _: source['uses'][0].update(purpose=text), f'uses[{AV}].purpose')
        self.broken(lambda source, _: source['uses'][0].update(caution='주소가 다르다'), f'uses[{AV}].caution')
        self.broken(lambda source, _: source['uses'][0].pop('status'), f'uses[{AV}].status')

    def test_titles_are_whole_and_plain(self):
        for title in ('Example <i>Memory</i>', 'Example \\textsc{Memory}', 'Example $x$ Memory', '**Example** Memory', 'Example Memory of …', 'Example Memory...', 'Example  Memory', ' Example Memory'):
            with self.subTest(title):
                self.broken(lambda source, _: source.update(title=title), 'title')
        data = registry()
        data['sources'][0]['title'] = 'psql \\unrestrict lets the server run a command for $5'
        self.assertEqual(record_problems(data), [])

    def test_years_say_what_they_count(self):
        self.broken(lambda source, _: source.pop('yearBasis'), 'year')
        self.broken(lambda source, _: source.update(year=2027), 'year')
        self.broken(lambda source, _: source.update(year=None), 'year')

    def test_kinds_follow_the_address(self):
        self.broken(lambda source, _: source.update(kind='article'), 'kind')

        def rfc(source, _):
            source.update(id='doi:10.17487/rfc9000', keys=['doi:10.17487/rfc9000'], url='https://www.rfc-editor.org/info/rfc9000')
        self.broken(rfc, 'kind')

    def test_names_are_not_repeated(self):
        self.broken(lambda source, _: source.update(aliases=['example memory!']), 'aliases')
        self.broken(lambda source, _: source.update(aliases=['Mem', 'MEM']), 'aliases')

    def test_addresses_and_numbers_are_keys_and_not_names(self):
        for text in ('arXiv:2601.00012', 'CVE-2026-1001', 'https://example.org/paper', '10.1000/new'):
            with self.subTest(text):
                self.broken(lambda source, _: source.update(aliases=[text]), 'aliases')

    def test_every_address_leads_to_its_own_card(self):
        self.broken(lambda source, _: source.update(url='https://arxiv.org/abs/2601.00013'), 'keys')
        self.broken(lambda source, _: source.update(id='url:https://www.example.org/memory'), 'keys')
        self.broken(lambda source, _: source['keys'].append('url:https://www.example.org/paper/'), 'keys')

    def test_one_title_belongs_to_one_card(self):
        self.broken(lambda source, data: data['sources'].append(card(13, 'Example memory')), 'title')
        data = registry()
        data['sources'] = [card(12, 'Example Memory', related=['arxiv:2601.00013']), card(13, 'Example memory', related=['arxiv:2601.00012'])]
        self.assertEqual(record_problems(data), [])
        del data['sources'][1]['related']
        self.assertEqual([at for _, at, _ in record_problems(data)], ['related'])

    def test_one_line_is_quoted_once(self):
        self.broken(lambda source, _: source['uses'][0]['evidence'].append(row(3, 'keeps every note.')), f'uses[{AV}].evidence')

    def test_nothing_private_gets_out(self):
        for text in ('C:\\work\\notes', 'D:/notes/file.md', '/home/someone/notes', 'someone@mail.example'):
            with self.subTest(text):
                self.broken(lambda source, _: source.update(aliases=[text]), 'text')

    def test_address_rows_use_the_usual_form(self):
        data = registry()
        data['cited'][0]['keys'] = ['https://github.com/some/tool']
        self.assertEqual([at for _, at, _ in record_problems(data)], ['keys'])


class InTheDocuments(unittest.TestCase):
    def check(self, change=lambda data: None, lines=LINES, **more):
        data = registry()
        change(data)
        return [(at, problem) for _, at, problem in document_problems(data, Documents(lines, **more))]

    def test_a_good_registry_has_no_problem(self):
        self.assertEqual(self.check(), [])

    def test_quotations_stand_where_they_say(self):
        self.assertEqual(self.check(lines=['', *LINES])[0], ('docs/references.md:3', '인용문이 4행에 있습니다'))
        gone = [*LINES]
        gone[2] = gone[2].replace('every', 'each')
        self.assertEqual(self.check(lines=gone), [('docs/references.md:3', '인용문이 문서에 없습니다')])

    def test_a_cut_is_marked(self):
        def cut(text):
            return lambda data: data['sources'][0]['uses'][0]['evidence'].append(row(7, text))
        self.assertEqual(self.check(cut('Another sentence that is long')), [('docs/references.md:7', '자른 자리에 …가 없습니다')])
        self.assertEqual(self.check(cut('Another sentence that is long …')), [])

    def test_a_cut_keeps_links_and_code_whole(self):
        place, lines = (len(LINES) + 2, [*LINES, '', 'Read [Who said that? Identity](https://arxiv.org/abs/2601.00012) first.'])
        def quoting(text):
            return lambda data: data['sources'][0]['uses'][0]['evidence'].append(row(place, text))
        self.assertEqual(self.check(quoting('Read [Who said that? …'), lines), [(f'docs/references.md:{place}', '링크나 코드 가운데에서 잘렸습니다')])
        self.assertEqual(self.check(quoting('Read …'), lines), [])

    def test_address_rows_point_at_the_address(self):
        self.assertEqual(self.check(lambda data: data['cited'][0]['uses'][0]['evidence'][0].update(row(7, None))), [('docs/references.md:7', '이 줄에 그 주소가 없습니다')])

    def test_every_address_has_a_decision(self):
        found = self.check(lines=[*LINES, '', 'See also https://doi.org/10.1000/new and CVE-2026-1001.'])
        self.assertEqual(found, [(f'{AV} docs/references.md:9', '카드도, cited 행도, 뺀 까닭도 없습니다')] * 2)

    def test_old_versions_are_read_on_request(self):
        def old(data):
            data['historicalSnapshots'] = {AV: [{'version': 'v0.9.0', 'commit': B, 'url': f'https://github.com/Technoetic/agentic-vault/tree/{B}'}]}
            quoted = row(7, LINES[6], historical=True, version='v0.9.0')
            data['sources'][0]['uses'][0]['evidence'].append({**quoted, 'url': quoted['url'].replace(A, B)})
        data = registry()
        old(data)
        validate_catalog(data)
        self.assertEqual(document_problems(data, Documents(old=['Nothing.'])), [])
        self.assertEqual([problem for *_, problem in document_problems(data, Documents(old=['Nothing.']), history=True)], ['인용문이 문서에 없습니다'])


class TheRealRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads((ROOT / 'data/registry.source.json').read_text(encoding='utf-8'))
        cls.catalog = json.loads((ROOT / 'data/catalog.json').read_text(encoding='utf-8'))

    def test_it_keeps_every_rule(self):
        self.assertEqual(record_problems(self.registry), [])

    def test_titles_are_the_official_ones_and_lead_to_their_card(self):
        # The titles arXiv, Crossref, DataCite, the RFC editor, the IACR and the W3C gave on 2026-12-25.
        official = json.loads((ROOT / 'tests/fixtures/official-titles.json').read_text(encoding='utf-8'))
        cards = {source['id']: source for source in self.catalog['sources']}
        self.assertGreater(len(official.keys() & cards.keys()), 350)
        for key in official.keys() & cards.keys():
            with self.subTest(key):
                self.assertEqual(name_key(cards[key]['title']), name_key(official[key]))
                # A paper and its data set may share a title, so the card is one of the first two.
                self.assertIn(key, [source['id'] for source in find_matches(self.catalog, official[key])['matches'][:2]])


if __name__ == '__main__':
    unittest.main()
