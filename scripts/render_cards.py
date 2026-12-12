"""Produce and audit only the numbered, procedural editions of Reference Atlas."""
from pathlib import Path
import argparse
import hashlib
import json
import io

from PIL import Image, __version__ as PIL_VERSION
from cover_scenes import EDITIONS, sculpture

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.private-artwork'
ART = ROOT / 'docs/card-artwork-unique-prompts.json'
CAT = ROOT / 'data/catalog.json'
INDEX = ROOT / 'src/screens/artwork-index.mjs'
QUALITY = 92


def digest(data):
    return hashlib.sha256(data).hexdigest()


def render(index):
    source, label, concept, *_ = EDITIONS[index]
    image = sculpture(index).render()
    raw = digest(image.tobytes())
    output = io.BytesIO()
    image.resize((960, 640), Image.Resampling.LANCZOS).save(
        output, 'WEBP', quality=QUALITY, method=5)
    data = output.getvalue()
    record = dict(index=index, sourceId=source, label=label, factualConcept=concept,
                  prompt='Studio direction for the procedural sculpture. ' + concept,
                  dimensions=[960, 640], bytes=len(data), sha256=digest(data),
                  delivery=dict(sourceSha256=raw, sourceDimensions=list(image.size),
                                operation='Render procedural 3D scene, hash row-major RGB pixels, Lanczos downsample, encode WebP',
                                tool=f'Atlas studio / Pillow {PIL_VERSION}', quality=QUALITY,
                                compressionLevel=5,
                                commandTemplate=f'python scripts/render_cards.py {index}'))
    WORK.mkdir(exist_ok=True)
    (WORK / f'{index}.webp').write_bytes(data)
    (WORK / f'{index}.json').write_text(json.dumps(record), encoding='utf-8')
    print(f'#{index} {label} ({len(data):,} B)', flush=True)


def citations(source):
    return [row['url'] for use in source['uses'] for row in use['evidence']]


def apply_renders(indices):
    """Apply reviewed previews. Keep original commission evidence across citation repins."""
    manifest = json.loads(ART.read_bytes())
    catalog = json.loads(CAT.read_bytes())
    sources = {source['id']: source for source in catalog['sources']}
    existing = {record['index']: record for record in manifest['assets']}
    code = INDEX.read_text(encoding='utf-8').rstrip()
    if not code.endswith('});'):
        raise ValueError('Unrecognized artwork index')
    updates = {}
    for i in indices:
        key, label, concept, *_ = EDITIONS[i]
        source = sources[key]
        record = json.loads((WORK / f'{i}.json').read_bytes())
        image = (WORK / f'{i}.webp').read_bytes()
        if ((record['index'], record['sourceId'], record['label'], record['factualConcept'])
                != (i, key, label, concept) or record['sha256'] != digest(image)):
            raise ValueError(f'Preview #{i} does not match its source and art direction')
        old = existing.get(i)
        if old and (old['sourceId'], old['label']) != (key, label):
            raise ValueError(f'Different identity or label for #{i}')
        slug = label.lower().replace(' ', '-')
        name = f'card-{i}-{slug}' if i != 414 else 'card-414-record-layer'
        filename = f'media/cards/{name}.webp'
        if old and old['output'] != filename:
            raise ValueError(f'Unexpected output for #{i}')
        urls = citations(source)
        record.update(output=filename, kind=source['kind'], title=source['title'],
                      generationMode='procedural 3D', generationReferenceUrls=[source['url']],
                      generationEvidenceUrls=urls, currentEvidenceUrls=urls, evidenceUrls=urls)
        if old and old.get('generationMode') == 'procedural 3D' and old['sha256'] == record['sha256']:
            for field in ('generationReferenceUrls', 'generationEvidenceUrls'):
                record[field] = old[field]
        if not old:
            if (ROOT / filename).exists() or json.dumps(key)+':' in code:
                raise ValueError(f'Art already exists for {key} or {filename}')
            row = (f'  {json.dumps(key)}: Object.freeze({{key: "{name}", '
                   f'src: new URL("../../{filename}", import.meta.url).href, '
                   f'label: "{label}", word: "{label}"}}),\n')
            code = code[:-3] + row + '});'
        existing[i] = record
        updates[ROOT / filename] = image

    assets = [existing[i] for i in sorted(existing)]
    for field in ('sourceId', 'output', 'label', 'sha256', 'prompt', 'factualConcept'):
        if len({record[field] for record in assets}) != len(assets):
            raise ValueError(f'Duplicate artwork {field}')
    manifest.update(assets=assets, count=len(assets), updatedAt=catalog['updatedAt'])
    for path, image in updates.items():
        path.write_bytes(image)
    ART.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
    INDEX.write_text(code+'\n', encoding='utf-8', newline='\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('indices', nargs='*', type=int, help='edition numbers, default all')
    parser.add_argument('--apply', action='store_true',
                        help='apply previously rendered previews instead of rendering')
    args = parser.parse_args()
    indices = args.indices or sorted(EDITIONS)
    if set(indices) - EDITIONS.keys() or len(set(indices)) != len(indices):
        parser.error('Supply unique indices from cover_scenes.EDITIONS')
    if args.apply:
        apply_renders(indices)
    else:
        for i in indices:
            render(i)


if __name__ == '__main__':
    main()
