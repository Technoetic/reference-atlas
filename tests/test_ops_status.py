"""The note about newer releases that the pages build picks up when it is there."""
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import release_status

PINS = {'agentic-vault': 'v1.9.0', 'epcis': 'v0.2.0', 'bqa': 'v2.0.0'}


class ReleaseStatus(unittest.TestCase):
    def call(self, releases):
        """(exit code, what was written or None, what was printed). A release may be an exception."""
        def latest(plugin):
            if isinstance(releases[plugin], Exception):
                raise releases[plugin]
            return {'version': releases[plugin], 'commit': 'a' * 40}

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'data').mkdir()
            catalog = {'snapshots': {plugin: {'version': version} for plugin, version in PINS.items()}}
            (root / 'data/catalog.json').write_text(json.dumps(catalog), encoding='utf-8')
            with patch.object(release_status, 'latest', latest), redirect_stdout(io.StringIO()) as output:
                code = release_status.main(['--out', str(root / 'status.json')], root=root)
            written = root / 'status.json'
            return code, json.loads(written.read_text(encoding='utf-8')) if written.exists() else None, output.getvalue()

    def test_one_row_per_repository(self):
        code, status, _ = self.call({'agentic-vault': 'v1.10.0', 'epcis': 'v0.2.0', 'bqa': 'v1.9.9'})
        self.assertEqual((code, set(status)), (0, {'checkedAt', 'repositories'}))
        self.assertEqual(status['repositories'], {
            'agentic-vault': {'pinned': 'v1.9.0', 'latest': 'v1.10.0', 'behind': True},
            'epcis': {'pinned': 'v0.2.0', 'latest': 'v0.2.0', 'behind': False},
            'bqa': {'pinned': 'v2.0.0', 'latest': 'v1.9.9', 'behind': False},
        })
        checked = datetime.fromisoformat(status['checkedAt'])
        self.assertEqual((checked.utcoffset(), checked.microsecond), (timedelta(0), 0))
        self.assertLess(abs(datetime.now(timezone.utc) - checked), timedelta(minutes=1))

    def test_a_silent_repository_is_left_out(self):
        code, status, printed = self.call({'agentic-vault': 'v1.9.0', 'epcis': HTTPError('https://api.github.com/SECRET', 403, 'SECRET', {}, None), 'bqa': None})
        self.assertEqual((code, list(status['repositories'])), (0, ['agentic-vault']))
        self.assertIn('epcis: HTTPError', printed)
        self.assertNotIn('SECRET', printed)

    def test_no_answer_writes_no_file(self):
        code, status, _ = self.call(dict.fromkeys(PINS, OSError('no')))
        self.assertEqual((code, status), (1, None))


if __name__ == '__main__':
    unittest.main()
