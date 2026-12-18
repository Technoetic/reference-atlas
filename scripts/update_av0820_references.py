"""Pin agentic-vault v0.82.0 and register its missing sources in Reference Atlas.

Repins every existing agentic-vault citation from v0.81.0 to the published
v0.82.0 commit and registers the Model Context Protocol specification, the
OWASP agentic applications list (ASI06), datasketch (MinHash/LSH), and the
dedup-first consolidation papers arXiv:2605.08538 and arXiv:2612.15556 with
exact citations in v0.82.0 docs. Graphiti is already registered; its vault
evidence gains the v0.82.0 bi-temporal citation and its note records the
Apache-2.0 license. Writes atomically via sync_releases.publish.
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
        'prior_version': 'v0.81.0',
        'prior_commit': '1aed5e37a396ffd6a577cdad01d11fc8e70feb0b',
        'tag': 'v0.82.0',
    },
}

NEW_SOURCES = {
    'agentic-vault': [
        {
            'kind': 'format',
            'title': 'Model Context Protocol specification',
            'url': 'https://modelcontextprotocol.io/specification/2025-11-25',
            'other_urls': ['https://github.com/modelcontextprotocol/modelcontextprotocol'],
            'year': 2025,
            'aliases': ['MCP specification', 'Model Context Protocol', 'MCP 2025-11-25', 'MCP 2026-07-28'],
            'tags': ['표준', '프로토콜', '에이전트'],
            'cites': [
                ('docs/integrity-interop.md', 'the Model Context Protocol specification'),
                ('docs/integrity-interop.md', '2026-07-28 revision is served per request'),
                ('skills/agentic-vault/scripts/vault_mcp_server.py',
                 'The wire shapes follow the MCP specification'),
            ],
            'note': (
                'Model Context Protocol specification (MIT to Apache-2.0 transition; permissive either '
                'way). Agentic Vault serves a read-only MCP stdio server: the legacy initialize handshake '
                'keeps serving 2025-11-25 and earlier, and v0.82.0 adds the stateless 2026-07-28 '
                'revision per request (server/discover, resultType, ttlMs 0 with cacheScope private for '
                'vault data). Wire shapes are reimplemented in Python 3.10+ stdlib only; no external '
                'code is copied and no write tool is exposed.'
            ),
        },
        {
            'kind': 'article',
            'title': 'OWASP Top 10 for Agentic Applications 2026 (ASI06)',
            'url': 'https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/',
            'year': 2026,
            'aliases': ['OWASP ASI06', 'ASI06', 'OWASP Top 10 for Agentic Applications'],
            'tags': ['보안·안전', '에이전트', '검증'],
            'cites': [
                ('docs/integrity-interop.md', 'applications list names ASI06'),
                ('skills/agentic-vault/scripts/vault_memory_guard.py',
                 'applications list names ASI06, in this project'),
            ],
            'note': (
                'OWASP Top 10 for Agentic Applications 2026, ASI06 memory and context poisoning '
                '(document CC BY-SA 4.0; wording is not copied). Since v0.80.0 the memory guard audit '
                'maps the existing defences — provenance gating, lineage propagation, the secret filter, '
                'hidden-text sanitizing — onto that risk class in the project own words, with quarantine '
                'proposals instead of verdicts and no compliance claim.'
            ),
        },
        {
            'kind': 'project',
            'title': 'datasketch (ekzhu)',
            'url': 'https://github.com/ekzhu/datasketch',
            'year': None,
            'aliases': ['datasketch', 'MinHash', 'MinHash/LSH', 'ekzhu/datasketch'],
            'tags': ['메모리·검색', '검증'],
            'cites': [
                ('docs/integrity-interop.md', 'because datasketch is MIT'),
                ('docs/releases/v0.82.0.md', 'datasketch는 MIT지만'),
                ('skills/agentic-vault/scripts/vault_consolidation.py',
                 'datasketch is MIT but pulls numpy/scipy'),
            ],
            'note': (
                'datasketch (MIT) MinHash/LSH pattern reference. It pulls numpy/scipy, so Agentic Vault '
                'v0.82.0 reimplements deterministic MinHash/LSH banding on hashlib as the large-store '
                'blocking option for dedup-first consolidation proposals; blocking only proposes '
                'candidates and every pair is re-verified with exact Jaccard and containment. No '
                'external code is copied and no runtime dependency is added.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Human-Inspired Memory Architecture for LLM Agents',
            'url': 'https://arxiv.org/abs/2605.08538',
            'year': 2026,
            'aliases': ['arXiv:2605.08538', '2605.08538'],
            'tags': ['에이전트', '메모리·검색', '평가·테스트'],
            'cites': [
                ('docs/releases/v0.82.0.md', '수면 단계 통합에서 중복 제거가 지배 메커니즘'),
                ('docs/integrity-interop.md', 'Dedup-first consolidation proposals'),
            ],
            'note': (
                'Kerestecioglu et al., arXiv:2605.08538 (2026): sleep-phase consolidation where '
                'deduplication-based consolidation achieves 97.2% retention precision with 58% store '
                'reduction, i.e. deduplication rather than summarization is the dominant mechanism. '
                'Agentic Vault v0.82.0 adopts that ordering as dedup-first consolidation dry-run '
                'proposals with exact re-verification and no apply path; the paper LLM machinery is '
                'not adopted.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Merge Without Measure: Entity Resolution and Deduplication in Six Agent-Memory Systems',
            'url': 'https://arxiv.org/abs/2612.15556',
            'year': 2026,
            'aliases': ['arXiv:2612.15556', '2612.15556', 'Merge Accountability Criteria', 'MAC'],
            'tags': ['에이전트', '메모리·검색', '검증'],
            'cites': [
                ('docs/releases/v0.82.0.md', '병합 책임 기준(MAC)'),
                ('docs/integrity-interop.md', 'merge-accountability fields'),
            ],
            'note': (
                'Izgorodin and Timoshina, arXiv:2612.15556 (2026): six shipping agent-memory systems '
                'hardcode merge thresholds without publishing a false-merge rate, and the Merge '
                'Accountability Criteria (MAC) ask for a stated error rate, reversibility from the '
                'system own store, and a threshold derived from a stated error budget. Agentic Vault '
                'v0.82.0 proposals carry those fields (fixture-measured false-merge rate, error budget, '
                'human decision record, undo shape) and publish the fixture rate per threshold.'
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


def update_graphiti(plugin: str, registry: dict, commit: str, read_lines) -> dict:
    """Graphiti is already registered; add the v0.82.0 citation and license note."""
    for source in registry['sources']:
        if source['id'] != 'github:getzep/graphiti':
            continue
        for use in source['uses']:
            if use['plugin'] != plugin:
                continue
            row = find_single_line(
                read_lines, commit, 'docs/integrity-interop.md',
                'bi-temporal fact model of Graphiti (Apache-2.0)', plugin)
            if not any(r['file'] == row['file'] and r['line'] == row['line']
                       for r in use['evidence']):
                use['evidence'].append(row)
            source['note'] = (
                'Graphiti (Apache-2.0) bi-temporal fact model reference: valid time '
                '(valid_from/valid_until) plus transaction time. Agentic Vault records valid time and '
                'the recorded date, and v0.82.0 adds the opt-in retracted_at transaction-time axis '
                'with --as-believed-at queries and hash-bound invalidation proposals, reimplemented '
                'in stdlib only without Graphiti extraction or judging machinery and without a '
                'runtime dependency.'
            )
            return dict(evidence=len(use['evidence']))
    raise ValueError('github:getzep/graphiti vault use not found')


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
        comments['graphiti'] = update_graphiti(plugin, registry, commits[plugin], new_lines)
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
