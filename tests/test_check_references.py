"""scripts/check_references.py, run the way people and other programs run it."""
import contextlib
from http.server import BaseHTTPRequestHandler
import io
import json
import os
from pathlib import Path
import socketserver
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

import check_references  # noqa: E402

TOOL = ROOT / 'scripts/check_references.py'
SMALL = json.loads((ROOT / 'tests/fixtures/lookup-small.json').read_text(encoding='utf-8'))['catalog']
KNOWN = 'https://arxiv.org/abs/2502.12110v3'
POSSIBLE = 'A-MEM'
CITED = 'CVE-2025-2291'
UNKNOWN = 'Attention Is All You Need'
INVALID = 'https://github.com/login'
STATUS = {KNOWN: 'known', POSSIBLE: 'possible', CITED: 'cited', UNKNOWN: 'not_found', INVALID: 'invalid'}
A_MEM_PAGE = 'https://technoetic.github.io/reference-atlas/s/arxiv-2502.12110/'


def ask(*texts):
    return [part for text in texts for part in ('--url', text)]


def call(*args):
    """The command inside this process: exit code, standard output, standard error."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = check_references.main([str(arg) for arg in args])
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


class CommandCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        cls.catalog = cls.save('catalog.json', SMALL)

    @classmethod
    def save(cls, name, content):
        path = cls.folder / name
        path.write_bytes(content if isinstance(content, bytes) else json.dumps(content, ensure_ascii=False).encode('utf-8'))
        return path

    def answers(self, *args):
        code, out, err = call('--catalog', self.catalog, '--json', *args)
        self.assertEqual(err, '')
        return code, json.loads(out)['results']

    def assert_refused(self, answer, message=''):
        """Exit code 2, nothing on standard output, and one line that says why: as JSON only when JSON was asked for."""
        code, out, err = answer
        self.assertEqual((code, out), (2, ''), err)
        self.assertEqual(err.count('\n'), 1, err)
        self.assertIn(message, err)
        if err.startswith('{'):
            error = json.loads(err)
            self.assertEqual((set(error), error['status']), ({'status', 'message'}, 'error'))
            self.assertTrue(error['message'])
        else:
            self.assertRegex(err, r'\A멈췄습니다: \S')


class ProcessTests(CommandCase):
    def run_tool(self, *args, encoding='cp949', cwd=None):
        """As on a Windows console with an old code page, with the output going into a pipe."""
        return subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, timeout=120, cwd=cwd,
                              env={**os.environ, 'PYTHONUTF8': '0', 'PYTHONIOENCODING': encoding})

    def test_json_answers_every_kind_of_question_in_utf8(self):
        done = self.run_tool('--catalog', self.catalog, '--json', *ask(*STATUS))
        self.assertEqual((done.returncode, done.stderr), (4, b''))
        report = json.loads(done.stdout.decode('utf-8'))
        self.assertEqual(set(report), {'schemaVersion', 'catalogUpdatedAt', 'snapshots', 'results', 'notice'})
        self.assertEqual((report['schemaVersion'], report['catalogUpdatedAt']), (1, SMALL['updatedAt']))
        self.assertEqual(report['snapshots'], {'agentic-vault': 'v1.10.0'})
        self.assertEqual(report['notice'], check_references.NOTICE)
        self.assertEqual({row['input']: row['status'] for row in report['results']}, STATUS)
        for row in report['results']:
            self.assertEqual(set(row), {'input', 'status', 'key', 'basis', 'matches', 'matchCount', 'cited'}, row['input'])
        known, possible, cited, unknown, invalid = report['results']
        card = SMALL['sources'][0]
        self.assertEqual((known['key'], known['basis'], known['matchCount']), ('arxiv:2502.12110', 'identifier', 1))
        self.assertEqual(known['matches'], [{**card, 'page': A_MEM_PAGE}])
        self.assertEqual([source['title'] for source in possible['matches']], [card['title'], 'WujiangXu/A-mem-sys'])
        self.assertEqual((cited['matches'], cited['cited']), ([], [SMALL['cited'][0]]))
        self.assertEqual((unknown['matches'], unknown['cited'], unknown['matchCount']), ([], [], 0))
        self.assertEqual((invalid['key'], invalid['basis'], invalid['matches']), (None, None, []))

    def test_text_in_a_pipe_is_utf8_when_the_console_cannot_print_korean(self):
        done = self.run_tool('--catalog', self.catalog, *ask(KNOWN, UNKNOWN), encoding='ascii')
        self.assertEqual((done.returncode, done.stderr), (0, b''))
        text = done.stdout.decode('utf-8')
        for part in (check_references.ANSWERS['known'], SMALL['sources'][0]['summary'], check_references.ANSWERS['not_found']):
            self.assertIn(part, text)

    def test_ascii_escapes_everything_and_loses_nothing(self):
        done = self.run_tool('--catalog', self.catalog, '--json', '--ascii', *ask(KNOWN, '에이전트 기억'))
        self.assertEqual((done.returncode, done.stderr), (0, b''))
        self.assertTrue(done.stdout.isascii())
        report = json.loads(done.stdout)
        self.assertEqual(report['results'][0]['matches'][0]['summary'], SMALL['sources'][0]['summary'])
        self.assertEqual(report['results'][1]['input'], '에이전트 기억')

    def test_a_known_source_can_stop_a_script(self):
        done = self.run_tool('--catalog', self.catalog, '--json', '--fail-on-known', *ask(INVALID, KNOWN))
        self.assertEqual((done.returncode, done.stderr), (3, b''))
        self.assertEqual([row['status'] for row in json.loads(done.stdout)['results']], ['invalid', 'known'])

    def test_a_missing_catalogue_is_reported_in_readable_korean(self):
        for mode, encoding in ([], 'utf-8'), (['--json'], 'utf-8'), (['--json', '--ascii'], 'ascii'):
            with self.subTest(mode=mode):
                done = self.run_tool('--catalog', self.folder / '없는 목록.json', *mode, *ask(KNOWN))
                err = done.stderr.decode(encoding).replace('\r\n', '\n')
                self.assert_refused((done.returncode, done.stdout.decode('utf-8'), err), '' if encoding == 'ascii' else '없는 목록.json')
                self.assertEqual(err.startswith('{'), bool(mode))

    def test_the_catalogue_of_the_checkout_is_used_from_any_folder(self):
        done = self.run_tool('--json', *ask('arXiv:2502.12110'), cwd=self.folder)
        self.assertEqual((done.returncode, done.stderr), (0, b''))
        report = json.loads(done.stdout.decode('utf-8'))
        [card] = report['results'][0]['matches']
        self.assertEqual(card['page'], A_MEM_PAGE)
        self.assertGreater(len(report['snapshots']), 1)

    def test_a_character_that_utf8_cannot_write_does_not_end_the_command(self):
        # A name with a byte from another code page reaches Python on Linux as half a character.
        for mode in ([], ['--json']):
            with self.subTest(mode=mode):
                done = self.run_tool('--catalog', self.catalog, *mode, *ask('caf\udce9', KNOWN))
                self.assertNotIn(b'Traceback', done.stderr)
                self.assertEqual(done.returncode, 0)


class AnswerTests(CommandCase):
    def test_exit_codes(self):
        table = [
            ([UNKNOWN], 0, 0), ([POSSIBLE], 0, 0), ([CITED], 0, 0),
            ([KNOWN], 0, 3), ([UNKNOWN, KNOWN], 0, 3),
            ([INVALID], 4, 4), ([''], 4, 4), ([UNKNOWN, INVALID], 4, 4), ([POSSIBLE, CITED, INVALID], 4, 4),
            ([KNOWN, INVALID], 4, 3),
        ]
        for texts, plain, strict in table:
            with self.subTest(texts=texts):
                self.assertEqual(self.answers(*ask(*texts))[0], plain)
                self.assertEqual(self.answers('--fail-on-known', *ask(*texts))[0], strict)

    def test_candidates_come_from_a_file_and_from_the_command_line(self):
        for name, start, end in (('unix.txt', b'', b'\n'), ('windows.txt', b'\xef\xbb\xbf', b'\r\n')):
            with self.subTest(name=name):
                lines = [KNOWN, '', f'  {CITED}\t', '   ', '없는 자료 목록']
                file = self.save(name, start + end.join(line.encode('utf-8') for line in lines))
                code, rows = self.answers(*ask(UNKNOWN), '--input', file)
                self.assertEqual(code, 0)
                self.assertEqual([(row['input'], row['status']) for row in rows],
                                 [(UNKNOWN, 'not_found'), (KNOWN, 'known'), (CITED, 'cited'), ('없는 자료 목록', 'not_found')])

    def test_the_number_of_candidates_has_limits(self):
        full = self.save('full.txt', '\n'.join([UNKNOWN] * check_references.MOST_INPUTS).encode())
        code, rows = self.answers('--input', full)
        self.assertEqual((code, len(rows)), (0, 1000))
        empty = self.save('empty.txt', b'\n \r\n')
        for name, args in {'one too many': ['--input', full, *ask(UNKNOWN)], 'an empty file': ['--input', empty], 'nothing': []}.items():
            with self.subTest(name=name):
                self.assert_refused(call('--catalog', self.catalog, *args), '1000')

    def test_a_file_that_cannot_be_read_is_refused(self):
        korean = self.save('cp949.txt', '기억'.encode('cp949'))
        large = self.save('large.txt', b'a' * (check_references.INPUT_LIMIT + 1))
        for file, message in ((self.folder / 'none.txt', 'none.txt'), (korean, 'utf-8'), (large, 'too large'), (self.folder, '')):
            with self.subTest(file=file.name):
                self.assert_refused(call('--catalog', self.catalog, '--input', file), message)

    def test_a_copy_without_the_data_folder_says_what_to_do(self):
        with mock.patch.object(check_references, 'OWN_CATALOG', self.folder / 'data/catalog.json'):
            self.assertEqual(call(*ask(KNOWN)), (2, '', '멈췄습니다: 이 사본에는 목록 파일이 없습니다. --published를 붙이거나 --catalog로 파일을 주세요.\n'))
            code, out, err = call('--json', *ask(KNOWN))
            self.assertEqual((code, out, json.loads(err)), (2, '', {'status': 'error', 'message': check_references.NO_CATALOG}))
            self.assertIn('목록 파일', err)
            self.assertTrue(call('--json', '--ascii', *ask(KNOWN))[2].isascii())

    def test_not_found_says_what_to_ask_next(self):
        questions = {UNKNOWN: 'name', 'Nobody 논문': 'name', 'https://arxiv.org/abs/1706.03762': 'number', 'RFC 2616': 'number', 'https://nobody.dev/x': 'number', 'ISO 18004': 'number',
                     'https://github.com/Technoetic/bqa': 'citing'}
        text = call('--catalog', self.catalog, *ask(*questions, KNOWN))[1]
        for (question, kind), part in zip(questions.items(), text.split('\n\n')):
            self.assertEqual(part.split('\n'), [f'[not_found] 이 목록에 없음: {question}', f'  {check_references.ADVICE[kind]}'])
        self.assertEqual(sum(text.count(line) for line in check_references.ADVICE.values()), len(questions))

    def test_a_damaged_catalogue_is_refused(self):
        first = SMALL['sources'][0]
        damaged = {
            'cut short': json.dumps(SMALL).encode()[:500],
            'empty': b'',
            'a web page': b'<!DOCTYPE html><title>404</title>',
            'another encoding': json.dumps(SMALL).encode('utf-16'),
            'a list': [],
            'nothing in it': {},
            'no list of sources': {**SMALL, 'sources': {}},
            'the same source twice': {**SMALL, 'sources': [first, first]},
            'a source without uses': {**SMALL, 'sources': [{**first, 'uses': []}]},
            'a repository without a version': {**SMALL, 'snapshots': {'agentic-vault': {}}},
        }
        for name, content in damaged.items():
            with self.subTest(name=name):
                file = self.save('damaged.json', content)
                self.assert_refused(call('--catalog', file, '--json', *ask(KNOWN)))

    def test_a_catalogue_that_is_too_large_is_refused_unread(self):
        file = self.folder / 'huge.json'
        with file.open('wb') as out:
            out.truncate(check_references.CATALOG_LIMIT + 1)
        self.assert_refused(call('--catalog', file, *ask(KNOWN)), 'too large')

    def test_a_similar_source_says_how_often_it_is_quoted_and_a_known_one_quotes_it(self):
        _code, [possible, known] = self.answers(*ask(POSSIBLE, KNOWN))
        [use] = possible['matches'][0]['uses']
        self.assertEqual(use['count'], 2)
        self.assertNotIn('evidence', use)
        self.assertEqual((use['status'], use['purpose']), ('applied', SMALL['sources'][0]['uses'][0]['purpose']))
        self.assertEqual(len(known['matches'][0]['uses'][0]['evidence']), 2)

    def test_every_answer_leads_to_the_page_of_its_card(self):
        _code, rows = self.answers(*ask('https://github.com/WujiangXu/A-mem-sys', 'CVE-2025-1094', 'https://www.postgresql.org/docs/17/ddl-rowsecurity.html'))
        self.assertEqual([row['matches'][0]['page'].removeprefix(check_references.SITE) for row in rows],
                         ['s/github-wujiangxu-a-mem-sys/', 's/cve-cve-2025-1094/', 's/postgresql.org-docs-17-ddl-rowsecurity.html/'])

    def test_text_for_people_names_the_card_its_use_and_the_quoting_lines(self):
        code, text, err = call('--catalog', self.catalog, *ask(*STATUS))
        self.assertEqual((code, err), (4, ''))
        for status, phrase in check_references.ANSWERS.items():
            asked = next(question for question in STATUS if STATUS[question] == status)
            self.assertIn(f'[{status}] {phrase}: {asked}\n', text)
        first, row = SMALL['sources'][0], SMALL['cited'][0]
        for part in (f"{first['title']} ({first['year']})", first['summary'], first['url'], A_MEM_PAGE,
                     f"agentic-vault [반영] {first['uses'][0]['purpose']}", f"{row['title']} - 취약점 번호는 새 카드로 만들지 않고", row['uses'][0]['evidence'][0]['url'].replace('#', '?plain=1#')):
            self.assertIn(part, text)
        self.assertTrue(text.rstrip().endswith(check_references.NOTICE))
        self.assertNotIn('None', text)

    def test_an_address_without_a_card_names_the_card_it_belongs_to(self):
        row = {**SMALL['cited'][2], 'see': 'arxiv:2502.12110'}
        file = self.save('see.json', {**SMALL, 'cited': [row]})
        self.assertIn(f'  이어지는 카드 {A_MEM_PAGE}\n', call('--catalog', file, *ask('https://github.com/cli/cli'))[1])
        self.assertNotIn('이어지는 카드', call('--catalog', self.catalog, *ask('https://github.com/cli/cli'))[1])

    def test_a_long_list_of_similar_sources_is_cut_and_says_so(self):
        policy = SMALL['sources'][2]
        many = [{**policy, 'id': key, 'keys': [key], 'url': key[4:], 'title': f'Row Security Policies {number}'}
                for number in range(23) for key in [f'url:https://example.org/{number}']]
        file = self.save('many.json', {**SMALL, 'sources': many})
        _code, out, _err = call('--catalog', file, '--json', *ask('Row Security Policies'))
        [row] = json.loads(out)['results']
        self.assertEqual((row['status'], len(row['matches']), row['matchCount']), ('possible', 20, 23))
        self.assertIn('3건', call('--catalog', file, *ask('Row Security Policies'))[1])
        self.assertNotIn('건', call('--catalog', self.catalog, *ask(POSSIBLE))[1].split(check_references.NOTICE)[0])

    def test_nothing_is_downloaded_without_being_asked_to(self):
        with mock.patch.object(check_references, 'urlopen', side_effect=AssertionError('the network was used')):
            self.assertEqual(self.answers(*ask(*STATUS))[0], 4)
            code, out, err = call('--catalog', self.catalog, '--published', *ask(KNOWN))
        self.assertEqual((code, out), (2, ''))
        self.assertIn('not allowed with', err)


class Site(BaseHTTPRequestHandler):
    """Gives each request the next prepared reply; None hangs up without one."""

    def do_GET(self):
        self.server.requests.append(f'{self.path}\n{self.headers}')
        reply = self.server.replies.pop(0)
        if reply is None:
            return
        status, body, length = reply
        self.send_response(status)
        self.send_header('Content-Length', str(length))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        """The test output stays free of a line for each request."""


def reply(status, body=b'', length=None):
    return status, body, len(body) if length is None else length


class PublishedTests(CommandCase):
    """--published against a server on this computer in place of the public site."""

    def setUp(self):
        self.site = socketserver.TCPServer(('127.0.0.1', 0), Site)
        self.site.requests = []
        threading.Thread(target=self.site.serve_forever, kwargs={'poll_interval': 0.02}, daemon=True).start()
        self.addCleanup(self.site.server_close)
        self.addCleanup(self.site.shutdown)
        self.address = f'http://127.0.0.1:{self.site.server_address[1]}/atlas/'
        self.body = json.dumps(SMALL, ensure_ascii=False).encode('utf-8')

    def published(self, *replies, texts=(KNOWN,)):
        """Ask with these replies waiting; how long the command slept between attempts is left out."""
        self.site.replies = list(replies)
        self.site.requests.clear()
        with mock.patch.object(check_references, 'SITE', self.address), mock.patch.object(check_references.time, 'sleep') as self.pause, \
                mock.patch.dict(os.environ, {'no_proxy': '*'}):
            return call('--published', '--json', *ask(*texts))

    def test_the_public_catalogue_is_asked_and_the_question_stays_here(self):
        code, out, err = self.published(reply(200, self.body), texts=STATUS)
        self.assertEqual((code, err), (4, ''))
        self.assertEqual({row['input']: row['status'] for row in json.loads(out)['results']}, STATUS)
        [request] = self.site.requests
        self.assertTrue(request.startswith('/atlas/data/catalog.json?'), request)
        for part in ('2502', 'a-mem', 'cve', 'attention', 'login'):
            self.assertNotIn(part, request.lower())

    def test_one_bad_moment_of_the_site_is_forgiven(self):
        for first in (reply(500), reply(503, b'busy'), None):
            with self.subTest(first=first):
                code, out, err = self.published(first, reply(200, self.body))
                self.assertEqual((code, err), (0, ''))
                self.assertEqual(json.loads(out)['results'][0]['status'], 'known')
                self.assertEqual((len(self.site.requests), self.pause.call_count), (2, 1))

    def test_a_site_that_does_not_give_the_catalogue_is_an_error(self):
        cases = {
            'broken twice': ([reply(500), reply(502)], 2),
            'silent twice': ([None, None], 2),
            'not there': ([reply(404, b'<html>')], 1),
            'a page instead of the catalogue': ([reply(200, b'<!DOCTYPE html>')], 1),
            'another file': ([reply(200, b'{}')], 1),
            'cut short': ([reply(200, self.body[:900], len(self.body))], 1),
        }
        for name, (replies, requests) in cases.items():
            with self.subTest(name=name):
                self.assert_refused(self.published(*replies))
                self.assertEqual(len(self.site.requests), requests)

    def test_a_download_that_never_ends_is_given_up(self):
        with mock.patch.object(check_references, 'CATALOG_LIMIT', len(self.body) - 1):
            self.assert_refused(self.published(reply(200, self.body)), 'too large')
        with mock.patch.object(check_references, 'CATALOG_LIMIT', len(self.body)):
            self.assertEqual(self.published(reply(200, self.body))[0], 0)


if __name__ == '__main__':
    unittest.main()
