"""Pin agentic-vault v0.81.0 and register pickle-com/credential-enclave in Reference Atlas.

Repins every existing agentic-vault citation from v0.80.0 to the published
v0.81.0 commit and registers github:pickle-com/credential-enclave (Apache-2.0)
with exact citations in v0.81.0 docs and verification scripts. Writes atomically
via sync_releases.publish.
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
    'agentic-vault': {
        'repo': 'agentic-vault',
        'prior_version': 'v0.80.0',
        'prior_commit': '830428a1cea5f5b262e6911cf5e8793e2b36fb4c',
        'tag': 'v0.81.0',
    },
}

NEW_SOURCES = {
    'agentic-vault': [
        {
            'kind': 'project',
            'title': 'credential-enclave (pickle-com)',
            'url': 'https://github.com/pickle-com/credential-enclave',
            'year': 2026,
            'aliases': ['credential-enclave', 'pickle-com/credential-enclave'],
            'tags': ['검증', '보안', '프로토콜'],
            'cites': [
                ('docs/releases/v0.81.0.md', '`pickle-com/credential-enclave`(Apache-2.0)'),
                ('docs/verification/v0.81.0.md', 'The patterns are adapted from `pickle-com/credential-enclave`'),
                ('scripts/verify_boundary_inventory.py', '``pickle-com/credential-enclave`` (``egress/secret-access.tsv``'),
                ('scripts/generate_protocol_vectors.py', '``pickle-com/credential-enclave`` (``protocol/vectors.json``'),
                ('scripts/verify_contract_compat.py', '``pickle-com/credential-enclave`` (``secure-program/check.mjs``'),
            ],
            'note': (
                'pickle-com/credential-enclave (Apache-2.0): its `#how-to-verify` offline verification '
                'pattern, closed-list boundary access TSV (`egress/secret-access.tsv`), generator-pinned '
                'protocol test vectors (`protocol/vectors.json`), and monotonic compatibility checker '
                '(`secure-program/check.mjs`). Agentic Vault v0.81.0 adapts those verification patterns '
                'cleanly in Python 3.10+ stdlib only (`scripts/verify_release_offline.py` with strict '
                '0/1/2 exit codes, `ci/boundary-access.tsv` + `scripts/verify_boundary_inventory.py`, '
                '`tests/fixtures/protocol_vectors.json` + `scripts/generate_protocol_vectors.py`, and '
                '`scripts/verify_contract_compat.py`). No external code is copied and no runtime '
                'dependency or network call is added.'
            ),
        },
    ],
}


def excerpt(line: str, limit: int = 220) -> str:
    clean = ' '.join(line.strip().split())
    return clean if len(clean) <= limit else clean[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str, plugin: str) -> dict:
    lines = read_lines(file)
    hits = [i for i, line in enumerate(lines, 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'{file}: expected 1 line matching {needle!r}, got {hits}')
    no = hits[0]
    line = lines[no - 1]
    return dict(
        file=file,
        line=no,
        url=f'https://github.com/Technoetic/{repository(plugin)}/blob/{commit}/{file}#L{no}',
        excerpt=excerpt(line),
    )


LINE_NEEDLES = {
    ('url:https://nvd.nist.gov/vuln/detail/CVE-2026-86063', 'docs/release-integrity.md', 503): 'CVE-2026-86063',
}


def repin(plugin: str, registry: dict, commit: str, old_lines, new_lines) -> dict:
    prefix = f'https://github.com/Technoetic/{repository(plugin)}/blob/'
    moved = unchanged = 0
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
                hits = [i for i, line in enumerate(cur, 1) if line == old_text]
                if len(hits) != 1:
                    norm_old = ' '.join(old_text.strip().split())
                    hits = [i for i, line in enumerate(cur, 1) if ' '.join(line.strip().split()) == norm_old]
                if len(hits) != 1:
                    needle = LINE_NEEDLES.get((source['id'], file, old_no))
                    if needle:
                        hits = [i for i, line in enumerate(cur, 1) if needle in line]
                if len(hits) != 1:
                    raise ValueError(f'{source["id"]}: {file}#L{old_no} matched {hits} lines')
                new_no = hits[0]
                if new_no == old_no:
                    unchanged += 1
                else:
                    moved += 1
                row['line'] = new_no
                if ' '.join(cur[new_no - 1].split()) != ' '.join(old_text.split()):
                    row['excerpt'] = excerpt(cur[new_no - 1], max(220, len(row['excerpt'])))
                row['url'] = f'{prefix}{commit}/{file}#L{new_no}'
    return dict(moved=moved, unchanged=unchanged)


def add_new_sources(plugin: str, registry: dict, commit: str, read_lines) -> dict:
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s['keys']}
    added = {}
    for spec in NEW_SOURCES[plugin]:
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
        evidence = [find_single_line(read_lines, commit, f, n, plugin) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            tags=spec['tags'], keys=keys, aliases=spec['aliases'], note=spec['note'],
            uses=[dict(plugin=plugin, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, repos: dict, commits: dict, lines_at) -> dict:
    report = {}
    for plugin, spec in UPDATES.items():
        snap = registry['snapshots'][plugin]
        if (snap['version'], snap['commit']) != (spec['prior_version'], spec['prior_commit']):
            raise ValueError(f'Expected {plugin} {spec["prior_version"]} ({spec["prior_commit"]}), got {snap}')
        old_lines = lines_at(repos[plugin], spec['prior_commit'])
        new_lines = lines_at(repos[plugin], commits[plugin])
        comments = {}
        comments['repin'] = repin(plugin, registry, commits[plugin], old_lines, new_lines)
        comments['new'] = add_new_sources(plugin, registry, commits[plugin], new_lines)
        snap.update(
            version=spec['tag'],
            commit=commits[plugin],
            url=f'https://github.com/Technoetic/{spec["repo"]}/tree/{commits[plugin]}',
        )
        report[plugin] = comments
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    report['total_merged'] = len(merged)
    return report


def functools_partial(fn, *args):
    def call(file):
        return fn(*args, file)
    return call


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--av-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    repos = {'agentic-vault': args.av_repo}

    def git(repo: Path, *parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(repo), *parts]).decode('utf-8')

    commits = {}
    for plugin, spec in UPDATES.items():
        expected_repo = repos[plugin]
        resolved = git(expected_repo, 'rev-parse', '--verify', '--end-of-options',
                       f'refs/tags/{spec["tag"]}^{{commit}}').strip()
        if not re.fullmatch(r'[a-f0-9]{40}', resolved):
            parser.error(f'{spec["tag"]} did not resolve to a commit')
        prior = git(expected_repo, 'rev-parse', '--verify', '--end-of-options',
                    f'refs/tags/{spec["prior_version"]}^{{commit}}').strip()
        if prior != spec['prior_commit']:
            parser.error(f'{spec["prior_version"]} resolved to {prior}, expected {spec["prior_commit"]}')
        commits[plugin] = resolved

    @cache
    def lines_for(repo: Path, commit: str, file: str) -> list[str]:
        return git(repo, 'show', f'{commit}:{file}').lstrip('\ufeff').split('\n')

    def lines_at(repo: Path, commit: str):
        return functools_partial(lines_for, repo, commit)

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, repos, commits, lines_at)
    if args.apply:
        sync_releases.publish(ROOT, registry, original)
    print(json.dumps(dict(**report, commits=commits, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
