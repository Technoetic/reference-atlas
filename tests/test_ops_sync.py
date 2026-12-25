"""What happens to the registry when a cited repository publishes a new release."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import sync_releases as sync
from build_catalog import build
from catalog_rules import validate_catalog
from documents import blob
from reference_identity import PLUGINS, repository

OLDER, OLD, NEW = 'c' * 40, 'a' * 40, 'b' * 40
ALL = sorted(PLUGINS)
AV = 'agentic-vault'
FILE = 'docs/notes.md'
PAPER = 'The ranking follows [Example Ranking](https://arxiv.org/abs/2601.00012).'
KEY = 'arxiv:2601.00012'
WRAPPED = ['The split between memory and evidence', 'comes from the example paper on memory', 'and is applied to every note.']


def snapshot(version, commit, plugin=AV):
    return {'version': version, 'commit': commit, 'url': f'https://github.com/Technoetic/{repository(plugin)}/tree/{commit}'}


def quoted(line, excerpt, file=FILE, plugin=AV, commit=OLD, **more):
    return {'file': file, 'line': line, 'url': blob(plugin, commit, file, line), **({'excerpt': excerpt} if excerpt else {}), **more}


def card(key, uses, **more):
    return {'id': key, 'kind': 'paper', 'title': f'Paper {key}', 'url': 'https://arxiv.org/abs/' + key.split(':')[1], 'keys': [key],
            'aliases': [], 'tags': [], 'uses': [{'plugin': plugin, 'role': 'reference', 'evidence': rows} for plugin, rows in uses], **more}


def registry(*rows, plugins=(AV,), **more):
    return {'schemaVersion': 1, 'updatedAt': '2026-01-01T00:00:00+00:00', 'snapshots': {plugin: {'name': plugin, **snapshot('v1.0.0', OLD, plugin)} for plugin in plugins},
            'sources': [card(KEY, [(plugin, [deepcopy(row) if plugin == AV else quoted(1, PAPER, plugin=plugin) for row in rows or [quoted(1, PAPER)]])
                                   for plugin in plugins])], **more}


class World:
    """Repositories in memory. An exception in place of files or of a release is raised."""

    def __init__(self, old=(PAPER,), new=(PAPER,), version='v1.1.0', plugins=(AV,)):
        def files(value):
            return value if isinstance(value, (dict, Exception)) else {FILE: list(value)}
        self.files = {(plugin, commit): files(value) for plugin in plugins for commit, value in ((OLD, old), (NEW, new))}
        self.releases = {plugin: snapshot(version, NEW, plugin) for plugin in plugins}

    @staticmethod
    def _give(value):
        if isinstance(value, Exception):
            raise value
        return value

    def at(self, plugin, commit):
        return self._give(self.files[plugin, commit])

    def latest(self, plugin):
        return self._give(self.releases[plugin])


class Case(unittest.TestCase):
    def run_plan(self, data, world):
        before = deepcopy(data)
        result, report = sync.plan(data, world, world.latest)
        self.assertEqual(data, before, 'the given registry was changed')
        validate_catalog(result)
        return result, report

    def rows(self, data, part='sources'):
        return data[part][0]['uses'][0]['evidence']

    def kinds(self, report, plugin=AV):
        return [problem['kind'] for problem in report['repositories'][plugin]['problems']]


class Quotations(Case):
    def test_nothing_new_changes_nothing(self):
        world = World()
        world.releases[AV] = snapshot('v1.0.0', OLD)
        result, report = self.run_plan(registry(), world)
        self.assertEqual(result, registry())
        self.assertEqual((report['status'], report['changed'], report['quotations']), ('current', False, {'checked': 1, 'missing': 0}))
        self.assertEqual(report['repositories'][AV], {'from': 'v1.0.0', 'to': 'v1.0.0', 'commit': OLD, 'moved': 0, 'history': 0,
                                                      'verified': 1, 'problems': []})

    def test_a_moved_line_takes_the_address_along(self):
        result, report = self.run_plan(registry(), World(new=['# Notes', '', PAPER]))
        self.assertEqual(self.rows(result), [quoted(3, PAPER, commit=NEW)])
        self.assertEqual(result['snapshots'][AV], {'name': AV, **snapshot('v1.1.0', NEW)})
        self.assertNotIn('historicalSnapshots', result)
        self.assertEqual((report['status'], report['changed']), ('updated', True))
        self.assertEqual([report['repositories'][AV][name] for name in ('from', 'to', 'commit', 'moved', 'history')], ['v1.0.0', 'v1.1.0', NEW, 1, 0])

    def test_a_quotation_over_several_lines(self):
        row = quoted(1, ' '.join(WRAPPED), lineEnd=3)
        result, report = self.run_plan(registry(row), World(old=WRAPPED, new=['# Notes', '', *WRAPPED]))
        self.assertEqual(self.rows(result), [quoted(3, ' '.join(WRAPPED), commit=NEW, lineEnd=5)])
        self.assertEqual(report['quotations']['missing'], 0)
        # Written on one line now: the last line goes, and the words stay as they were.
        result, _ = self.run_plan(registry(row), World(old=WRAPPED, new=['', ' '.join(WRAPPED)]))
        self.assertEqual(self.rows(result), [quoted(2, ' '.join(WRAPPED), commit=NEW)])

    def test_the_nearest_of_several_equal_lines_wins(self):
        filler = ['', 'Other words.', '']
        result, _ = self.run_plan(registry(quoted(5, PAPER)), World(old=['', '', '', '', PAPER], new=[PAPER, *filler, '', PAPER, *filler, PAPER]))
        self.assertEqual([row['line'] for row in self.rows(result)], [6])

    def test_a_quotation_that_went_to_another_file(self):
        result, _ = self.run_plan(registry(), World(new={FILE: ['Nothing here.'], 'docs/ranking.md': ['', PAPER]}))
        self.assertEqual(self.rows(result), [quoted(2, PAPER, file='docs/ranking.md', commit=NEW)])
        result, _ = self.run_plan(registry(), World(new={'docs/ranking.md': [PAPER]}))
        self.assertEqual(self.rows(result), [quoted(1, PAPER, file='docs/ranking.md', commit=NEW)])

    def test_two_files_with_the_quotation_are_no_answer(self):
        result, report = self.run_plan(registry(), World(new={'docs/one.md': [PAPER], 'docs/two.md': [PAPER]}))
        self.assertEqual(self.rows(result), [quoted(1, PAPER, historical=True, version='v1.0.0')])
        self.assertEqual(report['repositories'][AV]['history'], 1)

    def test_a_quotation_that_is_gone_stays_as_history(self):
        kept, gone = 'This sentence stays in the notes.', 'This sentence will leave.'
        world = World(old=[PAPER, '', gone, '', kept], new=['', kept])
        data = registry(quoted(1, PAPER), quoted(3, gone), quoted(5, kept))
        result, report = self.run_plan(data, world)
        self.assertEqual(self.rows(result), [quoted(1, PAPER, historical=True, version='v1.0.0'), quoted(3, gone, historical=True, version='v1.0.0'),
                                             quoted(2, kept, commit=NEW)])
        self.assertEqual(result['historicalSnapshots'], {AV: [snapshot('v1.0.0', OLD)]})
        self.assertEqual([report['repositories'][AV][name] for name in ('moved', 'history')], [1, 2])
        # From now on it is checked at its own commit and never moved again.
        third = 'd' * 40
        world.files[AV, third] = {FILE: [PAPER, '', kept]}
        world.releases[AV] = snapshot('v1.2.0', third)
        again, report = self.run_plan(result, world)
        self.assertEqual(self.rows(again)[:2], self.rows(result)[:2])
        self.assertEqual((again['snapshots'][AV]['version'], report['repositories'][AV]['moved']), ('v1.2.0', 1))
        self.assertEqual((report['quotations'], len(again['historicalSnapshots'][AV])), ({'checked': 3, 'missing': 0}, 1))
        world.files[AV, OLD] = {FILE: ['']}
        _, report = self.run_plan(result, world)
        self.assertEqual(report['quotations'], {'checked': 3, 'missing': 2})

    def test_rows_that_meet_become_one(self):
        data = registry(quoted(1, PAPER), quoted(3, PAPER))
        result, _ = self.run_plan(data, World(old=[PAPER, '', PAPER], new=['', PAPER]))
        self.assertEqual(self.rows(result), [quoted(2, PAPER, commit=NEW)])

    def test_a_quotation_that_is_not_where_it_should_be_is_reported_and_stops_nothing(self):
        for place, old in (('gone', ['Other words.']), ('one line off', ['', PAPER])):
            with self.subTest(place):
                result, report = self.run_plan(registry(), World(old=old, new=[PAPER]))
                self.assertIn({'kind': 'quotation_missing', 'id': 'arxiv:2601.00012', 'url': blob(AV, OLD, FILE, 1)}, report['repositories'][AV]['problems'])
                self.assertEqual((report['quotations'], report['repositories'][AV]['verified']), ({'checked': 1, 'missing': 1}, 0))
                self.assertEqual((report['status'], report['changed'], self.rows(result)[0]['url']), ('attention', True, blob(AV, NEW, FILE, 1)))
        _, report = self.run_plan(registry(quoted(1, ' '.join(WRAPPED), lineEnd=2)), World(old=WRAPPED, new=WRAPPED))
        self.assertEqual(report['quotations']['missing'], 1)

    def test_the_address_of_the_source_itself_never_moves(self):
        result, _ = self.run_plan(registry(), World(new=['', PAPER]))
        self.assertEqual((result['sources'][0]['url'], result['sources'][0]['aliases']), ('https://arxiv.org/abs/2601.00012', []))

    def test_a_file_name_stays_as_it_is_written(self):
        name = 'docs/참고 자료.md'
        result, _ = self.run_plan(registry(quoted(1, PAPER, file=name)), World(old={name: [PAPER]}, new={name: ['', PAPER]}))
        self.assertTrue(self.rows(result)[0]['url'].endswith(f'/{NEW}/{name}#L2'))


class Mentions(Case):
    """Rows of `cited` have no quotation, so their key is what has to be found again."""

    CVE = 'The fix for CVE-2026-1001 is in place.'

    def move(self, new, rows=None):
        entry = {'keys': ['cve:CVE-2026-1001'], 'title': 'CVE-2026-1001', 'reason': 'vulnerability', 'see': None,
                 'uses': [{'plugin': AV, 'evidence': rows or [quoted(3, None)]}]}
        result, report = self.run_plan(registry(cited=[entry]), World(old=[PAPER, '', self.CVE], new=new))
        self.assertEqual(report['unregistered'], [])
        return self.rows(result, 'cited'), result

    def test_nearest_in_the_same_file(self):
        rows, _ = self.move({'docs/a.md': ['', '', self.CVE], FILE: [self.CVE, PAPER, '', '', self.CVE, '', '', '', self.CVE]})
        self.assertEqual(rows, [quoted(1, None, commit=NEW)])
        rows, _ = self.move({FILE: [self.CVE, PAPER, '', self.CVE]})
        self.assertEqual(rows, [quoted(4, None, commit=NEW)])

    def test_in_another_file(self):
        rows, _ = self.move({FILE: [PAPER], 'docs/fixes.md': ['', self.CVE]})
        self.assertEqual(rows, [quoted(2, None, file='docs/fixes.md', commit=NEW)])

    def test_gone(self):
        rows, result = self.move([PAPER])
        self.assertEqual(rows, [quoted(3, None, historical=True, version='v1.0.0')])
        self.assertEqual(result['historicalSnapshots'], {AV: [snapshot('v1.0.0', OLD)]})

    def test_another_repository_that_names_the_same_address_joins(self):
        entry = {'keys': ['cve:CVE-2026-1001'], 'title': 'CVE-2026-1001', 'reason': 'vulnerability', 'see': None,
                 'uses': [{'plugin': AV, 'evidence': [quoted(2, None)]}]}
        world = World(old=[PAPER, self.CVE], new=[PAPER, self.CVE], plugins=(AV, 'epcis', 'bqa'))
        world.files['bqa', NEW] = {FILE: [PAPER]}
        result, _ = self.run_plan(registry(cited=[entry], plugins=(AV, 'epcis', 'bqa')), world)
        self.assertEqual(result['cited'][0]['uses'], [{'plugin': AV, 'evidence': [quoted(2, None, commit=NEW)]},
                                                      {'plugin': 'epcis', 'evidence': [quoted(2, None, plugin='epcis', commit=NEW)]}])


class Repositories(Case):
    def test_one_broken_repository_does_not_hold_back_the_others(self):
        broken = 'epcis'
        for name, breakage in {
            'release': lambda world: world.releases.update({broken: HTTPError('https://api.github.com/x', 502, 'no', {}, None)}),
            'archive': lambda world: world.files.update({(broken, NEW): URLError('no')}),
            'moved tag': lambda world: world.releases.update({broken: snapshot('v1.0.0', NEW, broken)}),
        }.items():
            with self.subTest(name):
                data, world = registry(plugins=ALL), World(new=['', PAPER], plugins=ALL)
                breakage(world)
                result, report = self.run_plan(data, world)
                self.assertEqual({plugin: row['version'] for plugin, row in result['snapshots'].items()},
                                 {plugin: 'v1.0.0' if plugin == broken else 'v1.1.0' for plugin in ALL})
                for use in result['sources'][0]['uses']:
                    expected = quoted(1, PAPER, plugin=broken) if use['plugin'] == broken else quoted(2, PAPER, plugin=use['plugin'], commit=NEW)
                    self.assertEqual(use['evidence'], [expected])
                self.assertEqual([len(row['problems']) for row in report['repositories'].values()], [int(plugin == broken) for plugin in ALL])
                self.assertEqual((report['status'], report['changed']), ('attention', True))

    def test_retag_and_rollback_change_nothing(self):
        for version in ('v1.0.0', 'v0.9.9'):
            with self.subTest(version):
                result, report = self.run_plan(registry(), World(version=version))
                self.assertEqual(result, registry())
                self.assertEqual(report['repositories'][AV]['problems'], [{'kind': 'retag_or_rollback', 'version': version, 'commit': NEW}])
                self.assertEqual((report['status'], report['changed']), ('attention', False))

    def test_versions_are_compared_as_numbers(self):
        data = registry()
        data['snapshots'][AV]['version'] = 'v1.9.0'
        result, _ = self.run_plan(data, World(version='v1.10.0'))
        self.assertEqual(result['snapshots'][AV]['version'], 'v1.10.0')

    def test_a_result_that_breaks_the_rules_is_put_back(self):
        # A second tag on the same commit cannot turn a lost quotation into history of that commit.
        data, world = registry(plugins=ALL), World(new=['', PAPER], plugins=ALL)
        world.files[AV, OLD] = {FILE: ['Other words.']}
        world.releases[AV] = snapshot('v1.1.0', OLD)
        result, report = self.run_plan(data, world)
        self.assertEqual(result['snapshots'][AV], data['snapshots'][AV])
        self.assertEqual(next(use for use in result['sources'][0]['uses'] if use['plugin'] == AV)['evidence'], [quoted(1, PAPER)])
        self.assertEqual(self.kinds(report), ['quotation_missing', 'invalid'])
        self.assertIn('historicalSnapshots', report['repositories'][AV]['problems'][1]['detail'])
        self.assertEqual([row['to'] for row in report['repositories'].values()], ['v1.0.0' if plugin == AV else 'v1.1.0' for plugin in ALL])

    def test_an_unreadable_old_commit_does_not_freeze_the_repository(self):
        result, report = self.run_plan(registry(), World(old=URLError('no'), new=['', PAPER]))
        self.assertEqual(self.rows(result), [quoted(2, PAPER, commit=NEW)])
        self.assertEqual((report['status'], report['quotations'], self.kinds(report)), ('attention', {'checked': 0, 'missing': 0}, ['failed']))

    def test_nothing_readable_is_an_error(self):
        world = World(old=URLError('no'), new=URLError('no'), plugins=ALL)
        result, report = self.run_plan(registry(plugins=ALL), world)
        self.assertEqual((result, report['status']), (registry(plugins=ALL), 'error'))
        self.assertEqual([row['problems'] for row in report['repositories'].values()], [[{'kind': 'failed', 'error': 'URLError'}]] * 6)


class Unregistered(Case):
    NEWS = 'We also read https://arxiv.org/abs/2601.00099 for this.'

    def test_reported_every_time_and_never_in_the_way(self):
        world = World(new=[PAPER, '', self.NEWS])
        expected = [{'plugin': AV, 'key': 'arxiv:2601.00099', 'raw': 'https://arxiv.org/abs/2601.00099', 'file': FILE, 'line': 3,
                     'reason': 'unregistered', 'url': blob(AV, NEW, FILE, 3)}]
        first, report = self.run_plan(registry(), world)
        self.assertEqual((report['unregistered'], report['status'], report['changed']), (expected, 'attention', True))
        self.assertEqual(first['snapshots'][AV]['version'], 'v1.1.0')
        second, report = self.run_plan(first, world)
        self.assertEqual((report['unregistered'], report['status'], report['changed']), (expected, 'attention', False))
        second['sources'].append(card('arxiv:2601.00099', [(AV, [quoted(3, self.NEWS, commit=NEW)])]))
        _, report = self.run_plan(second, world)
        self.assertEqual((report['unregistered'], report['status']), ([], 'current'))

    def test_a_card_without_a_use_in_this_repository(self):
        data = registry(plugins=(AV, 'bqa'))
        data['sources'].append(card('arxiv:2601.00099', [('bqa', [quoted(3, self.NEWS, plugin='bqa')])]))
        world = World(old=[PAPER, '', self.NEWS], new=[PAPER, '', self.NEWS], plugins=(AV, 'bqa'))
        _, report = self.run_plan(data, world)
        self.assertEqual([(row['plugin'], row['reason']) for row in report['unregistered']], [(AV, 'new_use')])


class CommandLine(Case):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / 'data').mkdir()
        (self.root / 'data/excluded-sources.json').write_text('{"sources": []}', encoding='utf-8')
        data = registry()
        data['sources'][0]['title'] = '예시 논문'
        (self.root / sync.REGISTRY).write_bytes(sync.encode(data))
        build(self.root)
        self.before = self.files()

    def files(self):
        return {path.relative_to(self.root).as_posix(): path.read_bytes() for path in self.root.rglob('*') if path.is_file()}

    def call(self, world, *arguments):
        """(exit code, report) of a run on the temporary folder."""
        with patch.object(sync, 'Documents', return_value=world) as self.documents, patch.object(sync, 'latest', world.latest), \
                redirect_stdout(io.StringIO()) as self.output, redirect_stderr(self.output):
            code = sync.main(list(arguments), root=self.root)
        self.output.getvalue().encode('cp949')
        return code, json.loads(self.output.getvalue())

    def test_only_apply_writes(self):
        code, report = self.call(World(new=['', PAPER]))
        self.assertEqual((code, report['status'], report['changed'], self.files()), (0, 'updated', True, self.before))

    def test_apply_replaces_the_three_files_and_nothing_else(self):
        out = self.root / 'report.json'
        code, report = self.call(World(new=['', PAPER]), '--apply', '--report', str(out), '--checkouts', 'clones')
        self.assertEqual((code, report['status']), (0, 'updated'))
        self.documents.assert_called_once_with(Path('clones'))
        after = self.files()
        self.assertEqual(json.loads(after.pop('report.json')), report)
        self.assertEqual({name for name in after if after[name] != self.before.get(name)}, set(sync.PUBLISHED))
        self.assertEqual(set(after), set(self.before))
        self.assertEqual(list(self.root.iterdir()), [self.root / 'data', out], 'a temporary folder was left behind')
        for name in sync.PUBLISHED:
            self.assertIn(blob(AV, NEW, FILE, 2), after[name].decode('utf-8'))
        written = after[sync.REGISTRY].decode('utf-8')
        self.assertTrue(written.startswith('{\n  "schemaVersion": 1,') and written.endswith('}\n') and '예시 논문' in written and '\r' not in written)
        self.assertGreater(json.loads(written)['updatedAt'], '2026-01-01T00:00:00+00:00')

    def test_an_update_with_an_open_question_is_written_and_reported(self):
        code, report = self.call(World(new=['', PAPER, '', Unregistered.NEWS]), '--apply')
        self.assertEqual((code, report['status'], report['changed'], len(report['unregistered'])), (3, 'attention', True, 1))
        self.assertIn(NEW, (self.root / sync.REGISTRY).read_text(encoding='utf-8'))

    def test_a_failed_replacement_puts_every_file_back(self):
        replace = Path.replace
        for victim in sync.PUBLISHED:
            def fail(source, target, victim=victim):
                if target == self.root / victim and '/new/' in source.as_posix():
                    raise PermissionError(f'{source} is in use')
                return replace(source, target)
            with self.subTest(victim), patch.object(Path, 'replace', fail):
                code, report = self.call(World(new=['', PAPER]), '--apply')
                self.assertEqual((code, report['status'], report['changed']), (1, 'error', False))
                self.assertEqual(report['error'], {'kind': 'failed', 'error': 'PermissionError'})
                self.assertEqual(self.files(), self.before)

    def test_an_edit_made_during_the_run_is_not_overwritten(self):
        world = World(new=['', PAPER])
        edited = self.before[sync.REGISTRY] + b'\n'

        def edit_meanwhile(plugin):
            (self.root / sync.REGISTRY).write_bytes(edited)
            return world.releases[plugin]
        world.latest = edit_meanwhile
        code, _ = self.call(world, '--apply')
        self.assertEqual((code, self.files()), (1, {**self.before, sync.REGISTRY: edited}))

    def test_links_in_place_of_the_files_are_refused(self):
        for name in ('data', *sync.PUBLISHED):
            with self.subTest(name), patch.object(Path, 'is_symlink', lambda path, name=name: path == self.root / name):
                code, _ = self.call(World(new=['', PAPER]), '--apply')
                self.assertEqual((code, self.files()), (1, self.before))

    def test_exit_codes(self):
        same = World()
        same.releases[AV] = snapshot('v1.0.0', OLD)
        for world, code, status in ((same, 0, 'current'), (World(version='v0.1.0'), 3, 'attention'), (World(old=URLError('no'), new=URLError('no')), 1, 'error')):
            with self.subTest(status):
                got, report = self.call(world, '--apply')
                self.assertEqual((got, report['status'], self.files()), (code, status, self.before))

    def test_an_unreadable_registry_still_leaves_a_complete_report(self):
        (self.root / sync.REGISTRY).write_text('{', encoding='utf-8')
        out = self.root / 'report.json'
        code, report = self.call(World(), '--report', str(out))
        self.assertEqual((code, report['status'], report['error']['error']), (1, 'error', 'JSONDecodeError'))
        self.assertEqual(json.loads(out.read_text(encoding='utf-8')), report)
        _, sound = sync.plan(registry(), World(), World().latest)
        self.assertEqual(set(sound) - set(report), set())

    def test_errors_never_show_their_text(self):
        world = World()
        for error, expected in (
            (HTTPError('https://api.github.com/x?key=SECRET', 403, 'Bearer SECRET', {'X': 'SECRET'}, None),
             {'kind': 'failed', 'error': 'HTTPError', 'httpStatus': 403, 'service': 'GitHub API'}),
            (HTTPError('https://codeload.github.com/SECRET', 404, 'SECRET', {}, None),
             {'kind': 'failed', 'error': 'HTTPError', 'httpStatus': 404, 'service': 'GitHub 보관 파일'}),
            (FileNotFoundError('C:/SECRET/file'), {'kind': 'failed', 'error': 'FileNotFoundError'}),
        ):
            with self.subTest(expected):
                world.releases[AV] = error
                _, report = self.call(world)
                self.assertEqual(report['repositories'][AV]['problems'], [expected])
                self.assertNotIn('SECRET', self.output.getvalue())


if __name__ == '__main__':
    unittest.main()
