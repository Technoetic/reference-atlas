"""Pin EPCIS & CBV v0.12.0 in Reference Atlas.

Repins every existing epcis citation from v0.10.0 to the published v0.12.0
commit (skipping v0.11.0, whose references are included), registers the
UNTP Chain of Custody source first cited by v0.12.0, and adds epcis uses
to the already-registered Lean exports, openai/math and astra-spec
sources. Writes atomically via sync_releases.publish.
"""
from __future__ import annotations

import argparse
from functools import cache
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'scripts') not in sys.path:
    sys.path.insert(0, str(ROOT / 'scripts'))

from build_catalog import merge_sources  # noqa: E402
from reference_identity import canonical_key, repository, validate_catalog  # noqa: E402
import sync_releases  # noqa: E402

REGISTRY = Path('data/registry.source.json')

UPDATES = {
    'epcis': {
        'repo': 'EPCIS-CBV',
        'prior_version': 'v0.10.0',
        'prior_commit': '5488a86f78fd122c10cfdc77cb3953ff3be71b72',
        'tag': 'v0.12.0',
        'commit': '184ca10f59cc76958aa28707d11ec356f4998ac7',
    },
}

NEW_SOURCES = [
    {
        'url': 'https://untp.unece.org/docs/design-patterns/ChainOfCustody/',
        'kind': 'article',
        'title': 'UNTP Chain of Custody',
        'year': 2026,
        'aliases': ['Chain of Custody', 'UNTP custody models'],
        'tags': ['제조 이력 추적', '검증'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'untp.unece.org/docs/design-patterns/ChainOfCustody'),
            ],
        },
        'note': (
            'UN Transparency Protocol design pattern distinguishing custody '
            'models from identity preservation through segregation and mass '
            'balance to book-and-claim, with provenance coverage reporting. '
            'EPCIS & CBV v0.12.0 references only the pattern in its opt-in '
            'quantity-weighted lineage contract: commingling transformations '
            'carry each input share of the input quantity, mass balance is '
            'checked per unit, and a missing supply tier collapses '
            'containment to the whole population instead of a fabricated '
            'fraction. The UNTP schema itself is not adopted.'
        ),
    },
]

# Existing sources that gained an epcis citation in v0.11.0 or v0.12.0.
ADD_USES = [
    ('url:https://math.mit.edu/~drew/openai-bsd', 'docs/references.md',
     '검사 대상 파일과 결과물의 SHA-256'),
    ('github:openai/math', 'docs/references.md', 'github.com/openai/math/blob/main/history.md'),
    ('github:astra-project/astra-spec', 'docs/references.md',
     'decisions를 선언하고'),
]


def excerpt(line: str, limit: int = 220) -> str:
    clean = ' '.join(line.strip().split())
    return clean if len(clean) <= limit else clean[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str, plugin: str) -> dict:
    lines = read_lines(file)
    hits = [i for i, line in enumerate(lines, 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'{file}: expected 1 line matching {needle!r}, got {hits}')
    no = hits[0]
    return dict(
        file=file,
        line=no,
        url=f'https://github.com/Technoetic/EPCIS-CBV/blob/{commit}/{file}#L{no}',
        excerpt=excerpt(lines[no - 1]),
    )


def relocate_line(old_text: str, new_lines: list[str], file: str) -> int:
    hits = [i for i, line in enumerate(new_lines, 1) if line == old_text]
    if len(hits) == 1:
        return hits[0]
    norm_old = ' '.join(old_text.strip().split())
    hits = [i for i, line in enumerate(new_lines, 1) if ' '.join(line.strip().split()) == norm_old]
    if len(hits) == 1:
        return hits[0]
    urls = sorted(set(re.findall(r'https?://[^\s<>\x60"\'\]\[()]+', old_text)))
    if urls:
        hits = [i for i, line in enumerate(new_lines, 1) if all(u in line for u in urls)]
        if len(hits) == 1:
            return hits[0]
    raise ValueError(f'{file}: could not uniquely relocate line {old_text[:90]!r}')


def repin(plugin: str, registry: dict, commit: str, old_lines, new_lines) -> dict:
    # Evidence URLs keep the published EPCIS-CBV spelling.
    prefix = 'https://github.com/Technoetic/EPCIS-CBV/blob/'
    moved = unchanged = text_updated = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != plugin:
                continue
            for row in use['evidence']:
                if row.get('historical'):
                    continue
                file = row['file']
                old_no = row['line']
                old_text = old_lines(file)[old_no - 1]
                cur = new_lines(file)
                new_no = relocate_line(old_text, cur, file)
                if new_no == old_no:
                    unchanged += 1
                else:
                    moved += 1
                row['line'] = new_no
                if ' '.join(cur[new_no - 1].split()) != ' '.join(old_text.split()):
                    text_updated += 1
                    row['excerpt'] = excerpt(cur[new_no - 1], max(220, len(row['excerpt'])))
                row['url'] = f'{prefix}{commit}/{file}#L{new_no}'
    return dict(moved=moved, unchanged=unchanged, text_updated=text_updated)


def add_new_sources(registry: dict, commits: dict, lines_at) -> dict:
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s['keys']}
    added = {}
    for spec in NEW_SOURCES:
        keys = []
        for address in [spec['url'], *spec.get('other_urls', [])]:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'No canonical key for {address}')
            if ident['key'] not in keys:
                keys.append(ident['key'])
        sid = keys[0]
        if sid in existing_ids or any(k in existing_keys for k in keys):
            raise ValueError(f'Source or key already exists: {keys}')
        uses = []
        for plugin in UPDATES:
            cites = spec['cites'].get(plugin)
            if not cites:
                continue
            lines = lines_at(plugin, commits[plugin])
            evidence = [find_single_line(lines, commits[plugin], f, n, plugin) for f, n in cites]
            uses.append(dict(plugin=plugin, role='reference', evidence=evidence))
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            tags=spec['tags'], keys=keys, aliases=spec['aliases'], note=spec['note'], uses=uses,
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = {u['plugin']: len(u['evidence']) for u in uses}
    return added


def add_existing_uses(registry: dict, commits: dict, lines_at) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    added = {}
    for sid, file, needle in ADD_USES:
        source = by_id[sid]
        evidence = find_single_line(lines_at('epcis', commits['epcis']),
                                    commits['epcis'], file, needle, 'epcis')
        use = next((u for u in source['uses'] if u['plugin'] == 'epcis'), None)
        if use is None:
            use = dict(plugin='epcis', role='reference', evidence=[])
            source['uses'].append(use)
        if any(row['url'] == evidence['url'] for row in use['evidence']):
            raise ValueError(f'evidence already present for {sid}')
        use['evidence'].append(evidence)
        added[sid] = len(use['evidence'])
    return added


def prepare(registry: dict, commits: dict, lines_at) -> dict:
    report = {}
    for plugin, spec in UPDATES.items():
        snap = registry['snapshots'][plugin]
        if (snap['version'], snap['commit']) != (spec['prior_version'], spec['prior_commit']):
            raise ValueError(f'Expected {plugin} {spec["prior_version"]} ({spec["prior_commit"]}), got {snap}')
        old_lines = lines_at(plugin, spec['prior_commit'])
        new_lines = lines_at(plugin, commits[plugin])
        report[plugin] = {
            'repin': repin(plugin, registry, commits[plugin], old_lines, new_lines),
        }
    report['new'] = add_new_sources(registry, commits, lines_at)
    report['added_uses'] = add_existing_uses(registry, commits, lines_at)
    for plugin, spec in UPDATES.items():
        snap = registry['snapshots'][plugin]
        snap.update(
            version=spec['tag'],
            commit=commits[plugin],
            url=f'https://github.com/Technoetic/{spec["repo"]}/tree/{commits[plugin]}',
        )
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    report['total_merged'] = len(merged)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--epcis-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    repos = {'epcis': args.epcis_repo}

    def git(repo: Path, *parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(repo), *parts]).decode('utf-8')

    commits = {}
    for plugin, spec in UPDATES.items():
        resolved = git(repos[plugin], 'rev-parse', '--verify', '--end-of-options',
                       f'refs/tags/{spec["tag"]}^{{commit}}').strip()
        if not re.fullmatch(r'[a-f0-9]{40}', resolved):
            parser.error(f'{spec["tag"]} did not resolve to a commit')
        if resolved != spec['commit']:
            parser.error(f'{spec["tag"]} resolved to {resolved}, expected {spec["commit"]}')
        prior = git(repos[plugin], 'rev-parse', '--verify', '--end-of-options',
                    f'refs/tags/{spec["prior_version"]}^{{commit}}').strip()
        if prior != spec['prior_commit']:
            parser.error(f'{spec["prior_version"]} resolved to {prior}, expected {spec["prior_commit"]}')
        commits[plugin] = resolved

    @cache
    def lines_for(plugin: str, commit: str, file: str) -> list[str]:
        return git(repos[plugin], 'show', f'{commit}:{file}').lstrip('\ufeff').split('\n')

    def lines_at(plugin: str, commit: str):
        def call(file):
            return lines_for(plugin, commit, file)
        return call

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, commits, lines_at)
    if args.apply:
        sync_releases.publish(ROOT, registry, original)
    print(json.dumps(dict(**report, commits=commits, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
