"""The look at the published site after a deployment, against a small site kept in memory."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import check_site
from reference_identity import source_slug

BUILD = '0123456789abcdef'
SOURCES = [{'id': 'arxiv:2502.12110', 'title': 'A "quoted" <title> & more'}, {'id': 'github:owner/tool', 'title': "owner's tool"}]


class Clock:
    def __init__(self):
        self.now = 0

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


def site():
    """{path: body} of a small, sound deployment."""
    pages = {f"s/{source_slug(source['id'])}/": '<h1>' + source['title'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#39;') + '</h1>'
             for source in SOURCES}
    files = {'index.html': '<html>', 'version.json': json.dumps({'buildId': BUILD}), 'assets/src/app.aa.mjs': 'export {}', 'data/catalog.json': json.dumps({'sources': SOURCES}),
             **{f'assets/media/{number:03}.webp': f'picture {number}' for number in range(100)}}
    manifest = {'buildId': BUILD, 'files': {name: {'sha256': hashlib.sha256(text.encode()).hexdigest()} for name, text in files.items()}}
    return {name: text.encode() for name, text in {**files, **pages, 'deployment-manifest.json': json.dumps(manifest)}.items()}


def run(files, *options, clock=None, seen=None):
    def look(path):
        if seen is not None:
            seen.append(path)
        body = files(path) if callable(files) else files.get(path)
        return (404, b'') if body is None else (200, body)

    output = io.StringIO()
    with redirect_stdout(output):
        code = check_site.main(['--build', BUILD, *options], look=look, clock=clock or Clock())
    return code, output.getvalue()


class CheckSite(unittest.TestCase):
    def test_a_whole_site_passes_and_only_some_pictures_are_fetched(self):
        seen = []
        code, said = run(site(), seen=seen)
        self.assertEqual((code, said), (0, f'The site shows build {BUILD}, whole.\n'))
        pictures = {name for name in seen if name.endswith('.webp')}
        self.assertTrue(10 <= len(pictures) <= check_site.SAMPLE, len(pictures))
        for name in ('index.html', 'assets/src/app.aa.mjs', 'data/catalog.json', *(name for name in site() if name.startswith('s/'))):
            self.assertIn(name, seen)

    def test_each_kind_of_damage_is_named(self):
        page = f"s/{source_slug(SOURCES[0]['id'])}/"
        for name, body, said in (('assets/src/app.aa.mjs', None, 'app.aa.mjs: 404'), ('assets/src/app.aa.mjs', b'old', 'app.aa.mjs: differs from the build'),
                                 ('index.html', b'old', 'index.html: differs from the build'), ('assets/media/000.webp', b'', '000.webp: differs from the build'),
                                 (page, None, f'{page}: 404'), (page, b'<h1>Not Found</h1>', f'{page}: does not name its source'),
                                 ('deployment-manifest.json', None, 'deployment-manifest.json: 404'),
                                 ('deployment-manifest.json', b'{"buildId": "old", "files": {}}', 'belongs to build old'),
                                 ('assets/no-such-file.mjs', b'<html>', 'a missing file does not answer 404')):
            with self.subTest(name=name, body=body):
                files = site()
                if body is None:
                    del files[name]
                else:
                    files[name] = body
                code, output = run(files)
                self.assertEqual(code, 1)
                self.assertIn(said, output)

    def test_it_waits_for_the_new_build_but_not_for_ever(self):
        files, clock = site(), Clock()
        late = lambda path: b'{"buildId":"old"}' if path == 'version.json' and clock.now < 60 else files.get(path)
        self.assertEqual(run(late, clock=clock)[0], 0)
        self.assertEqual(clock.now, 60)
        clock = Clock()
        code, output = run({**files, 'version.json': b'{"buildId":"old"}'}, '--wait', '30', clock=clock)
        self.assertEqual((code, clock.now), (1, 30))
        self.assertIn('does not show build', output)


if __name__ == '__main__':
    unittest.main()
