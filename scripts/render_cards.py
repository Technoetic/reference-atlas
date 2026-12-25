"""The pictures of the cards: draw them, put them into the app, check them.

docs/artwork.json has one row per picture. "procedural" pictures are drawn by the scene code in
cover_scenes.py and covers/; the older "image-model" pictures exist only as files.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ROWS = 'docs/artwork.json'
CARDS = 'media/cards'
INDEX = 'src/screens/artwork-index.mjs'
PREVIEWS = '.private-artwork'
SIZE = (960, 640)
QUALITY = 92
MAX_BYTES = 2 * 1024 * 1024
FIELDS = ('number', 'source', 'caption', 'file', 'sha256', 'made', 'idea')
UNIQUE = ('source', 'file', 'sha256', 'caption', 'idea')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_text(path, text):
    path.write_text(text, encoding='utf-8', newline='\n')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def record_ids(root, name):
    return {source['id'] for source in read_json(root / 'data' / name)['sources']}


# ---- drawing: the only part that needs Pillow and NumPy ----

def scenes():
    """{number: (source, caption, idea, function that builds the scene)}; covers/ wins over cover_scenes.py."""
    import cover_scenes
    import covers
    old = {number: (*spec[:3], cover_scenes.sculpture) for number, spec in cover_scenes.EDITIONS.items()}
    new = {number: (spec.source, spec.label, spec.concept, covers.sculpture) for number, spec in covers.load().items()}
    return old | new


def fingerprint(scene):
    """Changes with the shapes, the materials, the view or the renderer, not when scene code is only tidied."""
    import art_studio
    state = hashlib.sha256(Path(art_studio.__file__).read_bytes())
    materials = [material for _, material in scene.mesh]
    state.update(repr((SIZE, QUALITY, scene.camera.tolist(), scene.cast, materials)).encode())
    for faces, _ in scene.mesh:
        state.update(faces.tobytes())
    return state.hexdigest()


def render(scene):
    from PIL import Image
    output = io.BytesIO()
    scene.render().resize(SIZE, Image.Resampling.LANCZOS).save(output, 'WEBP', quality=QUALITY, method=5)
    return output.getvalue()


def picture(root, number, scene):
    """The finished picture of a scene. An earlier preview is used again while the scene is unchanged."""
    folder = root / PREVIEWS
    image, note = folder / f'{number}.webp', folder / f'{number}.json'
    key = fingerprint(scene)
    if image.exists() and note.exists():
        data = image.read_bytes()
        if read_json(note) == {'scene': key, 'sha256': sha256(data)}:
            return data
    data = render(scene)
    folder.mkdir(exist_ok=True)
    image.write_bytes(data)
    write_text(note, json.dumps({'scene': key, 'sha256': sha256(data)}) + '\n')
    return data


def draw(root, numbers):
    """{number: (source, caption, idea, picture)}, with a preview file for each."""
    known = scenes()
    missing = [f'#{number}' for number in numbers if number not in known]
    if missing:
        raise SystemExit(f'no scene for {", ".join(missing)}')
    drawn = {}
    for number in numbers:
        source, caption, idea, build = known[number]
        drawn[number] = source, caption, idea, picture(root, number, build(number))
        print(f'#{number} {caption}: {PREVIEWS}/{number}.webp ({len(drawn[number][3]):,} bytes)', flush=True)
    return drawn


# ---- putting covers into the app ----

def file_name(number, caption):
    return f'{CARDS}/card-{number}-{"-".join(re.findall("[a-z0-9]+", caption.lower()))}.webp'


def add(root, numbers):
    """Write file, row and index entry of each scene. When a rule would break, write nothing and say why."""
    drawn = draw(root, numbers)
    rows = read_json(root / ROWS)  # read after the slow part, so that a cover added meanwhile is kept
    old = {cover['number']: cover for cover in rows['covers']}
    new = {number: {'number': number, 'source': source, 'caption': caption, 'file': file_name(number, caption),
                    'sha256': sha256(data), 'made': 'procedural', 'idea': idea}
           for number, (source, caption, idea, data) in drawn.items()}
    records = record_ids(root, 'registry.source.json')
    known_problems = row_problems(rows['covers'], records)
    rows['covers'] = [cover for _, cover in sorted((old | new).items())]
    broken = [line for line in row_problems(rows['covers'], records) if line not in known_problems]
    if broken:
        return broken
    for number, cover in new.items():
        (root / cover['file']).write_bytes(drawn[number][3])
    write_text(root / ROWS, json.dumps(rows, ensure_ascii=False, indent=2) + '\n')
    for number in old.keys() & new.keys():
        if old[number]['file'] != new[number]['file']:
            (root / old[number]['file']).unlink(missing_ok=True)
    write_index(root)
    return []


def index_text(root):
    """The module that gives each public card its picture."""
    public = record_ids(root, 'catalog.json')
    lines = ['// Written by scripts/render_cards.py from docs/artwork.json. A card without a picture gets a text cover.',
             'export const artworkIndex = Object.freeze({']
    for cover in read_json(root / ROWS)['covers']:
        if cover['source'] in public:
            source, caption = (json.dumps(cover[field], ensure_ascii=False) for field in ('source', 'caption'))
            lines.append(f'  {source}: Object.freeze({{key: "{Path(cover["file"]).stem}", '
                         f'src: new URL("../../{cover["file"]}", import.meta.url).href, label: {caption}, word: {caption}}}),')
    return '\n'.join([*lines, '});', ''])


def write_index(root):
    write_text(root / INDEX, index_text(root))


# ---- checking ----

def malformed(cover):
    fields = {*FIELDS, 'prompt'} if cover.get('made') == 'image-model' else {*FIELDS}
    return (cover.keys() != fields or cover['made'] not in ('image-model', 'procedural')
            or not isinstance(cover['number'], int)
            or not all(isinstance(cover[field], str) and cover[field].strip() for field in fields - {'number'}))


def row_problems(covers, records):
    """What is wrong with the rows, whatever the files look like."""
    found = [f'#{cover["number"]} {cover["caption"]}: the registry has no record {cover["source"]}'
             for cover in covers if cover['source'] not in records]
    numbers = [cover['number'] for cover in covers]
    if numbers != sorted(set(numbers)):
        found.append(f'{ROWS}: the numbers must rise and none may repeat')
    for field in UNIQUE:
        first = {}
        for cover in covers:
            number = first.setdefault(' '.join(cover[field].split()).casefold(), cover['number'])
            if number != cover['number']:
                found.append(f'#{number} and #{cover["number"]} share the {field}: {cover[field]}')
    return found


def webp_size(data):
    """(width, height) of a lossy WebP, the only kind the cards use; None for anything else or a cut-off file."""
    whole = int.from_bytes(data[4:8], 'little') + 8 == len(data)
    if not whole or (data[:4], data[8:16], data[23:26]) != (b'RIFF', b'WEBPVP8 ', b'\x9d\x01\x2a'):
        return None
    return tuple(int.from_bytes(data[at:at + 2], 'little') & 0x3fff for at in (26, 28))


def picture_problems(cover, data):
    if sha256(data) != cover['sha256']:
        yield 'the file is not the recorded picture (sha256 differs)'
    if webp_size(data) != SIZE:
        yield f'the file is not a whole {SIZE[0]} x {SIZE[1]} lossy WebP'
    if len(data) >= MAX_BYTES:
        yield 'the file is 2 MiB or larger'


def file_problems(root, covers):
    files = {f'{CARDS}/{path.name}': path for path in (root / CARDS).iterdir()}
    found = []
    for cover in covers:
        path = files.get(cover['file'])
        lines = picture_problems(cover, path.read_bytes()) if path else ['the file is missing']
        found += [f'#{cover["number"]} {cover["file"]}: {line}' for line in lines]
    return found + [f'{name}: belongs to no cover' for name in sorted(files.keys() - {cover['file'] for cover in covers})]


def problems(root=ROOT):
    """Everything that is wrong with the covers, one readable line each."""
    covers = read_json(root / ROWS)['covers']
    broken = [f'{ROWS}, cover {at}: needs {", ".join(FIELDS)}, and a prompt only when an image model made it'
              for at, cover in enumerate(covers, 1) if malformed(cover)]
    if broken:
        return broken
    found = row_problems(covers, record_ids(root, 'registry.source.json')) + file_problems(root, covers)
    pictured = {cover['source'] for cover in covers}
    found += [f'no cover for {source}' for source in sorted(record_ids(root, 'catalog.json') - pictured)]
    index = root / INDEX
    if not index.exists() or index.read_text(encoding='utf-8') != index_text(root):
        found.append(f'{INDEX}: out of date, run: python scripts/render_cards.py index')
    return found


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest='command', required=True)
    for name, text in (('preview', f'draw scenes into the ignored folder {PREVIEWS}/'),
                       ('add', 'draw scenes and write their files, rows and index entries, replacing older ones')):
        commands.add_parser(name, help=text).add_argument('numbers', nargs='+', type=int)
    commands.add_parser('index', help=f'write {INDEX} from {ROWS} for the public cards')
    commands.add_parser('check', help='list everything that is wrong with the covers')
    args = parser.parse_args(argv)
    found = []
    if args.command == 'preview':
        draw(root, args.numbers)
    elif args.command == 'add':
        found = add(root, args.numbers)
    elif args.command == 'index':
        write_index(root)
    else:
        found = problems(root)
    print('\n'.join(found) or f'{args.command}: ok')
    return 1 if found else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(errors='backslashreplace')  # captions may hold signs that a Korean console lacks
    raise SystemExit(main())
