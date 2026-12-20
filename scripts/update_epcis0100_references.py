"""Pin EPCIS & CBV v0.10.0 in Reference Atlas.

Repins every existing epcis citation from v0.9.0 to the published v0.10.0
commit and registers the three sources first cited by that release
(docs/references.md): astra-spec, Anthropic FlashProve and SpannerCG.
Writes atomically via sync_releases.publish.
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
        'prior_version': 'v0.9.0',
        'prior_commit': '63e10cd786a613519a07899ffb3237f61c3765fd',
        'tag': 'v0.10.0',
        'commit': '5488a86f78fd122c10cfdc77cb3953ff3be71b72',
    },
}

NEW_SOURCES = [
    {
        'url': 'https://github.com/astra-project/astra-spec',
        'kind': 'project',
        'title': 'ASTRA spec',
        'year': 2026,
        'aliases': ['astra-spec', 'ASTRA 적합성 스위트'],
        'tags': ['제조 이력 추적', '평가·테스트', '검증'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'github.com/astra-project/astra-spec'),
            ],
        },
        'note': (
            'Git-native standard for research outputs (v0.1.0, Alpha). EPCIS & CBV '
            'v0.10.0 reimplements only its conformance-suite pattern as an opt-in '
            'contract: each invalid document violates exactly one rule and declares '
            'the expected (error code, JSON Pointer) pair, so validator regressions '
            'are pinned mechanically across CBV code values, unit combinations, '
            'required fields and event-type constraints. The ASTRA schema itself '
            'is not adopted.'
        ),
    },
    {
        'url': 'https://www.anthropic.com/research/progress-on-flashprove',
        'kind': 'article',
        'title': 'Progress on FlashProve',
        'year': 2026,
        'aliases': ['FlashProve', 'Anthropic FlashProve'],
        'tags': ['제조 이력 추적', '보안', '검증'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'anthropic.com/research/progress-on-flashprove'),
            ],
        },
        'note': (
            'Commit-and-prove zkSNARK research prototype for proving model and '
            'safeguard execution without revealing weights. EPCIS & CBV v0.10.0 '
            'adopts only the reduced pattern as an opt-in validation receipt: the '
            'verdict carries a SHA-256 commitment to the ruleset that produced it '
            '(CBV terms, unit table, validator version, conformance cases), so a '
            'later ruleset change is detectable, and pairing with DTE masking '
            'gives selective disclosure of the verdict without identifiers. No zk '
            'prover is included, and the receipt states what it does not prove: '
            'rule compliance is not evidence that a recorded movement happened.'
        ),
    },
    {
        'url': 'https://github.com/cloudspannerecosystem/spannercg',
        'kind': 'project',
        'title': 'SpannerCG',
        'year': 2026,
        'aliases': ['spannercg', 'Spanner code graph'],
        'tags': ['제조 이력 추적', '지식 그래프', '검증'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'github.com/cloudspannerecosystem/spannercg'),
            ],
        },
        'note': (
            'Code-graph tool storing a shared graph in Spanner and querying it '
            'over MCP. EPCIS & CBV v0.10.0 transfers only the patterns to a local '
            'opt-in blast-radius contract: census-style exclusion of synthetic or '
            'test identifiers before traversal, exact versus estimated accuracy '
            'tiers (serial-only paths versus lot/class-boundary candidates), and '
            'a deterministic output budget with explicit truncation. No Spanner '
            'service is adopted, and vendor token-saving figures from the launch '
            'post had no reproduction material and are not relied on.'
        ),
    },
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
        url=f'https://github.com/Technoetic/{repository(plugin)}/blob/{commit}/{file}#L{no}',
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
    prefix = f'https://github.com/Technoetic/{repository(plugin)}/blob/'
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
