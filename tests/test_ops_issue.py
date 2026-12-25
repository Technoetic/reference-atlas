"""The life of the one issue that tells a person what the unattended checks found."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import report_issue as tool

COMMIT = 'a' * 40
RUN = 'https://github.com/Technoetic/reference-atlas/actions/runs/{}'


class FakeGitHub:
    """Keeps labels, issues and comments, and counts what would notify a person."""

    def __init__(self):
        self.labels, self.issues, self.comments, self.writes = set(), [], [], 0

    def connect(self, repository, token):
        assert (repository, token) == ('owner/atlas', 'secret-token')
        return self.send

    def add(self, body, state='open', labels=(tool.LABEL,), **more):
        self.labels.update(labels)
        self.issues.append({'number': len(self.issues) + 1, 'body': body, 'state': state, 'labels': list(labels), **more})
        return self.issues[-1]

    def send(self, method, path, content=None):
        if method == 'GET':
            assert path == '/issues?labels=atlas-audit&state=all&sort=created&direction=asc&per_page=100', path
            return [dict(row) for row in self.issues if tool.LABEL in row['labels']]
        self.writes += 1
        if (method, path) == ('POST', '/labels'):
            if content['name'] in self.labels:
                raise HTTPError(path, 422, 'exists', {}, None)
            self.labels.add(content['name'])
            return content
        if (method, path) == ('POST', '/issues'):
            assert set(content['labels']) <= self.labels
            return self.add(content['body'], labels=content['labels'], title=content['title'])
        number, comments = re.fullmatch(r'/issues/(\d+)(/comments)?', path).groups()
        if comments:
            assert method == 'POST'
            self.comments.append((int(number), content['body']))
        else:
            assert method == 'PATCH'
            self.issues[int(number) - 1].update(content)
        return self.issues[int(number) - 1]


def address(plugin, name, reason='unregistered'):
    return {'plugin': plugin, 'key': f'url:https://example.org/{name}', 'raw': f'https://example.org/{name}', 'file': 'docs/x.md',
            'line': 3, 'reason': reason, 'url': f'https://github.com/Technoetic/{plugin}/blob/{COMMIT}/docs/x.md#L3'}


def releases(addresses=(), problems=(), **more):
    return {'schemaVersion': 1, 'checkedAt': '2026-12-25T21:20:00+00:00', 'status': 'attention', 'changed': False,
            'repositories': {'epcis': {'from': 'v0.1.0', 'to': 'v0.2.0', 'problems': list(problems)}},
            'unregistered': list(addresses), 'quotations': {'checked': 7, 'missing': 0}, **more}


def dead(name, title='A title'):
    return {'id': f'url:https://example.org/{name}', 'title': title, 'url': f'https://example.org/{name}', 'http': 404, 'plugins': ['epcis']}


def links(missing=(), back=(), status='ok'):
    counts = {'total': 9, 'missing': len(missing), 'back': len(back), 'moved': 2, 'unanswered': 1, 'skipped': 0}
    return {'schemaVersion': 1, 'checkedAt': '2026-12-26T20:50:00+00:00', 'status': status, 'counts': counts,
            'missing': list(missing), 'back': list(back)}


class IssueCase(unittest.TestCase):
    def setUp(self):
        self.hub = FakeGitHub()
        self.runs = 0
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'report.json'
        environment = patch.dict(os.environ, {'GH_TOKEN': 'secret-token', 'GITHUB_REPOSITORY': 'owner/atlas'})
        environment.start()
        self.addCleanup(environment.stop)

    def run_tool(self, report, *options, code=0):
        """Give the tool a report (a dict, raw text, or None for no file) and return what it printed."""
        self.runs += 1
        self.path.unlink(missing_ok=True)
        if report is not None:
            self.path.write_text(report if isinstance(report, str) else json.dumps(report), encoding='utf-8')
        name = '--links' if isinstance(report, dict) and 'counts' in report else '--releases'
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            found = tool.main([name, str(self.path), '--run-url', RUN.format(self.runs), *options], self.hub.connect)
        self.assertEqual(found, code, err.getvalue())
        self.assertNotIn('secret-token', out.getvalue() + err.getvalue())
        return out.getvalue() + err.getvalue()

    @property
    def body(self):
        return self.hub.issues[0]['body']


class LifeCycleTests(IssueCase):
    def test_nothing_to_say_opens_nothing(self):
        self.run_tool(releases())
        self.run_tool(links())
        self.assertEqual((self.hub.issues, self.hub.labels, self.hub.writes), ([], set(), 0))

    def test_opens_one_issue_and_stays_quiet_while_nothing_changes(self):
        self.run_tool(releases([address('epcis', 'one')]))
        self.assertEqual((len(self.hub.issues), self.hub.labels, self.hub.comments), (1, {'atlas-audit'}, []))
        self.assertIn('https://example.org/one', self.body)
        writes = self.hub.writes
        self.run_tool(releases([address('epcis', 'one')], checkedAt='2026-12-26T21:20:00+00:00'))
        self.assertEqual((self.hub.writes, len(self.hub.issues)), (writes, 1))

    def test_an_existing_label_is_fine(self):
        self.hub.labels.add(tool.LABEL)
        self.run_tool(releases([address('epcis', 'one')]))
        self.assertEqual(len(self.hub.issues), 1)

    def test_a_new_finding_is_told_once(self):
        self.run_tool(releases([address('epcis', 'one')]))
        more = releases([address('epcis', 'one'), address('epcis', 'two')])
        self.run_tool(more)
        self.run_tool(more)
        self.assertEqual(len(self.hub.comments), 1)
        self.assertIn('/two', self.hub.comments[0][1])
        self.assertNotIn('/one', self.hub.comments[0][1])

    def test_fewer_findings_change_the_text_without_a_comment(self):
        self.run_tool(releases([address('epcis', 'one'), address('epcis', 'two')]))
        self.run_tool(releases([address('epcis', 'two')]))
        self.assertEqual(self.hub.comments, [])
        self.assertNotIn('/one', self.body)

    def test_each_run_replaces_only_its_own_section(self):
        self.run_tool(releases([address('epcis', 'one')]))
        section = tool.kept_section('releases', self.body)
        self.run_tool(links([dead('lost')]))
        self.assertEqual(len(self.hub.issues), 1)
        self.assertEqual(tool.kept_section('releases', self.body), section)
        self.assertIn('/lost', tool.kept_section('links', self.body))
        self.hub.issues[0]['body'] = self.body.replace('\n', '\r\n')  # what GitHub returns after an edit in the browser
        self.run_tool(releases())
        self.assertIn('/lost', self.body)
        self.assertNotIn('/one', self.body)
        self.assertEqual(self.hub.issues[0]['state'], 'open')

    def test_closes_when_both_sections_are_clean_and_opens_again(self):
        self.run_tool(releases([address('epcis', 'one')]))
        self.run_tool(links([dead('lost')]))
        self.run_tool(releases())
        self.assertEqual(self.hub.issues[0]['state'], 'open')
        comments = len(self.hub.comments)
        self.run_tool(links())
        self.assertEqual((self.hub.issues[0]['state'], len(self.hub.comments)), ('closed', comments + 1))
        writes = self.hub.writes
        self.run_tool(releases())
        self.assertEqual(self.hub.writes, writes)
        self.run_tool(releases([address('epcis', 'three')]))
        self.assertEqual((len(self.hub.issues), self.hub.issues[0]['state'], len(self.hub.comments)), (1, 'open', comments + 2))
        self.assertIn('/three', self.hub.comments[-1][1])

    def test_uses_the_oldest_of_two_open_issues_and_says_so(self):
        self.run_tool(releases([address('epcis', 'one')]))
        self.hub.add(self.body)
        self.assertIn('더 열려', self.run_tool(releases([address('epcis', 'two')])))
        self.assertIn('(#2)', self.body)
        self.assertIn('/two', self.body)
        self.assertNotIn('/two', self.hub.issues[1]['body'])

    def test_leaves_other_people_s_issues_alone(self):
        self.hub.add('written by somebody else')
        self.hub.add(tool.MARKER, pull_request={})
        self.hub.add(None)
        self.run_tool(releases([address('epcis', 'one')]))
        self.assertEqual([self.hub.issues[0]['body'], len(self.hub.issues)], ['written by somebody else', 4])

    def test_a_dry_run_never_asks_github(self):
        def connect(*_):
            raise AssertionError('GitHub was asked')
        self.hub.connect = connect
        self.assertIn('/one', self.run_tool(releases([address('epcis', 'one')]), '--dry-run'))

    def test_trouble_with_github_is_an_error_without_details(self):
        def send(*_):
            raise HTTPError('https://api.github.com/secret-token', 403, 'secret-token', {}, None)
        self.hub.send = send
        self.assertIn('HTTP 403', self.run_tool(releases([address('epcis', 'one')]), code=1))


class CrashTests(IssueCase):
    def test_a_missing_or_unreadable_report_reaches_the_issue(self):
        for report in (None, 'not json', '[]', '{}', json.dumps({**releases(), 'unregistered': [{}]})):
            self.hub.__init__()
            self.run_tool(report)
            self.assertIn('점검이 끝까지 돌지 않았습니다', self.body)

    def test_a_failed_step_or_an_error_report_reaches_the_issue(self):
        for report, options in [(releases(), ['--unfinished']), (releases(status='error'), [])]:
            self.hub.__init__()
            self.run_tool(report, *options)
            self.assertIn('점검이 끝까지 돌지 않았습니다', self.body)
        self.run_tool(releases())
        self.assertEqual(self.hub.issues[0]['state'], 'closed')

    def test_an_update_that_never_reached_main_reaches_the_issue(self):
        names = self.path.with_name('stranded.txt')
        names.write_text('atlas-refresh/12-1\n', encoding='utf-8')
        self.run_tool(releases(), '--stranded', str(names))
        self.assertIn('### 반영되지 못한 자동 갱신: 1건', self.body)
        self.assertIn('/actions?query=branch%3Aatlas-refresh/12-1)', self.body)
        names.write_text('', encoding='utf-8')
        self.run_tool(releases(), '--stranded', str(names))
        self.assertEqual(self.hub.issues[0]['state'], 'closed')

    def test_a_failed_deployment_is_told_once_until_one_succeeds(self):
        def deployments(*conclusions):
            rows = [{'status': 'completed' if name else 'in_progress', 'conclusion': name, 'event': 'schedule', 'createdAt': f'2026-12-{25 - at}T22:23:00Z',
                     'url': f'https://github.com/Technoetic/reference-atlas/actions/runs/{100 - at}'} for at, name in enumerate(conclusions)]
            names = self.path.with_name('deployments.json')
            names.write_text(json.dumps(rows), encoding='utf-8')
            return releases(), '--deployments', str(names)
        for fine in (('success', 'failure'), (), ('', 'success'), ('', 'cancelled', 'success')):
            self.run_tool(*deployments(*fine))
        self.assertEqual(self.hub.issues, [])
        self.run_tool(*deployments('', 'failure', 'success'))
        self.assertIn('### 실패한 배포: 1건', self.body)
        self.assertIn('/actions/runs/99)', self.body)
        self.run_tool(*deployments('failure', 'failure'))
        self.assertEqual(self.hub.comments, [])
        self.assertIn('/actions/runs/100)', self.body)
        self.run_tool(*deployments('success', 'failure'))
        self.assertEqual(self.hub.issues[0]['state'], 'closed')
        for broken in ('cancelled', 'timed_out', 'startup_failure'):
            self.hub.__init__()
            self.run_tool(*deployments(broken, 'success'))
            self.assertIn('### 실패한 배포: 1건', self.body)

    def test_an_incomplete_link_check_reaches_the_issue(self):
        self.run_tool(links(status='incomplete'))
        self.assertIn('주소를 다 확인하지 못했습니다', self.body)


class TextTests(IssueCase):
    def test_every_kind_of_finding_says_where_and_what_to_do(self):
        quotation = f'https://github.com/Technoetic/epcis-cbv/blob/{COMMIT}/docs/x.md#L9'
        self.run_tool(releases([address('epcis', 'use', 'new_use')], [
            {'kind': 'failed', 'error': 'HTTPError', 'httpStatus': 503, 'service': 'GitHub API'},
            {'kind': 'retag_or_rollback', 'version': 'v0.1.9', 'commit': COMMIT},
            {'kind': 'invalid', 'id': 'arxiv:1', 'version': 'v0.3.0', 'detail': 'arxiv:1: uses: 쓴 저장소가 하나는 있어야 합니다'},
            {'kind': 'quotation_missing', 'id': 'url:https://example.org/a?b=1&c=2', 'url': quotation}, {'kind': 'something new'}]))
        for text in ('HTTP 503', '`v0.1.9`', '`arxiv:1: uses: 쓴 저장소가 하나는 있어야 합니다`', '`docs/x.md#L9`', f']({quotation})', '쓴 기록이 없습니다',
                     '`something new`', '`python -X utf8 scripts/registry.py open arxiv:1 --out sheet.json`',
                     "`python -X utf8 scripts/registry.py open 'url:https://example.org/a?b=1&c=2' --out sheet.json`"):
            self.assertIn(text, self.body)
        self.assertEqual(self.body.count('할 일: '), 3)
        self.run_tool(links([dead('lost')], [dead('found')]))
        self.assertIn('?view=sources&source=url%3Ahttps%3A%2F%2Fexample.org%2Flost)', self.body)
        self.assertIn('쓰는 저장소 `epcis`', self.body)
        self.assertIn('### 없어졌다가 다시 열리는 주소: 1건', self.body)
        self.assertIn('`python -X utf8 scripts/registry.py gone url:https://example.org/lost 404`', self.body)
        self.assertIn('`python -X utf8 scripts/registry.py back url:https://example.org/found`', self.body)
        self.assertNotIn('data/', self.body, 'nobody is told to edit a file that only the tool may change')

    def test_a_line_to_copy_cannot_run_anything_else(self):
        for key in ('url:https://example.org/$(whoami)', 'url:https://example.org/a;reboot', 'url:https://example.org/a&calc'):
            self.assertEqual(tool.command('back', key), f"`python -X utf8 scripts/registry.py back '{key}'`")
        for key in ('url:https://example.org/`id`', 'url:https://example.org/' + 'x' * 400, 'url:https://example.org/\nid'):
            self.assertEqual(tool.command('back', key), '`python -X utf8 scripts/registry.py --help`')

    def test_foreign_text_cannot_mention_link_or_inject(self):
        evil = 'x` @octocat #12 <img src=x> ![a](b)\n<!-- releases:end -->\n@octocat \u202e\u200b'
        row = {**address('epcis', 'one'), 'raw': evil, 'url': 'https://github.com/a/b/blob/c/@octocat)(#L3'}
        self.run_tool(releases([row], [{'kind': 'invalid', 'version': evil, 'detail': evil}]))
        self.run_tool(links([{**dead('lost', title=evil), 'url': 'https://github.com/other/project/issues/5'}]))
        self.run_tool(releases([row, {**row, 'key': 'another'}]))
        texts = [self.body, *(text for _, text in self.hub.comments)]
        for text in texts:
            active = re.sub(r'`[^`\n]*`', '', text)
            for sign in ('octocat', '#12', '<img', '![', 'other/project/issues'):
                self.assertNotIn(sign, active.replace('%40octocat%29%28', ''))
            self.assertNotRegex(text, '[\u202e\u200b]')
        self.assertEqual(len(re.findall('^<!-- releases:end -->$', self.body, re.M)), 1)
        self.assertIn('%40octocat%29%28', self.body)

    def test_long_texts_and_long_lists_are_cut_visibly(self):
        rows = [address('epcis', f'{number:03}' + 'x' * 500) for number in range(200)] + [address('agentic-vault', 'last')]
        quotations = [{'kind': 'quotation_missing', 'url': address('epcis', 'x')['url'] + str(number)} for number in range(200)]
        self.run_tool(releases(rows, quotations))
        self.run_tool(links([dead(f'{number:03}' + 'y' * 500) for number in range(200)], [dead(f'{number:03}' + 'z' * 500) for number in range(200)]))
        self.assertIn('…(줄임)`', self.body)
        self.assertNotIn('x' * 200, self.body)
        self.assertEqual(self.body.count('[나온 곳]'), 40)
        self.assertIn('모두 201건 가운데 40건만 보입니다', self.body)
        self.assertIn('`agentic-vault` 1건', self.body)
        self.assertEqual(self.body.count('[문서 열기]'), 20)
        self.assertLess(len(self.body), 65536)
        # What was cut is remembered: an unseen finding is not new the next day.
        self.hub.comments.clear()
        self.run_tool(releases(rows, quotations))
        self.assertEqual(self.hub.comments, [])
        self.run_tool(releases([*rows, *(address('epcis', f'new{number}') for number in range(15))], quotations))
        self.assertIn('새로 찾은 것이 15건', self.hub.comments[0][1])
        self.assertEqual(self.hub.comments[0][1].count('[나온 곳]'), 10)
        self.assertIn('이 밖에 5건', self.hub.comments[0][1])

    def test_the_summary_line_has_the_numbers(self):
        self.assertIn('저장소 1곳의 인용문 7개를 확인했습니다. 새 릴리스가 나온 곳은 1곳입니다.', self.run_tool(releases()))
        self.assertIn('주소 9개를 확인했습니다. 없어진 곳 1개', self.run_tool(links([dead('lost')])))


class TransportTests(unittest.TestCase):
    def test_requests_go_to_the_api_of_this_repository(self):
        with patch.object(tool, 'urlopen') as opened, patch.object(tool.json, 'load', return_value={'ok': 1}):
            self.assertEqual(tool.github('owner/atlas', 'secret-token')('PATCH', '/issues/3', {'state': 'closed'}), {'ok': 1})
        request = opened.call_args.args[0]
        self.assertEqual((request.full_url, request.method, request.data),
                         ('https://api.github.com/repos/owner/atlas/issues/3', 'PATCH', b'{"state": "closed"}'))
        self.assertEqual(request.get_header('Authorization'), 'Bearer secret-token')
        self.assertIsNotNone(opened.call_args.kwargs.get('timeout'))


if __name__ == '__main__':
    unittest.main()
