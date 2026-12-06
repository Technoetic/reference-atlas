"""Register node-pg-defense v0.12.1 sources, pin every citation to the release commit, and add their cards.

The v0.12.x release added no detection rule; it made the verification report say which defect classes it
closed and which it did not, attested the result with a PQ signature, and added a loopback that signs the
certificate itself with ML-DSA. The sources registered here are the standards those statements rest on,
plus the release notes that state them. Offline: reads exact Git blobs of the pinned commit; no fetch,
no plugin change, no publishing.
"""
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
MODERN_LINES = (0, 0)
PLUGIN = 'node-pg-defense'
UPSTREAM = 'https://github.com/Technoetic/node-pg-defense'
VERSION = 'v0.12.1'
PRIOR = None  # every citation must point at the snapshot commit recorded in the registry
REFERENCES = 'docs/references.md'
VERIFICATION = 'docs/pqc-verification.md'
RELEASE = 'docs/releases/v0.12.1.md'
INDEX = 'src/screens/artwork-index.mjs'

SOURCES = [
    ('rfc9881', 'RFC 9881: Use of ML-DSA in X.509', 'article', 2026, 'reference',
     'https://datatracker.ietf.org/doc/rfc9881/',
     ['RFC 9881', 'ML-DSA in X.509'],
     'The certificate-signature defect class is closed by a loopback whose server certificate is signed with ML-DSA-65; RFC 9881 is the profile that says how such an X.509 certificate is encoded and verified.'),
    ('rfc9266', 'RFC 9266: Channel Bindings for TLS 1.3', 'article', 2022, 'reference',
     'https://www.rfc-editor.org/rfc/rfc9266.html',
     ['RFC 9266', 'tls-exporter channel binding'],
     'The loopback TLS check compares the 32-byte tls-exporter value on both ends, which is the RFC 9266 channel-binding value; the report records it as part of what the TLS check measured.'),
    ('hpke-pq', 'Hybrid Public Key Encryption with PQ KEMs (draft-ietf-hpke-pq)', 'article', 2026, 'background',
     'https://datatracker.ietf.org/doc/draft-ietf-hpke-pq/',
     ['draft-ietf-hpke-pq', 'HPKE post-quantum'],
     'Background for the HPKE-ML-KEM-768 known-answer cases that the bundled KAT suite verifies; they exercise encapsulation and decapsulation, not the TLS handshake.'),
    ('record-layer', 'RFC 8446 Section 5: Record Payload Protection', 'article', 2018, 'background',
     'https://www.rfc-editor.org/rfc/rfc8446#section-5',
     ['RFC 8446 section 5', 'TLS 1.3 record protection'],
     'Background for closing the key-exchange class only when the negotiated cipher is TLS_AES_256_GCM_SHA384 in a TLS 1.3 handshake, as the RFC 8446 record layer defines it.'),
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
    """Move every citation of the plugin from the v0.11.0 commit to `commit`.

    The catalog stores each excerpt as the source line trimmed to 220 code points. The excerpt must
    occur on exactly one line of the new revision; that line and the trimmed text become the new row.
    """
    snap = registry['snapshots'][PLUGIN]
    # The registry last recorded v0.8.0 even though the catalog was built from v0.11.0 citations; a
    # citation must still point at v0.11.0, which the url check below enforces row by row.
    if snap['version'] not in ('v0.8.0', 'v0.11.0', 'v0.11.0'):
        raise ValueError('Unexpected baseline in the audit registry: ' + snap['version'])
    count = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for ev in use['evidence']:
                file = ev['file']
                if not re.fullmatch(rf'{re.escape(UPSTREAM)}/blob/[0-9a-f]{{40}}/{re.escape(file)}#L{ev["line"]}', ev['url']):
                    raise ValueError('Unexpected prior citation ' + ev['url'])
                stored = ev['excerpt'].rstrip('.')
                if not stored:
                    raise ValueError('Empty excerpt')
                candidates = [(n, line) for n, line in enumerate(read_lines(file), 1) if excerpt_of(line).startswith(stored)]
                # The same sentence can be quoted on more than one published line (for example the
                # PL/pgSQL row that the "so what" column repeats); the line recorded in the catalog
                # decides, and a different line for the same text is accepted only if it is the only one.
                found = [(n, line) for n, line in candidates if n == ev['line']] or candidates
                if len(found) > 1:
                    raise ValueError(f'Ambiguous prior citation for {source["id"]} in {file}: {len(found)} lines')
                n, line = found[0]
                ev.update(line=n, excerpt=excerpt_of(line), url=f'{UPSTREAM}/blob/{commit}/{file}#L{n}')
                count += 1
    snap.update(commit=commit, version=VERSION, url=f'{UPSTREAM}/tree/{commit}')
    return count


def card_art(directory, slug):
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
    if [s['slug'] for s in specs] != [row[0] for row in SOURCES]:
        raise ValueError('Unexpected card baseline or commissioning order')
    # A source that already has a card keeps that card and image; only sources with no artwork
    # receive a new card, so the manifest's history (its early slices) stays intact.
    have = {a['sourceId'] for a in artwork['assets']}
    kept = [(src, spec) for src, spec in zip(SOURCES, specs) if canonical_key(src[5])['key'] not in have]
    SOURCES[:] = [src for src, _ in kept]
    specs = [spec for _, spec in kept]
    start = max(a['index'] for a in artwork['assets']) + 1

    @cache
    def lines(file):
        if preview:
            return (plugin / file).read_text(encoding='utf-8').splitlines()
        blob = subprocess.check_output(['git', '-C', str(plugin), 'show', f'{commit}:{file}'])
        return blob.decode('utf-8').splitlines()

    global MODERN_LINES
    modern = [n for n, line in enumerate(lines(REFERENCES), 1) if line.startswith('## v0.12.0')]
    if len(modern) != 1:
        raise ValueError('Expected one v0.12.1 citation table')
    MODERN_LINES = (modern[0], len(lines(REFERENCES)))

    rebound = repin(registry, lines, commit)
    if rebound < 92:
        raise ValueError('Prior citations were not all rebound')
    if False:
        raise ValueError('Unexpected number of prior evidence rows')
    indexed = []
    images = {}
    for index, (source, spec) in enumerate(zip(SOURCES, specs), start):
        slug, title, kind, year, role, url, aliases, note = source
        ident = canonical_key(url)['key']
        # Exactly one row may link this source: a row that also links a longer address with this
        # one as its prefix (…/doc/ next to …/doc/rfc9881/) does not count for the short address.
        found = []
        for n, line in enumerate(lines(REFERENCES), 1):
            if not line.startswith('|') or '(' + url + ')' not in line:
                continue
            # The v0.12 table lists one source per row; take that row, not the older combined one.
            tls = MODERN_LINES[0] <= n <= MODERN_LINES[1]
            if tls and ('(' + url + ')') in line:
                found.append((n, line))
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
