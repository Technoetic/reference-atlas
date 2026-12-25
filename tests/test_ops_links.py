"""The link check: what may be asked, how politely, and what it reports."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import socket
import ssl
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import check_links as links

PUBLIC = (socket.AF_INET, socket.SOCK_STREAM, 6, '', ('93.184.216.34', 443))
FIXTURE = ROOT / 'tests/fixtures/catalog-breaks.json'


class VirtualClock:
    """Time that only passes while every host whose turn it is sleeps, so a run always goes the same way."""

    def __init__(self, urls):
        self.now, self.wakes = 0, {}
        self.hosts = len({urlsplit(url).hostname for url in urls})
        self.changed = threading.Condition()

    def monotonic(self):
        return self.now

    def _pass(self):
        if self.wakes and len(self.wakes) == min(links.HOSTS_AT_ONCE, self.hosts):
            self.now = min(self.wakes.values())
            self.changed.notify_all()

    def sleep(self, seconds):
        me = threading.get_ident()
        with self.changed:
            self.wakes[me] = wake = self.now + seconds
            self._pass()
            while self.now < wake:
                if not self.changed.wait(10):
                    raise AssertionError('fewer hosts at work than expected')
            del self.wakes[me]

    def visit(self, line, targets, real=links.visit):
        try:
            return real(line, targets)
        finally:
            with self.changed:
                self.hosts -= 1
                self._pass()


class Web:
    """A pretend internet: replies by address, 200 for the rest. Remembers who was asked when."""

    def __init__(self, clock, replies=None, takes=0):
        self.clock, self.replies, self.takes = clock, replies or {}, takes
        self.asked, self.busy, self.most_busy = [], {}, 0
        self.lock = threading.Lock()

    def __call__(self, host, target, method):
        with self.lock:
            if host in self.busy:
                raise AssertionError(f'{host} asked twice at once')
            self.busy[host] = True
            self.most_busy = max(self.most_busy, len(self.busy))
            self.asked.append((self.clock.monotonic(), host, target, method))
        if self.takes:
            self.clock.sleep(self.takes)
        reply = self.replies.get(f'https://{host}{target}', 200)
        if isinstance(reply, dict):
            reply = reply[method]
        if isinstance(reply, list):
            reply = reply.pop(0)
        with self.lock:
            del self.busy[host]
        if isinstance(reply, Exception):
            raise reply
        return (*reply, None, None)[:3] if isinstance(reply, tuple) else (reply, None, None)


def source(url, plugins=('agentic-vault',)):
    return {'id': 'url:' + url, 'title': 'Title of ' + url, 'url': url, 'uses': [{'plugin': plugin} for plugin in plugins]}


class OfflineCase(unittest.TestCase):
    def setUp(self):
        for name in ('getaddrinfo', 'socket'):
            guard = patch.object(socket, name, side_effect=AssertionError('unexpected network access'))
            guard.start()
            self.addCleanup(guard.stop)

    def audit(self, urls, replies=None, excluded=(), limit=None, takes=0):
        clock = VirtualClock([*urls, *excluded][:limit])
        self.clock, self.web = clock, Web(clock, replies, takes)
        with patch.object(links, 'visit', clock.visit):
            return links.audit({'sources': [source(url) for url in urls]}, [source(url, ()) for url in excluded],
                               limit, self.web, clock)

    def one(self, reply):
        url = 'https://example.org/a'
        report = self.audit([url, *(f'https://ok.example.net/{page}' for page in range(10))], {url: reply})
        return report, report['results'][0]


class DestinationTests(OfflineCase):
    def test_addresses_outside_the_policy_are_never_requested(self):
        base = 'https://example.org/a'
        refused = ['http://example.org', 'https://127.0.0.1', 'https://[::1]/', 'https://localhost', 'https://foo.internal/',
                   'https://example.org:8443/', 'https://me:secret@example.org', base + '\\x', base + '\nheader',
                   'https://example.org//host', base + '?token=x', base + '?a=1&access_token=x', base + '?a=1;Signature=x',
                   base + '?X-Amz-Date=1', base + '?x-goog-meta=1', base + '?api_key=1', base + '?key=1', base + '?sig=1',
                   base + '?auth=1', base + '?Expires=1', base + '?Policy=1', base + '?to%6Ben=1', base + '?token']
        report = self.audit(refused)
        self.assertEqual(self.web.asked, [])
        self.assertEqual({row['reason'] for row in report['results']}, {'address_not_allowed'})
        self.assertEqual(report['status'], 'incomplete')

    def test_ordinary_queries_are_asked_as_they_are(self):
        for query in ('v=iysCcCRKZA4', 'article=15401&context=series', 'title=Performance:Code', 'keyword=monkey&author=x&design=1'):
            self.assertEqual(links.destination('https://example.org/a?' + query), ('example.org', '/a?' + query))

    def test_one_private_answer_among_public_ones_is_enough_to_refuse(self):
        for family, ip in [(socket.AF_INET, '10.0.0.1'), (socket.AF_INET, '169.254.169.254'), (socket.AF_INET, '224.0.0.1'), (socket.AF_INET, '168.63.129.16'),
                           (socket.AF_INET6, '::1'), (socket.AF_INET6, '::ffff:127.0.0.1')]:
            records = [PUBLIC, (family, socket.SOCK_STREAM, 6, '', (ip, 443))]
            with self.subTest(ip=ip), patch.object(socket, 'getaddrinfo', return_value=records):
                report = self.audit_with_transport()
                self.assertEqual(report['results'][0]['reason'], 'private_address')

    def audit_with_transport(self):
        return links.audit({'sources': [source('https://example.org/a')]}, [], None, links.request, VirtualClock([]))

    def test_connects_to_the_checked_address_and_verifies_the_name(self):
        connection = links.PublicHTTPS('example.org', timeout=links.TIMEOUT)
        with patch.object(socket, 'getaddrinfo', return_value=[PUBLIC]) as resolve, \
                patch.object(socket, 'socket') as create, patch.object(connection._context, 'wrap_socket') as wrap:
            connection.connect()
        resolve.assert_called_once_with('example.org.', 443, type=socket.SOCK_STREAM)
        stream = create.return_value.__enter__.return_value
        stream.connect.assert_called_once_with(PUBLIC[-1])
        stream.settimeout.assert_called_once_with(links.TIMEOUT)
        wrap.assert_called_once_with(stream, server_hostname='example.org')

    def test_nothing_but_source_addresses_is_requested(self):
        row = {**source('https://example.org/a'), 'keys': ['url:https://example.org/key'], 'aliases': ['https://example.org/alias']}
        row['uses'][0]['evidence'] = [{'url': 'https://example.org/evidence'}]
        clock = VirtualClock([row['url']])
        web = Web(clock)
        links.audit({'sources': [row, {**source('x'), 'url': None}]}, [], None, web, clock)
        self.assertEqual([(host, target, method) for _, host, target, method in web.asked], [('example.org', '/a', 'HEAD')])


class SlowServerTests(unittest.TestCase):
    def test_one_byte_now_and_then_does_not_hold_us(self):
        class Plain(links.Hurried, socket.socket):
            pass
        ours, theirs = socket.socketpair()
        stop = threading.Event()

        def drip():
            while not stop.wait(0.05):
                theirs.send(b'x')
        reader = Plain(fileno=ours.detach())
        reader.end = time.monotonic() + 0.4
        sender = threading.Thread(target=drip)
        sender.start()
        started = time.monotonic()
        try:
            with reader, reader.makefile('rb') as file, self.assertRaises(TimeoutError):
                file.readline()
        finally:
            stop.set()
            sender.join()
            theirs.close()
        self.assertLess(time.monotonic() - started, 5)

    def test_every_read_of_a_connection_is_limited(self):
        self.assertTrue(issubclass(links.HurriedTLS, links.Hurried))
        connection = links.PublicHTTPS('example.org', timeout=links.TIMEOUT)
        with patch.object(socket, 'getaddrinfo', return_value=[PUBLIC]), patch.object(socket, 'socket'), patch.object(connection._context, 'wrap_socket'):
            connection.connect()
        self.assertIs(connection._context.sslsocket_class, links.HurriedTLS)
        self.assertLessEqual(connection.sock.end, time.monotonic() + links.TIMEOUT)


class PacingTests(OfflineCase):
    def test_hosts_run_side_by_side_but_each_host_gets_its_pause(self):
        urls = [f'https://host{host}.example.org/{page}' for host in range(12) for page in range(5)]
        urls += [f'https://arxiv.org/abs/{page}' for page in range(5)]
        report = self.audit(urls, takes=0.5)
        self.assertEqual(report['counts']['ok'], 65)
        self.assertEqual(self.web.most_busy, 8)
        for name in {host for _, host, _, _ in self.web.asked}:
            times = [time for time, host, _, _ in self.web.asked if host == name]
            gaps = [later - earlier for earlier, later in zip(times, times[1:])]
            self.assertGreaterEqual(min(gaps), 3 if name == 'arxiv.org' else 1, name)
        self.assertLess(self.clock.now, 20)

    def test_the_longest_host_goes_first(self):
        urls = [f'https://host{host}.example.org/' for host in range(9)] + [f'https://arxiv.org/abs/{page}' for page in range(3)]
        self.audit(urls, takes=1)
        self.assertEqual(min(time for time, host, _, _ in self.web.asked if host == 'arxiv.org'), 0)

    def test_what_does_not_fit_is_listed_and_makes_the_run_incomplete(self):
        with patch.object(links, 'RUN_BUDGET', 10):
            report = self.audit([f'https://arxiv.org/abs/{page}' for page in range(6)])
        self.assertEqual((report['status'], report['counts']['ok'], report['counts']['skipped']), ('incomplete', 4, 2))
        self.assertEqual([row['reason'] for row in report['results'] if row['status'] == 'skipped'], ['time_budget'] * 2)

    def test_a_busy_host_is_left_alone_for_as_long_as_it_asks(self):
        url = 'https://example.org/a'
        report = self.audit([url], {url: [(429, None, '120'), 200]})
        self.assertEqual(report['status'], 'ok')
        self.assertEqual([time for time, *_ in self.web.asked], [0, 120])
        report = self.audit([url, url + 'b'], {url: 429})
        self.assertEqual(report['results'][0], {'id': 'url:' + url, 'url': url, 'status': 'unanswered', 'reason': 'host_busy'})
        self.assertEqual((report['results'][1]['status'], len(self.web.asked)), ('ok', links.REFUSALS + 2))


class AnswerTests(OfflineCase):
    def test_gone_is_only_said_after_a_later_get(self):
        for code in (404, 410):
            report, row = self.one(code)
            self.assertEqual((row['status'], row['http'], report['status']), ('missing', code, 'attention'))
            url = 'https://example.org/a'
            self.assertEqual(report['missing'], [{'id': 'url:' + url, 'title': 'Title of ' + url, 'url': url, 'http': code,
                                                  'plugins': ['agentic-vault']}])
            asked = [(time, method) for time, host, _, method in self.web.asked if host == 'example.org']
            self.assertEqual([method for _, method in asked], ['HEAD', 'GET'])
            self.assertGreaterEqual(asked[1][0] - asked[0][0], links.CONFIRM_PAUSE)

    def test_a_link_that_answers_the_second_time_is_not_gone(self):
        for replies, status in [([404, 200], 'ok'), ([404, 500], 'unanswered'), ([405, 404, 200], 'ok'), ([405, 404, 404], 'missing')]:
            with self.subTest(replies=replies):
                self.assertEqual(self.one(list(replies))[1]['status'], status)

    def test_get_is_used_when_head_is_refused(self):
        for code in (400, 403, 405, 501):
            report, row = self.one({'HEAD': code, 'GET': 200})
            self.assertEqual((row['status'], report['status']), ('ok', 'ok'))

    def test_trouble_on_the_way_is_not_called_gone(self):
        for reply, reason in [(TimeoutError(), 'timeout'), (socket.gaierror(), 'dns'), (ConnectionError(), 'connection'),
                              (ssl.SSLError(), 'tls')]:
            report, row = self.one(reply)
            self.assertEqual((row['status'], row['reason'], report['status']), ('unanswered', reason, 'ok'))
            self.assertEqual(report['unanswered'][0]['reason'], reason)
        self.assertEqual(self.one(403)[1]['status'], 'unanswered')

    def test_a_few_silent_addresses_are_normal_but_a_tenth_is_not(self):
        urls = [f'https://host{host}.example.org/' for host in range(20)]
        for reply in (socket.gaierror(), 403, 429):
            for silent, status in [(2, 'ok'), (3, 'incomplete')]:
                with self.subTest(reply=reply, silent=silent):
                    report = self.audit(urls, {url: reply for url in urls[:silent]})
                    self.assertEqual((report['counts']['unanswered'], report['counts']['skipped'], report['status']), (silent, 0, status))

    def test_only_permanent_redirects_count_as_moved_and_none_is_followed(self):
        for code, status in [(301, 'moved'), (308, 'moved'), (302, 'redirected'), (307, 'redirected')]:
            report, row = self.one((code, '/new'))
            self.assertEqual((row['status'], report['status'], len(report['moved'])), (status, 'ok', int(status == 'moved')))
            self.assertNotIn('/new', [target for _, _, target, _ in self.web.asked])
        self.assertEqual(self.one((301, '/new'))[0]['moved'][0]['to'], 'https://example.org/new')

    def test_a_redirect_with_a_credential_is_not_repeated(self):
        for location in ('https://user:hunter2@example.com/', '/new?token=hunter2', '//10.0.0.1/hunter2'):
            report, row = self.one((301, location))
            self.assertEqual(row['status'], 'moved')
            self.assertNotIn('hunter2', json.dumps(report))

    def test_a_withheld_address_that_opens_again_is_reported(self):
        old = 'https://example.org/old'
        report = self.audit(['https://example.org/a'], excluded=[old])
        self.assertEqual((report['status'], [row['url'] for row in report['back']]), ('attention', [old]))
        report = self.audit(['https://example.org/a'], {old: 404}, excluded=[old])
        self.assertEqual((report['status'], report['missing'], report['counts']['gone']), ('ok', [], 1))


class CommandTests(OfflineCase):
    def run_main(self, reply, *options, where='out/links.json'):
        """(exit code, report or None) of the command on the small valid catalogue."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'data').mkdir()
            catalog = json.loads(FIXTURE.read_text(encoding='utf-8'))['valid']
            (root / 'data/catalog.json').write_text(json.dumps(catalog), encoding='utf-8')
            (root / 'data/excluded-sources.json').write_text(json.dumps({'sources': []}), encoding='utf-8')
            path = root / where
            clock = VirtualClock([row['url'] for row in catalog['sources']])
            with patch.object(links, 'visit', clock.visit), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = links.main(['--report', str(path), *options], root, lambda *_: (reply, None, None), clock)
            return code, json.loads(path.read_text(encoding='utf-8')) if path.exists() else None

    def test_exit_codes_and_report(self):
        for reply, code, status in [(200, 0, 'ok'), (404, 3, 'attention'), (500, 4, 'incomplete')]:
            found, report = self.run_main(reply)
            self.assertEqual((found, report['status'], report['schemaVersion']), (code, status, 1))
            self.assertRegex(report['checkedAt'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00$')
            self.assertEqual(report['counts']['total'], len(report['results']))

    def test_limit(self):
        self.assertEqual(self.run_main(200, '--limit', '1')[1]['counts']['total'], 1)

    def test_a_broken_catalogue_is_an_error_without_a_report(self):
        with patch.object(links, 'validate_catalog', side_effect=ValueError):
            self.assertEqual(self.run_main(200), (2, None))

    def test_the_report_cannot_replace_the_catalogue(self):
        code, kept = self.run_main(200, where='data/catalog.json')
        self.assertEqual((code, 'sources' in kept), (2, True))


if __name__ == '__main__':
    unittest.main()
