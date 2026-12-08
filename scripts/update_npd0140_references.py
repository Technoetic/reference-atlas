"""Add the node-pg-defense v0.14.0 runtime-evidence sources and repin the v0.12.1 citations."""
import argparse
from datetime import datetime, timezone
from functools import cache
import json
from pathlib import Path
import re
import subprocess

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from update_av048_references import excerpt_of
from update_av0521_references import ARTWORK, CATALOG_CSV, CATALOG_JSON, REGISTRY, built_catalog, encode, write_files
from update_sxc027_references import PREFIX as SXC_PREFIX

PLUGIN = 'node-pg-defense'
PREFIX = f'https://github.com/Technoetic/{PLUGIN}/blob/'


ROOT = Path(__file__).resolve().parents[1]
TAG = 'v0.14.0'
PRIOR_VERSION = 'v0.12.1'
PRIOR_COMMIT = '7a8cb75fd7d6b71ba40e20eeff6da2d15a8e28e5'
AV_VERSION = 'v0.68.0'
SXC_VERSION = 'v0.45.0'

RELEASE = 'docs/releases/v0.14.0.md'
VERIFY_DOC = 'docs/pqc-verification.md'

NEW_SOURCES = [
    dict(
        url='https://www.rfc-editor.org/rfc/rfc9579',
        other_urls=[],
        kind='format',
        title='RFC 9579: Passwords in PKCS #12',
        year=2024,
        aliases=['PBMAC1', 'PBKDF2 in PKCS #12', 'RFC 9579'],
        tags=['보안', '형식'],
        note=(
            'Defines PBMAC1, a MAC scheme for PKCS #12 that replaces the legacy password-based MAC, '
            'and the PBKDF2-based key derivation for password-based encryption in the same structure. '
            'Node PG Defense v0.14.0 reads a PKCS#12 PFX directly in scripts/verify-pqc.cjs '
            '(pkcs12MacFamily) and reports whether the MAC is PBMAC1 or the classic one, plus the MAC '
            'hash, MAC and salt length, iteration count, KDF and PRF, so control 48 has runtime '
            'evidence rather than a review note. The RFC 9879 PBMAC1 target that the v0.13.0 control text asks for is the same DER structure, so one reader covers both.'
        ),
        cites=[
            (RELEASE, '**PBMAC1(RFC 9579)'),
        ],
    ),
]

# The v0.12.1 rows keep their citations and gain the v0.14.0 one that exercises them at runtime.
EXISTING_UPDATES = []


def _find_single_line(read_lines, file, commit, needle, label):
    lines = read_lines(file)
    matches = [(i, line) for i, line in enumerate(lines, 1) if needle in line]
    if len(matches) != 1:
        raise ValueError(f'Expected one citation of {label} in {file}, found {len(matches)}')
    number, line = matches[0]
    excerpt = excerpt_of(line)
    if sum(excerpt_of(other) == excerpt for other in lines) != 1:
        raise ValueError(f'Ambiguous evidence excerpt for {label} in {file}')
    return dict(file=file, line=number, url=f'{PREFIX}{commit}/{file}#L{number}', excerpt=excerpt)


def _repin_keep_excerpt(registry, read_lines, commit):
    """Move each node-pg-defense citation to the commit, keeping its excerpt byte for byte."""
    remapped, moved, failures = {}, [], []
    count = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for row in use['evidence']:
                count += 1
                old_line, old_url = row['line'], row['url']
                name = f"{source['id']} / {row['file']}#L{old_line}"
                lines = read_lines(row['file'])
                hits = [i + 1 for i, text in enumerate(lines) if row['excerpt'] in text]
                line = old_line if old_line in hits else (hits[0] if len(hits) == 1 else None)
                if line is None:
                    failures.append(f'{name}: the fragment is on {len(hits)} lines')
                    continue
                if line != old_line:
                    moved.append(dict(sourceId=source['id'], file=row['file'],
                                      **{'from': old_line, 'to': line}))
                row.update(line=line, url=f"{PREFIX}{commit}/{row['file']}#L{line}")
                if old_url in remapped and remapped[old_url] != row['url']:
                    failures.append(name + ': ambiguous old citation map')
                remapped[old_url] = row['url']
    if failures:
        raise ValueError('%d node-pg-defense row(s) cannot be repinned: %s' % (
            len(failures), '; '.join(failures)))
    return remapped, count, dict(moved=moved)


def prepare(registry, artwork, commit, read_lines):
    snap = registry['snapshots'][PLUGIN]
    if registry['snapshots']['agentic-vault']['version'] != AV_VERSION:
        raise ValueError('Expected agentic-vault ' + AV_VERSION)
    if registry['snapshots']['semantic-crosscheck']['version'] != SXC_VERSION:
        raise ValueError('Expected semantic-crosscheck ' + SXC_VERSION)
    if (snap['version'], snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected published {PRIOR_VERSION} baseline ({PRIOR_COMMIT})')

    remapped, prior_rows, moved = _repin_keep_excerpt(registry, read_lines, commit)
    for asset in artwork['assets']:
        for field in ('evidenceUrls', 'currentEvidenceUrls', 'generationEvidenceUrls'):
            if field in asset:
                asset[field] = [remapped.get(u, u) if u.startswith(PREFIX) else u for u in asset[field]]

    by_id = {s['id']: s for s in registry['sources']}
    updated = {}
    for spec in EXISTING_UPDATES:
        sid = spec['id']
        source = by_id.get(sid)
        if source is None:
            raise ValueError(f'Expected existing source {sid}')
        use = next((u for u in source['uses'] if u['plugin'] == PLUGIN), None)
        if use is None:
            raise ValueError(f'Expected existing {PLUGIN} use on {sid}')
        extra = [_find_single_line(read_lines, f, commit, n, sid) for f, n in spec['cites']]
        existing = {r['url'] for r in use['evidence']}
        for row in extra:
            if row['url'] in existing:
                raise ValueError(f'Duplicate citation URL for {sid}')
        use['evidence'].extend(extra)
        append = spec['note_append']
        if append not in source['note']:
            source['note'] = source['note'].rstrip() + ' ' + append
        updated[sid] = len(extra)

    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s.get('keys', [s['id']])}
    added = {}
    for spec in NEW_SOURCES:
        keys = []
        for address in [spec['url'], *spec['other_urls']]:
            ident = canonical_key(address)
            if ident is None:
                raise ValueError(f'No canonical key for {address}')
            if ident['key'] not in keys:
                keys.append(ident['key'])
        sid = keys[0]
        if sid in existing_ids or any(k in existing_keys for k in keys):
            raise ValueError(f'Source or key already exists: {keys}')
        evidence = [_find_single_line(read_lines, f, commit, n, sid) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            keys=keys, aliases=spec['aliases'], tags=spec['tags'], note=spec['note'],
            uses=[dict(plugin=PLUGIN, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)

    snap.update(version=TAG, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    registry['updatedAt'] = datetime.now(timezone.utc).isoformat()
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(rebound=prior_rows, moved=moved, updated_existing=updated, added=added, total=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugin', type=Path)
    parser.add_argument('commit')
    parser.add_argument('--public-ref', default=f'refs/tags/{TAG}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{40}', args.commit):
        parser.error('Expected a full Git commit ID')

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.plugin), *parts]).decode('utf-8')

    if args.apply:
        resolved = git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip()
        if resolved != args.commit:
            parser.error('The verified public ref must resolve to the supplied commit')

    @cache
    def read_lines(file):
        return git('show', f'{args.commit}:{file}').split('\n')

    registry = json.loads((ROOT / REGISTRY).read_text(encoding='utf-8'))
    artwork = json.loads((ROOT / ARTWORK).read_text(encoding='utf-8'))
    report = prepare(registry, artwork, args.commit, read_lines)
    encoded = encode(registry)
    catalog_json, catalog_csv = built_catalog(encoded)
    if args.apply:
        write_files({ROOT / REGISTRY: encoded, ROOT / ARTWORK: encode(artwork),
                     ROOT / CATALOG_JSON: catalog_json, ROOT / CATALOG_CSV: catalog_csv})
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
