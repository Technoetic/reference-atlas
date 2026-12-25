"""The pictures of the cards: what the check notices, and how a cover is added, redrawn or refused."""
from contextlib import redirect_stdout
import importlib
from importlib.util import find_spec
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import render_cards

DRAWING_PACKAGES = ('PIL', 'numpy', 'numba', 'scipy')


def webp(mark, width=960, height=640):
    """The start of a lossy WebP and some filling; the check reads no further."""
    body = b'\x30\x01\x00\x9d\x01\x2a' + width.to_bytes(2, 'little') + height.to_bytes(2, 'little') + mark.encode()
    return b'RIFF' + (len(body) + 12).to_bytes(4, 'little') + b'WEBPVP8 ' + len(body).to_bytes(4, 'little') + body


class Atlas:
    """A small repository: records A and B have a card, C has none, and all three have a cover."""

    def __init__(self, case):
        folder = tempfile.TemporaryDirectory()
        case.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ('docs', 'data', 'media/cards', 'src/screens'):
            (self.root / name).mkdir(parents=True)
        self.records('url:https://a.example', 'github:owner/b', 'name:c')
        self.cards('url:https://a.example', 'github:owner/b')
        self.write('docs/artwork.json', json.dumps({'about': '그림 목록입니다.', 'covers': [
            self.cover(1, 'url:https://a.example', 'ALPHA GATE', 'card-001', made='image-model', prompt='A gate.'),
            self.cover(5, 'github:owner/b', 'BETA RAIL', 'card-5-beta-rail'),
            self.cover(9, 'name:c', 'GAMMA BOWL', 'card-9-gamma-bowl'),
        ]}))
        render_cards.write_index(self.root)

    def cover(self, number, source, caption, name, made='procedural', **more):
        data = webp(caption)
        self.write(f'media/cards/{name}.webp', data)
        return {'number': number, 'source': source, 'caption': caption, 'file': f'media/cards/{name}.webp',
                'sha256': render_cards.sha256(data), 'made': made, 'idea': f'What {caption} shows.', **more}

    def write(self, name, content):
        (self.root / name).write_bytes(content if isinstance(content, bytes) else content.encode())

    def records(self, *ids):
        self.write('data/registry.source.json', json.dumps({'sources': [{'id': key} for key in ids]}))

    def cards(self, *ids):
        self.write('data/catalog.json', json.dumps({'sources': [{'id': key} for key in ids]}))

    def covers(self):
        return json.loads((self.root / 'docs/artwork.json').read_text(encoding='utf-8'))['covers']

    def change(self, number, /, **fields):
        """Edit one row by hand and write the index again, so that only the edit itself is wrong."""
        covers = [{**cover, **fields} if cover['number'] == number else cover for cover in self.covers()]
        self.write('docs/artwork.json', json.dumps({'about': '', 'covers': covers}))
        if not any(render_cards.malformed(cover) for cover in covers):
            render_cards.write_index(self.root)

    def repaint(self, number, data):
        """Put another file in place of a picture and record it properly."""
        self.write(next(cover['file'] for cover in self.covers() if cover['number'] == number), data)
        self.change(number, sha256=render_cards.sha256(data))

    def index(self):
        return (self.root / 'src/screens/artwork-index.mjs').read_text(encoding='utf-8')

    def snapshot(self):
        return {path: path.read_bytes() for path in self.root.rglob('*') if path.is_file()}

    def run(self, *arguments):
        with redirect_stdout(io.StringIO()) as output:
            code = render_cards.main([str(argument) for argument in arguments], root=self.root)
        return code, output.getvalue()

    def add(self, number, source, caption, idea, data, meanwhile=lambda: None):
        """Add a scene whose finished picture is `data`; `meanwhile` happens while it is being drawn."""
        def picture(_root, _number, scene):
            meanwhile()
            return scene

        with patch.object(render_cards, 'scenes', lambda: {number: (source, caption, idea, lambda _number: data)}), \
                patch.object(render_cards, 'picture', picture):
            return self.run('add', number)


DAMAGE = {
    'another picture under the same name': (
        lambda atlas: atlas.write('media/cards/card-001.webp', webp('OTHER')), ['#1 .*card-001.webp: .*sha256 differs']),
    'a missing file': (
        lambda atlas: (atlas.root / 'media/cards/card-001.webp').unlink(), ['#1 .*card-001.webp: the file is missing']),
    'a file that no cover names': (
        lambda atlas: atlas.write('media/cards/card-6-spare.webp', webp('SPARE')), ['card-6-spare.webp: belongs to no cover']),
    'a file name in other capitals': (
        lambda atlas: atlas.change(5, file='media/cards/Card-5-beta-rail.webp'), ['#5 .*missing', 'card-5-beta-rail.webp: belongs to no cover']),
    'two covers for one record': (
        lambda atlas: atlas.change(9, source='github:owner/b'), ['#5 and #9 share the source: github:owner/b']),
    'one file for two covers': (
        lambda atlas: atlas.change(9, file='media/cards/card-5-beta-rail.webp'),
        ['#5 and #9 share the file', '#9 .*sha256 differs', 'card-9-gamma-bowl.webp: belongs to no cover']),
    'one picture for two covers': (
        lambda atlas: atlas.repaint(9, webp('BETA RAIL')), ['#5 and #9 share the sha256']),
    'one caption for two covers': (
        lambda atlas: atlas.change(9, caption='Beta  Rail'), ['#5 and #9 share the caption: Beta  Rail']),
    'one idea for two covers': (
        lambda atlas: atlas.change(9, idea='what beta rail shows.'), ['#5 and #9 share the idea']),
    'a repeated number': (
        lambda atlas: atlas.change(9, number=5), ['artwork.json: the numbers must rise']),
    'a cover of an unknown record': (
        lambda atlas: atlas.records('url:https://a.example', 'github:owner/b'), ['#9 GAMMA BOWL: the registry has no record name:c']),
    'a card without a cover': (
        lambda atlas: atlas.cards('url:https://a.example', 'github:owner/b', 'arxiv:2601.00001'), ['no cover for arxiv:2601.00001']),
    'a card that left the catalogue': (
        lambda atlas: atlas.cards('url:https://a.example'), ['artwork-index.mjs: out of date, run: python scripts/render_cards.py index']),
    'an index edited by hand': (
        lambda atlas: atlas.write('src/screens/artwork-index.mjs', atlas.index().replace('card-001', 'card-9-gamma-bowl')), ['out of date']),
    'no index at all': (
        lambda atlas: (atlas.root / 'src/screens/artwork-index.mjs').unlink(), ['out of date']),
    'a picture of another size': (
        lambda atlas: atlas.repaint(1, webp('ALPHA', 640, 960)), ['#1 .*: the file is not a whole 960 x 640 lossy WebP']),
    'a picture that is no WebP': (
        lambda atlas: atlas.repaint(1, b'\x89PNG\r\n\x1a\n' + webp('ALPHA')[8:]), ['#1 .*not a whole']),
    'another kind of WebP': (
        lambda atlas: atlas.repaint(1, webp('ALPHA').replace(b'VP8 ', b'VP8X')), ['#1 .*not a whole']),
    'a picture that was cut off': (
        lambda atlas: atlas.repaint(1, webp('ALPHA')[:-1]), ['#1 .*not a whole']),
    'a picture of 2 MiB': (
        lambda atlas: atlas.repaint(1, webp('x' * (2 * 1024 * 1024 - 30))), ['#1 .*2 MiB or larger']),
    'a drawn cover with a prompt': (
        lambda atlas: atlas.change(5, prompt='A rail.'), ['artwork.json, cover 2: needs number, source']),
    'an empty idea': (
        lambda atlas: atlas.change(5, idea=' '), ['cover 2: needs']),
    'an unknown way of making': (
        lambda atlas: atlas.change(5, made='photo'), ['cover 2: needs']),
}


class Check(unittest.TestCase):
    def test_a_healthy_atlas_passes(self):
        self.assertEqual(Atlas(self).run('check'), (0, 'check: ok\n'))

    def test_every_kind_of_damage_is_named_and_nothing_else(self):
        for name, (damage, expected) in DAMAGE.items():
            with self.subTest(name):
                atlas = Atlas(self)
                damage(atlas)
                code, printed = atlas.run('check')
                lines = printed.splitlines()
                self.assertEqual((code, len(lines)), (1, len(expected)), lines)
                for line, pattern in zip(lines, expected):
                    self.assertRegex(line, pattern)

    def test_a_picture_just_below_the_limit_passes(self):
        atlas = Atlas(self)
        atlas.repaint(1, webp('x' * (2 * 1024 * 1024 - 31)))
        self.assertEqual(render_cards.problems(atlas.root), [])

    def test_index_and_check_work_without_the_drawing_packages(self):
        atlas = Atlas(self)
        # None makes an import fail, as on a machine that lacks the package.
        with patch.dict(sys.modules, dict.fromkeys((*DRAWING_PACKAGES, 'art_studio', 'cover_scenes', 'covers'))):
            importlib.reload(render_cards)
            self.assertEqual(atlas.run('index')[0], 0)
            self.assertEqual(atlas.run('check')[0], 0)

    def test_every_public_card_has_its_own_picture(self):
        lines = render_cards.problems(ROOT)
        if lines:
            self.fail('\n'.join([f'{len(lines)} problems', *lines]))


class Index(unittest.TestCase):
    def test_only_public_cards_are_listed_in_the_form_the_build_rewrites(self):
        self.assertEqual(Atlas(self).index().splitlines()[1:], [
            'export const artworkIndex = Object.freeze({',
            '  "url:https://a.example": Object.freeze({key: "card-001", src: new URL("../../media/cards/card-001.webp", import.meta.url).href, '
            'label: "ALPHA GATE", word: "ALPHA GATE"}),',
            '  "github:owner/b": Object.freeze({key: "card-5-beta-rail", src: new URL("../../media/cards/card-5-beta-rail.webp", import.meta.url).href, '
            'label: "BETA RAIL", word: "BETA RAIL"}),',
            '});'])


class Add(unittest.TestCase):
    def test_a_new_scene_gets_a_file_a_row_and_an_index_entry(self):
        atlas = Atlas(self)
        before = atlas.covers()
        atlas.records('url:https://a.example', 'github:owner/b', 'name:c', 'arxiv:2601.00001')
        atlas.cards('url:https://a.example', 'github:owner/b', 'arxiv:2601.00001')
        code, _ = atlas.add(7, 'arxiv:2601.00001', 'DELTA ARCH 2', 'An arch.', webp('DELTA'))
        self.assertEqual((code, render_cards.problems(atlas.root)), (0, []))
        self.assertEqual((atlas.root / 'media/cards/card-7-delta-arch-2.webp').read_bytes(), webp('DELTA'))
        self.assertEqual(atlas.covers(), [*before[:2], {
            'number': 7, 'source': 'arxiv:2601.00001', 'caption': 'DELTA ARCH 2', 'file': 'media/cards/card-7-delta-arch-2.webp',
            'sha256': render_cards.sha256(webp('DELTA')), 'made': 'procedural', 'idea': 'An arch.'}, before[2]])
        self.assertIn('"arxiv:2601.00001"', atlas.index())

    def test_a_redrawn_scene_keeps_its_file_name_while_the_caption_stays(self):
        atlas = Atlas(self)
        before = atlas.snapshot()
        self.assertEqual(atlas.add(5, 'github:owner/b', 'BETA RAIL', 'A longer rail.', webp('REDRAWN'))[0], 0)
        self.assertEqual(render_cards.problems(atlas.root), [])
        changed = {path.name for path, data in atlas.snapshot().items() if before.get(path) != data}
        self.assertEqual((changed, len(atlas.snapshot())), ({'card-5-beta-rail.webp', 'artwork.json'}, len(before)))
        self.assertEqual(atlas.covers()[1]['idea'], 'A longer rail.')

    def test_a_new_caption_moves_the_file_and_the_old_one_goes(self):
        atlas = Atlas(self)
        self.assertEqual(atlas.add(5, 'github:owner/b', 'BENT RAIL', 'A bent rail.', webp('BENT'))[0], 0)
        self.assertEqual(render_cards.problems(atlas.root), [])
        self.assertEqual({path.name for path in (atlas.root / 'media/cards').iterdir()},
                         {'card-001.webp', 'card-5-bent-rail.webp', 'card-9-gamma-bowl.webp'})
        self.assertIn('card-5-bent-rail.webp', atlas.index())

    def test_a_scene_can_take_the_place_of_an_older_picture_or_move_to_another_record(self):
        atlas = Atlas(self)
        atlas.records('url:https://a.example/new', 'github:owner/b', 'name:c')
        atlas.cards('url:https://a.example/new', 'github:owner/b')
        self.assertEqual(atlas.add(1, 'url:https://a.example/new', 'ALPHA GATE', 'A gate.', webp('DRAWN'))[0], 0)
        self.assertEqual(render_cards.problems(atlas.root), [])
        first = atlas.covers()[0]
        self.assertEqual((first['made'], first['file'], 'prompt' in first), ('procedural', 'media/cards/card-1-alpha-gate.webp', False))

    def test_nothing_is_written_when_a_rule_would_break(self):
        rail = {'number': 5, 'source': 'github:owner/b', 'caption': 'BETA RAIL', 'idea': 'A rail.', 'data': webp('NEW')}
        for name, change, expected in (
                ('unknown record', {'source': 'github:owner/unknown'}, '#5 BETA RAIL: the registry has no record github:owner/unknown'),
                ('record with another cover', {'number': 7, 'caption': 'DELTA ARCH'}, '#5 and #7 share the source: github:owner/b'),
                ('caption in use', {'caption': 'GAMMA BOWL'}, '#5 and #9 share the caption: GAMMA BOWL'),
                ('idea in use', {'idea': 'What GAMMA BOWL shows.'}, '#5 and #9 share the idea: What GAMMA BOWL shows.'),
                ('picture in use', {'data': webp('ALPHA GATE')}, '#1 and #5 share the sha256')):
            with self.subTest(name):
                atlas = Atlas(self)
                before = atlas.snapshot()
                code, printed = atlas.add(**{**rail, **change})
                self.assertEqual((code, atlas.snapshot()), (1, before))
                self.assertIn(expected, printed)

    def test_a_change_that_somebody_makes_during_the_drawing_is_kept(self):
        atlas = Atlas(self)
        code, _ = atlas.add(5, 'github:owner/b', 'BETA RAIL', 'A longer rail.', webp('REDRAWN'),
                            meanwhile=lambda: atlas.change(1, idea='Changed meanwhile.'))
        self.assertEqual((code, [cover['idea'] for cover in atlas.covers()][:2]), (0, ['Changed meanwhile.', 'A longer rail.']))

    def test_an_older_problem_elsewhere_does_not_stop_an_unrelated_cover(self):
        atlas = Atlas(self)
        atlas.records('url:https://a.example', 'github:owner/b')
        self.assertEqual(atlas.add(5, 'github:owner/b', 'BENT RAIL', 'A bent rail.', webp('BENT'))[0], 0)
        self.assertEqual(render_cards.problems(atlas.root), ['#9 GAMMA BOWL: the registry has no record name:c'])

    def test_a_number_without_a_scene_is_refused(self):
        atlas = Atlas(self)
        with patch.object(render_cards, 'scenes', dict), self.assertRaisesRegex(SystemExit, 'no scene for #7, #8'):
            atlas.run('add', 7, 8)


class Preview(unittest.TestCase):
    def test_a_preview_is_used_again_only_while_the_scene_and_the_file_are_unchanged(self):
        atlas = Atlas(self)
        drawn = []

        def render(scene):
            drawn.append(scene)
            return webp(scene)

        with patch.object(render_cards, 'fingerprint', str), patch.object(render_cards, 'render', render):
            for scene, damage in (('round', None), ('round', None), ('square', None), ('square', b'cut off')):
                if damage:
                    atlas.write('.private-artwork/5.webp', damage)
                self.assertEqual(render_cards.picture(atlas.root, 5, scene), webp(scene))
                self.assertEqual((atlas.root / '.private-artwork/5.webp').read_bytes(), webp(scene))
        self.assertEqual(drawn, ['round', 'square', 'square'])

    def test_a_preview_leaves_the_app_alone(self):
        atlas = Atlas(self)
        before = atlas.snapshot()
        scene = ('github:owner/b', 'BENT RAIL', 'A bent rail.', lambda number: 'bent')
        with patch.object(render_cards, 'scenes', lambda: {5: scene}), \
                patch.object(render_cards, 'fingerprint', str), patch.object(render_cards, 'render', webp):
            self.assertEqual(atlas.run('preview', 5)[0], 0)
        self.assertEqual({path.name for path in atlas.snapshot().keys() - before.keys()}, {'5.webp', '5.json'})
        self.assertEqual({path: data for path, data in atlas.snapshot().items() if path in before}, before)


@unittest.skipUnless(all(map(find_spec, DRAWING_PACKAGES)), 'the drawing packages are not installed')
class Drawing(unittest.TestCase):
    def scene(self, bearing=10, radius=1., material='jade', cast='lapis'):
        from art_studio import O, Studio
        scene = Studio(bearing, 20, cast)
        scene.bead(O, radius, material)
        return scene

    def test_the_fingerprint_sees_shape_material_view_and_light(self):
        same = render_cards.fingerprint(self.scene())
        self.assertEqual(render_cards.fingerprint(self.scene()), same)
        for change in ({'bearing': 11}, {'radius': 1.01}, {'material': 'coral'}, {'cast': 'jade'}):
            self.assertNotEqual(render_cards.fingerprint(self.scene(**change)), same, change)

    def test_a_drawn_scene_is_a_picture_that_the_check_accepts(self):
        data = render_cards.render(self.scene())
        self.assertEqual((render_cards.webp_size(data), data == render_cards.render(self.scene())), ((960, 640), True))

    def test_a_new_scene_wins_over_an_old_one_with_the_same_number(self):
        import cover_scenes
        import covers
        number = next(iter(cover_scenes.EDITIONS))
        redrawn = SimpleNamespace(source='url:https://a.example', label='ALPHA GATE', concept='A gate.')
        with patch.dict(covers.load(), {number: redrawn}):
            self.assertEqual(render_cards.scenes()[number], ('url:https://a.example', 'ALPHA GATE', 'A gate.', covers.sculpture))

    def test_scene_code_and_rows_say_the_same(self):
        known = render_cards.scenes()
        for cover in render_cards.read_json(ROOT / 'docs/artwork.json')['covers']:
            if cover['made'] == 'procedural':
                self.assertEqual(known[cover['number']][:3], (cover['source'], cover['caption'], cover['idea']))


if __name__ == '__main__':
    unittest.main()
