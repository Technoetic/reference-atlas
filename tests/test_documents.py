"""Reading the cited repositories: requests, releases and archives. Nothing here uses the network."""
import io
import json
from pathlib import Path
import sys
import tarfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import documents
from documents import Documents, fetch, latest
from reference_identity import PLUGINS, repository

A, B = 'a' * 40, 'b' * 40


class Network:
    """Gives the listed answers one by one and remembers what was asked."""

    def __init__(self, *answers):
        self.answers, self.sent, self.handlers = list(answers), [], ()

    def __call__(self, *handlers):
        self.handlers = handlers
        return self

    def open(self, request, timeout):
        self.sent.append(request)
        answer = self.answers.pop(0)
        if isinstance(answer, int):
            raise HTTPError(request.full_url, answer, '', {}, io.BytesIO())
        return io.BytesIO(answer)


class Requests(unittest.TestCase):
    def ask(self, *answers, host='api.github.com', limit=99):
        self.network, self.pauses = Network(*answers), []
        with patch.object(documents, 'build_opener', self.network), patch.object(documents.time, 'sleep', self.pauses.append), \
                patch.dict(documents.os.environ, {'GH_TOKEN': 'test-only'}):
            return fetch(host, 'some/path', limit)

    def test_a_server_in_trouble_is_asked_again_and_not_forever(self):
        self.assertEqual(self.ask(503, 502, b'answer'), b'answer')
        self.assertEqual(self.pauses, sorted(set(self.pauses)), 'each pause should be longer than the last')
        self.assertEqual(len(self.pauses), 2)
        with self.assertRaises(HTTPError):
            self.ask(*[504] * 9)
        self.assertLess(len(self.network.sent), 9)

    def test_a_refusal_is_not_repeated(self):
        for code in (403, 404):
            with self.subTest(code), self.assertRaises(HTTPError):
                self.ask(code, b'answer')
            self.assertEqual((len(self.network.sent), self.pauses), (1, []))

    def test_the_token_goes_to_the_api_only(self):
        for host, expected in (('api.github.com', 'Bearer test-only'), ('codeload.github.com', None)):
            self.ask(b'answer', host=host)
            self.assertEqual([(request.host, request.get_header('Authorization')) for request in self.network.sent], [(host, expected)])

    def test_a_redirect_is_not_followed(self):
        self.ask(b'answer')
        handler, = self.network.handlers
        self.assertIsNone(handler.redirect_request(self.network.sent[0], None, 302, 'Found', {}, 'https://elsewhere.example/'))

    def test_an_answer_over_the_limit_is_refused(self):
        self.assertEqual(self.ask(b'1234', limit=4), b'1234')
        with self.assertRaises(ValueError):
            self.ask(b'12345', limit=4)


class Releases(unittest.TestCase):
    def newest(self, plugin='epcis', release=None, tag=None, inner=None):
        """The newest release, with the API answering these three objects."""
        self.asked = []
        answers = [{'tag_name': 'v1.2.0', 'draft': False, 'prerelease': False, **(release or {})},
                   {'object': tag or {'type': 'commit', 'sha': A}}, {'object': inner}]

        def api(host, path, limit):
            self.asked.append((host, path))
            return json.dumps(answers[len(self.asked) - 1]).encode()
        return latest(plugin, api)

    def test_each_repository_is_asked_by_its_public_name(self):
        self.assertEqual(repository('epcis'), 'epcis-cbv')
        for plugin in PLUGINS:
            home = f'Technoetic/{repository(plugin)}'
            self.assertEqual(self.newest(plugin), {'version': 'v1.2.0', 'commit': A, 'url': f'https://github.com/{home}/tree/{A}'})
            # "ref/tags": a branch may carry the same name as the tag.
            self.assertEqual(self.asked, [('api.github.com', f'repos/{home}/releases/latest'), ('api.github.com', f'repos/{home}/git/ref/tags/v1.2.0')])

    def test_a_signed_tag_leads_to_its_commit(self):
        self.assertEqual(self.newest(tag={'type': 'tag', 'sha': B}, inner={'type': 'commit', 'sha': A})['commit'], A)
        self.assertTrue(self.asked[-1][1].endswith(f'/git/tags/{B}'))

    def test_only_a_stable_version_with_a_commit_counts(self):
        for change in ({'release': {'draft': True}}, {'release': {'prerelease': True}}, {'release': {'tag_name': 'nightly'}},
                       {'tag': {'type': 'tree', 'sha': A}}, {'tag': {'type': 'commit', 'sha': 'a' * 7}}, {'tag': {'type': 'tag', 'sha': B}, 'inner': {'type': 'tree', 'sha': A}}):
            with self.subTest(change), self.assertRaises(ValueError):
                self.newest(**change)


def archive(files, folder=f'epcis-cbv-{A}'):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w:gz') as tar:
        for name, data in files:
            entry = tarfile.TarInfo(f'{folder}/{name}')
            entry.size = len(data)
            tar.addfile(entry, io.BytesIO(data))
    return buffer.getvalue()


class Archives(unittest.TestCase):
    def read(self, *files, **more):
        self.asked = []

        def download(host, path, limit):
            self.asked.append((host, path))
            return archive(files, **more)
        self.documents = Documents(fetch=download)
        return self.documents.at('epcis', A)

    def test_lines_are_counted_the_way_github_counts_them(self):
        text = '\ufeffone\r\ntwo\rthree\n\x0cfour\u2028still four\x85and still\n'
        self.assertEqual(self.read(('a.md', text.encode()))['a.md'], ['one', 'two', 'three', '\x0cfour\u2028still four\x85and still', ''])

    def test_only_text_of_a_sensible_size_is_kept(self):
        with patch.object(documents, 'FILE_LIMIT', 9):
            files = self.read(('docs/a.md', b'text'), ('photo.jpg', b'\xff\xd8'), ('data.bin', b'a\0b'), ('long.md', b'0123456789'))
        self.assertEqual(files, {'docs/a.md': ['text']})

    def test_an_archive_of_something_else_is_refused(self):
        good = ('a.md', b'text')
        for files, more in (([good], {'folder': f'epcis-cbv-{B}'}), ([good, good], {}), ([], {}), ([('photo.jpg', b'\xff')], {})):
            with self.subTest(files=files, **more), self.assertRaises(ValueError):
                self.read(*files, **more)
        with patch.object(documents, 'TOTAL_LIMIT', 7), self.assertRaises(ValueError):
            self.read(good, ('b.md', b'text'))

    def test_a_commit_is_downloaded_once(self):
        first = self.read(('a.md', b'text'))
        self.assertIs(self.documents.at('epcis', A), first)
        self.assertEqual(self.asked, [('codeload.github.com', f'Technoetic/epcis-cbv/tar.gz/{A}')])

    def test_only_a_known_repository_and_a_whole_commit_are_asked_for(self):
        self.read(('a.md', b'text'))
        for plugin, commit in (('unknown', A), ('epcis', A[:7]), ('epcis', 'main')):
            with self.subTest(plugin, commit=commit), self.assertRaises(ValueError):
                self.documents.at(plugin, commit)
        self.assertEqual(len(self.asked), 1)


if __name__ == '__main__':
    unittest.main()
