"""Add the semantic-crosscheck v0.45.0 disagreement-triage sources and repin the v0.44.0 citations."""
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
from update_sxc027_references import PLUGIN, PREFIX, repin


ROOT = Path(__file__).resolve().parents[1]
TAG = 'v0.45.0'
PRIOR_VERSION = 'v0.44.0'
PRIOR_COMMIT = '777a348e21bc9cb1007073318b8b7627f64b12d2'
AV_VERSION = 'v0.68.0'
NPD_VERSION = 'v0.12.1'

RELEASE = 'docs/releases/v0.45.0.md'
TRIAGE = 'docs/disagreement-triage.md'

# The two sources v0.44.0 already registered keep their note and gain the v0.45.0 citation
# that names the borrowed part (layer statuses, literature search), so the pin moves with the release.
EXISTING_UPDATES = [
    dict(
        id='url:https://bioq.bio/docs',
        note_append=(
            'Semantic Crosscheck v0.45.0 borrows its six layer statuses (including not_applicable, where a '
            'layer that cannot address a check is neither hit nor miss) and the absence rule '
            '(absent_everywhere_is_proven) from the /whereis contract for the generator-free '
            'semantic_crosscheck/disagreement.py; only the vocabulary is reused, no BioQ data or code.'
        ),
        cites=[(RELEASE, 'bioq.bio/api/v1/whereis')],
    ),
    dict(
        id='url:https://astroq.ai3discovery.com/docs',
        note_append=(
            'Semantic Crosscheck v0.45.0 was designed after querying AstroQ\'s local arXiv literature search '
            '(/api/v1/literature/search) for cross-calibration and cross-match references; AstroQ supplied '
            'the candidate papers, and every answer names the release it used.'
        ),
        cites=[(RELEASE, 'astroq.ai3discovery.com/api/v1/literature/search')],
    ),
]

NEW_SOURCES = [
    dict(
        url='https://arxiv.org/abs/2110.09316',
        other_urls=[],
        kind='paper',
        title=(
            'Survey of Surveys I: The largest catalogue of radial velocities for the Galaxy'
        ),
        year=2021,
        aliases=['SoS I', 'Survey of Surveys', 'Tsantaki et al. 2021'],
        tags=['검증', '평가·테스트', '신뢰성'],
        note=(
            'Tsantaki, Pancino, Marrese et al. (2021). Builds a homogeneous radial-velocity catalogue by '
            'cross-matching large ground-based surveys to Gaia and normalising uncertainties with the '
            'three-cornered-hat method, then cross-calibrating the measurements against each other. '
            'Semantic Crosscheck v0.45.0 applies the same idea in semantic_crosscheck/disagreement.py: '
            'with three or more sources carrying the same quantity, a source whose residual against the '
            'mean of the others exceeds a tolerance while the others agree among themselves is reported '
            'as the isolated source. Only the method is reused; no code, data or results are copied.'
        ),
        cites=[
            (TRIAGE, 'arxiv.org/abs/2110.09316'),
            (RELEASE, 'arxiv.org/abs/2110.09316'),
        ],
    ),
    dict(
        url='https://arxiv.org/abs/1309.7129',
        other_urls=[],
        kind='paper',
        title=(
            'A new approach to the assessment of stochastic errors of radio source position catalogues'
        ),
        year=2013,
        aliases=['radio source position error assessment'],
        tags=['검증', '평가·테스트'],
        note=(
            'Assesses the stochastic positional errors of radio-source catalogues without a reference '
            'catalogue, by comparing independent catalogues against one another. Semantic Crosscheck '
            'v0.45.0 cites it, alongside the Survey of Surveys, for the premise that two sources that '
            'disagree cannot be told apart by themselves and that a third independent reading is what '
            'separates a biased source from a merely disagreeing one (error_separation).'
        ),
        cites=[
            (TRIAGE, 'arxiv.org/abs/1309.7129'),
        ],
    ),
]


def _repin_keep_excerpt(registry, read_lines, commit):
    """Move every semantic-crosscheck row's pin to the commit and keep its excerpt byte for byte.

    208 of the 249 rows store a fragment (a link inside a long line), not the line's leading
    characters, so `excerpt_of()` cannot re-find them. v0.45.0 edited none of these files, so the
    rule is: the fragment must still occur on the recorded line at the new revision, and on no more
    than one line; otherwise the helper stops and lists it.
    """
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
                try:
                    lines = read_lines(row['file'])
                except (LookupError, ValueError, OSError):
                    failures.append(name + ': the file is absent at the new revision')
                    continue
                excerpt = row['excerpt']
                hits = [i + 1 for i, text in enumerate(lines) if excerpt in text]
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
        raise ValueError('%d semantic-crosscheck row(s) cannot be repinned: %s' % (
            len(failures), '; '.join(failures)))
    return remapped, count, dict(moved=moved, relocated=[])


def _repin_same_text(registry, read_lines, commit):
    """Move every semantic-crosscheck row to the commit, keeping the stored excerpt byte for byte.

    v0.45.0 did not edit any earlier release note, so each stored excerpt still occurs at the same
    line; the helper refuses when it moved or when the exact excerpt is no longer there.
    """
    remapped, moved = {}, []
    count = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for row in use['evidence']:
                count += 1
                old_line, old_url = row['line'], row['url']
                name = f"{source['id']} / {row['file']}#L{old_line}"
                try:
                    lines = read_lines(row['file'])
                except (LookupError, ValueError, OSError):
                    raise ValueError(name + ': the file is absent at the new revision')
                excerpt = row['excerpt']
                matches = [i + 1 for i, text in enumerate(lines) if excerpt_of(text) == excerpt]
                if len(matches) != 1:
                    raise ValueError(f'{name}: the stored excerpt is on {len(matches)} lines')
                line = matches[0]
                if line != old_line:
                    moved.append(dict(sourceId=source['id'], file=row['file'],
                                      **{'from': old_line, 'to': line}))
                row.update(line=line, url=f"{PREFIX}{commit}/{row['file']}#L{line}")
                if old_url in remapped and remapped[old_url] != row['url']:
                    raise ValueError(name + ': ambiguous old citation map')
                remapped[old_url] = row['url']
    return remapped, count, dict(moved=moved, relocated=[])


def _repin_lenient_unused(registry, read_lines, commit):
    """Not used: relocating a moved row can land on the wrong line; v0.45.0 repins excerpt-for-excerpt."""
    """Move every semantic-crosscheck row to the commit.

    v0.45.0 reflowed some earlier release notes; a row whose own line is gone is relocated to the
    single line that still carries its link text, with the stored excerpt re-cut from that line.
    """
    remapped, moves, relocated = {}, [], []
    count = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for row in use['evidence']:
                count += 1
                old_line, old_url = row['line'], row['url']
                name = f"{source['id']} / {row['file']}#L{old_line}"
                try:
                    lines = read_lines(row['file'])
                except (LookupError, ValueError, OSError):
                    raise ValueError(name + ': the file is absent at the new revision')
                excerpt = row['excerpt']
                matches = [i + 1 for i, text in enumerate(lines) if excerpt_of(text) == excerpt]
                moved_row = False
                if len(matches) == 1:
                    line = matches[0]
                elif len(matches) > 1 and old_line in matches:
                    line = old_line
                else:
                    head = excerpt.split('(')[0].strip()[:40]
                    candidates = [i + 1 for i, text in enumerate(lines) if head and head in text] if head else []
                    if len(candidates) != 1:
                        raise ValueError(f'{name}: {len(matches)} excerpt lines and {len(candidates)} text lines')
                    line = candidates[0]
                    row['excerpt'] = excerpt_of(lines[line - 1])
                    moved_row = True
                row.update(line=line, url=f"{PREFIX}{commit}/{row['file']}#L{line}")
                if old_url in remapped and remapped[old_url] != row['url']:
                    raise ValueError(name + ': ambiguous old citation map')
                remapped[old_url] = row['url']
                if moved_row:
                    relocated.append(dict(sourceId=source['id'], file=row['file'],
                                          **{'from': old_line, 'to': line}))
                elif line != old_line:
                    moves.append(dict(sourceId=source['id'], file=row['file'],
                                      **{'from': old_line, 'to': line}))
    return remapped, count, dict(moved=moves, relocated=relocated)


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


def prepare(registry, artwork, commit, read_lines, root=ROOT):
    sxc_snap = registry['snapshots'][PLUGIN]
    if registry['snapshots']['agentic-vault']['version'] != AV_VERSION:
        raise ValueError('Expected agentic-vault ' + AV_VERSION)
    if registry['snapshots']['node-pg-defense']['version'] != NPD_VERSION:
        raise ValueError('Expected node-pg-defense ' + NPD_VERSION)
    if (sxc_snap['version'], sxc_snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected published {PRIOR_VERSION} baseline ({PRIOR_COMMIT})')

    remapped, prior_rows, moved = _repin_keep_excerpt(registry, read_lines, commit)
    for asset in artwork['assets']:
        for field in ('evidenceUrls', 'currentEvidenceUrls', 'generationEvidenceUrls'):
            if field in asset:
                asset[field] = [remapped.get(url, url) if url.startswith(PREFIX) else url for url in asset[field]]

    by_id = {s['id']: s for s in registry['sources']}
    asset_by_id = {a['sourceId']: a for a in artwork['assets']}

    updated_existing = {}
    for spec in EXISTING_UPDATES:
        sid = spec['id']
        source = by_id.get(sid)
        if source is None:
            raise ValueError(f'Expected existing source {sid}')
        sxc_use = next((u for u in source['uses'] if u['plugin'] == PLUGIN), None)
        if sxc_use is None:
            raise ValueError(f'Expected existing {PLUGIN} use on {sid}')
        extra = [_find_single_line(read_lines, f, commit, n, sid) for f, n in spec['cites']]
        existing_urls = {row['url'] for row in sxc_use['evidence']}
        for row in extra:
            if row['url'] in existing_urls:
                raise ValueError(f'Duplicate citation URL for {sid}: {row["url"]}')
        sxc_use['evidence'].extend(extra)
        append = spec['note_append']
        if append not in source['note']:
            sep = '' if source['note'].endswith(' ') else ' '
            source['note'] = source['note'] + sep + append
        if sid in asset_by_id:
            all_urls = [row['url'] for u in source['uses'] for row in u['evidence']]
            asset_by_id[sid]['evidenceUrls'] = list(all_urls)
            asset_by_id[sid]['currentEvidenceUrls'] = list(all_urls)
        updated_existing[sid] = len(extra)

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
            id=sid,
            kind=spec['kind'],
            title=spec['title'],
            url=spec['url'],
            year=spec['year'],
            keys=keys,
            aliases=spec['aliases'],
            tags=spec['tags'],
            note=spec['note'],
            uses=[dict(plugin=PLUGIN, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)

    sxc_snap.update(version=TAG, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    registry['updatedAt'] = datetime.now(timezone.utc).isoformat()
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(rebound=prior_rows, moved=moved, updated_existing=updated_existing, added=added,
                total=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugin', type=Path, help='Checkout containing the cited public commit')
    parser.add_argument('commit', help='Full plugin commit ID')
    parser.add_argument('--public-ref', default=f'refs/tags/{TAG}',
                        help='Ref already confirmed on the public plugin repository')
    parser.add_argument('--apply', action='store_true', help='Write the catalog from the verified public ref')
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
    report = prepare(registry, artwork, args.commit, read_lines, ROOT)
    encoded = encode(registry)
    catalog_json, catalog_csv = built_catalog(encoded)
    if args.apply:
        write_files({ROOT / REGISTRY: encoded, ROOT / ARTWORK: encode(artwork),
                     ROOT / CATALOG_JSON: catalog_json, ROOT / CATALOG_CSV: catalog_csv})
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
