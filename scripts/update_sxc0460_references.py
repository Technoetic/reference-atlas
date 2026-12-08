"""Add the semantic-crosscheck v0.46.0 (Survey of Surveys DR3) source and repin the v0.45.0 citations."""
import argparse
from datetime import datetime, timezone
from functools import cache
import json
from pathlib import Path
import re
import subprocess

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from update_av0521_references import ARTWORK, CATALOG_CSV, CATALOG_JSON, REGISTRY, built_catalog, encode, write_files
from update_sxc027_references import PLUGIN, PREFIX
from update_sxc0450_references import _find_single_line, _repin_keep_excerpt

ROOT = Path(__file__).resolve().parents[1]
TAG = 'v0.46.0'
PRIOR_VERSION = 'v0.45.0'
PRIOR_COMMIT = 'e26716e14ebb4661071dc3445e6d48dada9f844e'
AV_VERSION = 'v0.68.0'
NPD_VERSION = 'v0.14.0'

RELEASE = 'docs/releases/v0.46.0.md'
CHANGELOG = 'CHANGELOG.md'

# v0.45.0 cites the comparison step; v0.46.0 keeps both rows and gains the release-note and changelog
# lines that name the halves separately, so the pin moves with the release and the note says what changed.
EXISTING_UPDATES = [
    dict(
        id='arxiv:2110.09316',
        note_append=(
            'Semantic Crosscheck v0.46.0 cites it again from the release note and the changelog as one half '
            'of the method: the comparison step (the source that stands apart from the mean of the others). '
            'The other half, judging each source against its declared uncertainty, comes from Survey of '
            'Surveys Data Release 3 (arXiv 2611.07936) and is a separate source.'
        ),
        cites=[
            (RELEASE, 'arXiv [2110.09316](https://arxiv.org/abs/2110.09316)'),
            (CHANGELOG, 'arXiv 2110.09316'),
        ],
    ),
]

NEW_SOURCES = [
    dict(
        url='https://arxiv.org/abs/2611.07936',
        other_urls=[],
        kind='paper',
        title=(
            'Survey of Surveys Data Release 3. Homogenised stellar parameters across nine '
            'spectroscopic surveys'
        ),
        year=2026,
        aliases=['SoS DR3', 'Survey of Surveys DR3', 'Avdeeva et al. 2026'],
        tags=['검증', '평가·테스트', '신뢰성'],
        note=(
            'Avdeeva, Pancino, Turchi, Marrese et al. (2026), astro-ph.SR, first posted 2026-11-05. '
            'Builds a reference scale hierarchically from the best-populated and best-overlapped surveys '
            '(APOGEE, GALAH, LAMOST LRS), models each survey-to-reference correction and its uncertainty '
            'with ML regression, then extends the scale to six more surveys and anchors it to PASTEL; '
            'their overlap check cuts the GALAH and LAMOST LRS median temperature offset from 44.5 K to 6.2 K. '
            'Semantic Crosscheck v0.46.0 takes the principle into three_cornered_hat_weighted() in '
            'semantic_crosscheck/disagreement.py: each source is compared against the inverse-variance mean '
            'of the others, and the residual is divided by sqrt(sigma_i^2 + sigma_ref^2), so a source with '
            'a large declared error is not isolated for a difference its own error explains. Only the method '
            'is reused; no code, data or results are copied. Its predecessor, Survey of Surveys I '
            '(arXiv 2110.09316), is registered separately and supplies the comparison step that v0.45.0 used.'
        ),
        cites=[
            (RELEASE, 'arXiv [2611.07936](https://arxiv.org/abs/2611.07936)'),
        ],
    ),
]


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
    return registry, artwork, dict(rebound=prior_rows, moved=moved, updated_existing=updated_existing,
                                   added=added, total=len(merged))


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
    registry, artwork, report = prepare(registry, artwork, args.commit, read_lines, ROOT)
    encoded = encode(registry)
    catalog_json, catalog_csv = built_catalog(encoded)
    from build_catalog import build
    if args.apply:
        write_files({ROOT / REGISTRY: encoded, ROOT / ARTWORK: encode(artwork)})
        build(ROOT)
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
