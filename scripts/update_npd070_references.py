"""Register Node PG Defense v0.7.0 sources and verify their tag-bound evidence and individual artwork."""
import argparse
from datetime import datetime, timezone
from functools import cache
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from build_catalog import build, merge_sources
from reference_identity import canonical_key, validate_catalog
from update_av048_references import excerpt_of
from update_av0521_references import ARTWORK, REGISTRY, encode, write_files

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'node-pg-defense'
UPSTREAM = 'https://github.com/Technoetic/node-pg-defense'
VERSION = 'v0.7.0'
PRIOR = 'f739ceacc2a2173889f2c48ce332bf7222d1de44'
REFERENCES = 'docs/references.md'
INDEX = 'src/screens/artwork-index.mjs'

# Order corresponds to commissioned cards 357–362. Both papers provide background.
SOURCES = [
    ('qapla', 'Qapla: Policy compliance for database-backed systems', 'paper', 2017, 'background',
     'https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/mehta',
     ['Qapla', 'Mehta et al., USENIX Security 2017'],
     'Fine-grained database policy research provides background for specifying tenant-level expected results before the pooled PostgreSQL tests.'),
    ('reps', 'Precise Interprocedural Dataflow Analysis via Graph Reachability', 'paper', 1995, 'background',
     'https://doi.org/10.1145/199448.199462',
     ['Reps, Horwitz and Sagiv', 'POPL 1995 graph reachability'],
     'Interprocedural dataflow research provides background for the fixed development examples that distinguish SQL and binding arguments across a single local wrapper.'),
    ('pgtap', 'pgTAP', 'project', None, 'reference', 'https://github.com/theory/pgtap',
     ['theory/pgtap', 'PostgreSQL Test Anything Protocol'],
     'The PostgreSQL integration fixture uses pgTAP assertions for synthetic tenant isolation after reusing a pooled connection.'),
    ('osv', 'OSV-Scanner', 'project', None, 'reference', 'https://github.com/google/osv-scanner',
     ['google/osv-scanner', 'Open Source Vulnerabilities Scanner'],
     'The optional dependency evidence check uses lockfile scan results and completion status to distinguish advisories, empty results and incomplete scans.'),
    ('tsestree', 'typescript-eslint (typescript-estree)', 'project', None, 'reference',
     'https://github.com/typescript-eslint/typescript-eslint', ['typescript-eslint', '@typescript-eslint/typescript-estree'],
     'The development-only comparison parser checks equivalent synthetic JavaScript and TypeScript trees before measuring the production scanner on both sources.'),
    ('libpq', 'PostgreSQL Security Information — CVE-2026-6477', 'article', 2026, 'reference',
     'https://www.postgresql.org/support/security/CVE-2026-6477/', ['CVE-2026-6477', 'PostgreSQL libpq advisory CVE-2026-6477'],
     'The vendor advisory grounds the optional native-client evidence check in the linked libpq package, relevant large-object API use and distribution patch evidence.'),
]


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], encoding='utf-8').strip()


def tag_commit(repo):
    tag = 'refs/tags/' + VERSION
    local = git(repo, 'rev-parse', '--verify', tag + '^{commit}')
    refs = dict(line.split()[::-1] for line in git(repo, 'ls-remote', UPSTREAM + '.git', tag, tag + '^{}').splitlines())
    if not re.fullmatch('[0-9a-f]{40}', local) or local != refs.get(tag + '^{}', refs.get(tag)):
        raise ValueError('The local tag must resolve to the published release commit')
    return local


def repin(registry, read_lines, commit):
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != ('v0.5.0', PRIOR):
        raise ValueError('Expected the v0.5.0 baseline in the audit registry')
    count = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for ev in use['evidence']:
                file = ev['file']
                if ev['url'] != f"{UPSTREAM}/blob/{PRIOR}/{file}#L{ev['line']}":
                    raise ValueError('Unexpected prior citation')
                lines = read_lines(file)
                found = [(n, line) for n, line in enumerate(lines, 1) if excerpt_of(line) == ev['excerpt']]
                if not found:
                    # v0.6 expanded the upstream node-postgres description. Its original
                    # Markdown link still identifies exactly one row in the new document.
                    link = '(' + source['url'] + ')'
                    found = [(n, line) for n, line in enumerate(lines, 1) if link in line and link in ev['excerpt']]
                if len(found) != 1:
                    raise ValueError(f'Ambiguous prior citation for {source["id"]} in {file}')
                n, line = found[0]
                ev.update(line=n, excerpt=excerpt_of(line), url=f'{UPSTREAM}/blob/{commit}/{file}#L{n}')
                count += 1
    snap.update(commit=commit, version=VERSION, url=f'{UPSTREAM}/tree/{commit}')
    return count


def card_art(directory, slug):
    # Pillow is only used by release curators verifying commissioned artwork.
    import PIL
    from PIL import Image, ImageOps
    original = (directory / (slug + '.png')).read_bytes()
    delivered = (directory / (slug + '.webp')).read_bytes()
    with Image.open(BytesIO(original)) as image:
        if image.format != 'PNG' or image.width * 2 != image.height * 3:
            raise ValueError('Expected a 3:2 PNG source for ' + slug)
        size = list(image.size)
        output = BytesIO()
        ImageOps.fit(image.convert('RGB'), (960, 640), method=Image.Resampling.LANCZOS).save(
            output, 'WEBP', quality=90, method=6)
    if output.getvalue() != delivered:
        raise ValueError('WebP does not match the commissioned PNG and declared settings for ' + slug)
    digest = hashlib.sha256(original).hexdigest()
    return delivered, dict(
        sourceSha256=digest, sourceDimensions=size,
        operation='Full-frame Lanczos resize and WebP encoding only',
        tool='Pillow ' + PIL.__version__, quality=90, compressionLevel=6,
        commandTemplate="ImageOps.fit(image.convert('RGB'), (960, 640), method=Image.Resampling.LANCZOS).save(output, 'WEBP', quality=90, method=6)",
    )


def update(root, plugin, art_dir, preview):
    commit = git(plugin, 'rev-parse', 'HEAD') if preview else tag_commit(plugin)
    registry = json.loads((root / REGISTRY).read_bytes())
    artwork = json.loads((root / ARTWORK).read_bytes())
    specs = json.loads((art_dir / 'specs.json').read_bytes())
    if artwork['count'] != 356 or [s['slug'] for s in specs] != [row[0] for row in SOURCES]:
        raise ValueError('Unexpected card baseline or commissioning order')

    @cache
    def lines(file):
        if preview:
            return (plugin / file).read_text(encoding='utf-8').splitlines()
        # A leading blank line is part of a GitHub line-number citation.
        blob = subprocess.check_output(['git', '-C', str(plugin), 'show', f'{commit}:{file}'])
        return blob.decode('utf-8').splitlines()

    rebound = repin(registry, lines, commit)
    if rebound != 83:
        raise ValueError('Unexpected number of prior evidence rows')
    indexed = []
    images = {}
    for index, (source, spec) in enumerate(zip(SOURCES, specs), 357):
        slug, title, kind, year, role, url, aliases, note = source
        ident = canonical_key(url)['key']
        found = [(n, line) for n, line in enumerate(lines(REFERENCES), 1) if '(' + url + ')' in line]
        if len(found) != 1:
            raise ValueError('Expected one published reference line for ' + url)
        n, line = found[0]
        evidence_url = f'{UPSTREAM}/blob/{commit}/{REFERENCES}#L{n}'
        ev = dict(file=REFERENCES, line=n, url=evidence_url, excerpt=excerpt_of(line))
        registry['sources'].append(dict(id=ident, title=title, kind=kind, url=url, year=year, keys=[ident],
                                        aliases=aliases, tags=['보안·안전', '검증'], note=note,
                                        uses=[dict(plugin=PLUGIN, role=role, evidence=[ev])]))
        key = f'card-{index}-{slug}'
        out = f'media/cards/{key}.webp'
        image, delivery = card_art(art_dir, slug)
        images[out] = image
        label = spec['label']
        record = dict(index=index, sourceId=ident, title=title, kind=kind, label=label, factualConcept=note,
                      prompt=spec['prompt'], output=out, sha256=hashlib.sha256(image).hexdigest(),
                      bytes=len(image), dimensions=[960, 640], generationReferenceUrls=[url],
                      generationEvidenceUrls=[evidence_url], delivery=delivery)
        artwork['assets'].append(record)
        q = json.dumps
        indexed.append(f'  {q(ident)}: Object.freeze({{key: {q(key)}, src: new URL({q("../../"+out)}, import.meta.url).href, label: {q(label)}, word: {q(label)}}}),')
    audited = merge_sources(registry['sources'])
    validate_catalog(dict(schemaVersion=1, snapshots=registry['snapshots'], sources=audited))
    if len(audited) != 362:
        raise ValueError('Duplicate or missing canonical source')
    citations = {s['id']: [e['url'] for use in s['uses'] for e in use['evidence']] for s in audited}
    for card in artwork['assets']:
        urls = citations[card['sourceId']]
        card.update(evidenceUrls=urls, currentEvidenceUrls=urls)
    artwork['count'] = len(artwork['assets'])
    body = (root / INDEX).read_text('utf8')
    if not body.endswith('});\n'):
        raise ValueError('Unexpected artwork index ending')
    body = body[:-4] + '\n'.join(indexed) + '\n});\n'
    registry['updatedAt'] = datetime.now(timezone.utc).isoformat()
    # Stage complete exports, including excluded sources, before touching the live registry.
    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp)
        (staging / 'data').mkdir()
        (staging / REGISTRY).write_bytes(encode(registry))
        shutil.copyfile(root / 'data/excluded-sources.json', staging / 'data/excluded-sources.json')
        catalog = build(staging)
        outputs = {root / name: (staging / name).read_bytes()
                   for name in (REGISTRY, 'data/catalog.csv', 'data/catalog.json')}
    outputs.update({root / ARTWORK: encode(artwork), root / INDEX: body.encode('utf-8')})
    created = []
    try:
        for dest, image in images.items():
            path = root / dest
            if path.exists():
                if path.read_bytes() != image:
                    raise ValueError('Existing card differs from commission: ' + dest)
                continue
            with path.open('xb') as stream:
                created.append(path)
                stream.write(image)
        write_files(outputs)
    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return dict(mode='disposable-preview' if preview else 'release', commit=commit, rebound=rebound,
                added=len(SOURCES), counts=catalog['counts'], pluginCounts=catalog['countsByPlugin'][PLUGIN])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--plugin', required=True, type=Path)
    ap.add_argument('--artwork', required=True, type=Path)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--preview', action='store_true', help='stage working-tree evidence and run tests in a temporary copy')
    mode.add_argument('--apply', action='store_true', help='write pinned evidence after verifying the public release tag')
    args = ap.parse_args()
    if args.preview:
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / 'atlas'
            shutil.copytree(ROOT, stage, ignore=shutil.ignore_patterns('.git', 'dist', '.build-temp', '__pycache__', 'node_modules'))
            result = update(stage, args.plugin, args.artwork, True)
            for cmd in (['node', '--test'], [sys.executable, '-X', 'utf8', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py'], ['node', 'scripts/build.mjs']):
                subprocess.run(cmd, cwd=stage, check=True)
    else:
        result = update(ROOT, args.plugin, args.artwork, False)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
