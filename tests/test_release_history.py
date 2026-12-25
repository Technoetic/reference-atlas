"""The list of updates (scripts/release_history.py), made from small hand-made catalogues."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import release_history as history
from reference_identity import REPOSITORY_LIST

ONE, TWO, THREE = 'arxiv:2601.00001', 'arxiv:2601.00002', 'arxiv:2601.00003'
NOON = '2026-03-01T03:00:00+00:00'


def card(key, *more, kind='paper'):
    return {'id': key, 'kind': kind, 'title': f'Title of {key}', 'keys': [key, *more]}


def catalog(*cards, at=NOON, versions=None):
    return {'updatedAt': at, 'snapshots': {plugin: {'version': version} for plugin, version in (versions or {}).items()}, 'sources': list(cards)}


class Rows(unittest.TestCase):
    def added(self, *snapshots):
        return [(row['added'], row['removed'], row['total']) for row in history.changes(snapshots)]

    def test_a_step_names_versions_cards_and_the_day_in_korea(self):
        old = catalog(card(ONE), versions={'bqa': 'v1.0.0'})
        new = catalog(card(TWO), card('name:a draft', kind='research-name'), at='2026-03-01T17:00:00Z', versions={'bqa': 'v1.0.1'})
        self.assertEqual(history.changes([new, new, old]), [
            {'date': '2026-03-02', 'versions': {'bqa': ['v1.0.0', 'v1.0.1']}, 'added': [TWO], 'removed': 1, 'total': 1}])

    def test_a_card_with_a_new_id_is_not_a_new_card(self):
        renamed = catalog(card('github:new/name', 'github:old/name'))
        first = catalog(card('github:old/name'), at='2026-02-01T03:00:00+00:00')
        self.assertEqual(self.added(renamed, first), [])
        # The step that brought it lists the id it has today, so its date and its link stay.
        self.assertEqual([(row['date'], row['added']) for row in history.changes([renamed, first, catalog()])], [('2026-02-01', ['github:new/name'])])

    def test_other_spellings_of_an_id_are_the_same_card(self):
        for old, new in (('url:http://www.example.org/Page/', 'url:https://example.org/page'), ('name:a study', 'url:https://example.org/study')):
            with self.subTest(old):
                self.assertEqual(self.added(catalog(card(new, 'name:a study')), catalog(card(old))), [])

    def test_of_two_cards_that_became_one_one_is_removed(self):
        self.assertEqual(self.added(catalog(card(ONE, TWO)), catalog(card(ONE), card(TWO))), [([], 1, 1)])

    def test_a_card_that_no_longer_exists_is_counted_but_not_offered(self):
        self.assertEqual(self.added(catalog(card(ONE)), catalog(card(ONE), card(TWO)), catalog()), [([], 1, 1), ([ONE], 0, 2)])

    def test_former_names_of_a_repository_are_told_as_todays(self):
        for row in REPOSITORY_LIST:
            for name in row['former']:
                with self.subTest(name):
                    steps = history.changes([catalog(versions={row['id']: 'v2.0.0'}), catalog(versions={name: 'v1.0.0'})])
                    self.assertEqual([step['versions'] for step in steps], [{row['id']: ['v1.0.0', 'v2.0.0']}])

    def test_the_newest_rows_are_kept(self):
        steps = [catalog(card(ONE), card(TWO), card(THREE)), catalog(card(ONE), card(TWO)), catalog(card(ONE)), catalog()]
        self.assertEqual([row['added'] for row in history.changes(steps, limit=2)], [[THREE], [TWO]])

    def test_a_date_needs_a_timezone(self):
        with self.assertRaises(ValueError):
            history.changes([catalog(card(ONE), at='2026-03-01T03:00:00'), catalog()])


class Files(unittest.TestCase):
    """The same, with git answering from memory: commits are listed newest first."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.list = self.root / history.LIST
        self.list.parent.mkdir(parents=True)
        self.published = catalog(card(ONE), versions={'bqa': 'v1.0.0'})
        self.put(catalog(card(ONE), card(TWO), versions={'bqa': 'v1.1.0'}))

    def put(self, data):
        (self.root / 'data').mkdir(exist_ok=True)
        (self.root / history.CATALOG).write_text(json.dumps(data), encoding='utf-8')
        self.working = data

    def write(self, branch=(), main=(), has_main=True, shallow=False):
        """Write the list on a branch with these commits that left main, whose commits come after it."""
        commits = {f'{line}{number}': data for line, rows in (('branch', branch), ('main', main)) for number, data in enumerate(rows)}

        def git(root, command, *words):
            if command == 'merge-base':
                if not has_main:
                    raise ValueError('no origin/main')
                return b'fork\n'
            if command == 'rev-parse':
                return b'true\n' if shallow else b'false\n'
            if command == 'rev-list':
                self.assertIn('--first-parent', words)
                return '\n'.join(name for name in commits if words[1] == 'HEAD' or name.startswith('main')).encode()
            return json.dumps(commits[words[0].removesuffix(':' + history.CATALOG)]).encode()

        with patch.object(history, '_git', git):
            history.write(self.root)
        return self.list.read_bytes()

    def test_committing_and_merging_the_update_changes_nothing(self):
        before = self.write(main=[self.published])
        self.assertEqual(before.count(b'"total"'), 1)
        half = catalog(card(ONE), card(TWO), versions={'bqa': 'v1.0.0'})
        self.assertEqual(self.write(branch=[self.working, half], main=[self.published]), before)
        self.assertEqual(self.write(main=[self.working, self.published]), before)

    def test_without_origin_main_every_commit_counts(self):
        half = catalog(card(ONE), card(TWO), versions={'bqa': 'v1.0.0'})
        self.assertEqual(self.write(branch=[self.working, half], main=[self.published], has_main=False).count(b'"total"'), 2)

    def test_the_file_is_a_module_with_unix_line_ends(self):
        text = self.write(main=[self.published])
        self.assertNotIn(b'\r', text)
        self.assertTrue(text.startswith(b'// Generated by scripts/release_history.py'))
        self.assertEqual(json.loads(text.partition(b'export const releases = ')[2].rstrip(b';\n')), history.changes([self.working, self.published]))

    def test_it_says_which_commit_it_counted_from(self):
        def said(newer, fork=b'495473f5238a5f7f10ed252d177f637861a921e5\n'):
            def git(root, command, *words):
                if command == 'merge-base' and not fork:
                    raise ValueError('no origin/main')
                return fork if command == 'merge-base' else newer
            with patch.object(history, '_git', git):
                return history.basis(self.root)
        self.assertEqual(said(b''), '갱신 이력을 main의 커밋 495473f부터 셌습니다.')
        self.assertIn('새로운 main의 커밋 9da5e25', said(b'9da5e25\n'))
        self.assertIn('git fetch origin', said(b'9da5e25\n'))
        self.assertIn('origin/main을 찾지 못해', said(b'', fork=None))

    def test_without_history_the_old_list_stays(self):
        self.list.write_text('as it was', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.write()
        with self.assertRaisesRegex(ValueError, '--unshallow'):
            self.write(main=[self.published], shallow=True)  # its one commit would make a list of one row
        with self.assertRaisesRegex(ValueError, 'git rev-parse: '):
            history.write(self.root)  # asks the real git about a folder without a repository
        self.assertEqual(self.list.read_text(encoding='utf-8'), 'as it was')


if __name__ == '__main__':
    unittest.main()
