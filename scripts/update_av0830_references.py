"""Reproduce the v0.82.0 to v0.83.0 Agentic Vault update from its two public tags.

Repins every existing agentic-vault citation from v0.82.0 to the published
v0.83.0 commit, adds agentic-vault uses (and variant URL keys where needed)
for six already-registered sources cited across v0.82.1, v0.82.2 and v0.83.0
(via-align, the proactive-agent YouTube discussion, ASTRA spec, SpannerCG,
Physics First Exam and the Google Cloud Spanner code-graph blog post), and
registers arXiv:2611.05731 (Prospective Memory for Proactive LLM Agents).
Writes atomically via sync_releases.publish.
"""
from __future__ import annotations

import argparse
from functools import cache
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'scripts') not in sys.path:
    sys.path.insert(0, str(ROOT / 'scripts'))

from build_catalog import merge_sources  # noqa: E402
from reference_identity import canonical_key, repository, validate_catalog  # noqa: E402
from sync_releases import publish  # noqa: E402
from update_av0820_references import find_single_line, repin  # noqa: E402

PLUGIN = 'agentic-vault'
BEFORE = ('v0.82.0', 'd4ad3ffb748b7a2ac57ffaef499eb232439141a5')
AFTER = ('v0.83.0', '0f04fa3aa92ed5a81daf3720f8ad4aab998dd4f2')

SHARED_EXPECTED_PRIOR = {
    'github:anthropics/via-align': ['node-pg-defense', 'decision-router', 'epcis'],
    'url:https://www.youtube.com/watch?v=PDHSgAsz_IE': ['decision-router'],
    'github:astra-project/astra-spec': ['epcis', 'decision-router'],
    'github:cloudspannerecosystem/spannercg': ['epcis', 'decision-router'],
    'arxiv:2612.17605': ['decision-router'],
    'url:https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner': [
        'decision-router',
    ],
}

ADDITIONS = [
    {
        'url': 'https://github.com/anthropics/via-align',
        'kind': 'project',
        'role': 'reference',
        'aliases': ['VIA-Align'],
        'tags': ['메모리·검색', '평가·테스트'],
        'citations': [
            ('docs/consolidation-blocking-evaluation.md', 'VIA-Align의 빠른 검색과 전수 비교 대조'),
            ('scripts/evaluate_consolidation_blocking.py',
             'SCHEMA = "agentic-vault/consolidation-blocking-evaluation/v1"'),
        ],
        'note': (
            'Agentic Vault v0.82.1 cites the via-align fast-search versus exhaustive comparison as '
            'the design pattern for its offline consolidation-blocking benchmark '
            '(scripts/evaluate_consolidation_blocking.py, comparing rare-shingle and MinHash/LSH '
            'candidate blocking against exhaustive policy replay on six synthetic bilingual sets; '
            'no protein code or data is used).'
        ),
    },
    {
        'url': 'https://www.youtube.com/watch?v=PDHSgAsz_IE',
        'other_urls': ['https://www.youtube.com/watch?v=PDHSgAsz_IE&t=1966s'],
        'kind': 'article',
        'role': 'reference',
        'aliases': ['티타임즈의 미래 기억과 침묵 사례'],
        'tags': ['메모리·검색', '평가·테스트'],
        'citations': [
            ('docs/memory-stage-evaluation.md', '티타임즈의 미래 기억과 침묵 사례'),
            ('docs/releases/v0.82.2.md', '# v0.82.2 — 미래 약속 알림 판단 오프라인 벤치마크'),
        ],
        'note': (
            'Agentic Vault v0.82.2 cites the timestamped discussion on prospective memory and '
            'silence after resolution as a design reference for its offline prospective-memory '
            'notification benchmark (scripts/evaluate_prospective_memory.py, contrasting topic-match '
            'against condition-aware policies over 8 synthetic bilingual cases; no live scheduler, '
            'push notification or vault writes are added).'
        ),
    },
    {
        'title': 'Prospective Memory for Proactive LLM Agents',
        'url': 'https://arxiv.org/abs/2611.05731',
        'kind': 'paper',
        'year': 2026,
        'role': 'reference',
        'aliases': ['arXiv:2611.05731', '2611.05731', 'PRO-MEMORY'],
        'tags': ['에이전트', '메모리·검색', '평가·테스트'],
        'citations': [
            ('docs/memory-stage-evaluation.md',
             '[Prospective Memory for Proactive LLM Agents](https://arxiv.org/abs/2611.05731)'),
            ('scripts/evaluate_prospective_memory.py',
             'SCHEMA = "agentic-vault/prospective-memory-evaluation/v1"'),
        ],
        'note': (
            'Bei et al., arXiv:2611.05731 (2026, PRO-MEMORY): prospective memory separating '
            'future-intention maintenance from cue- and timing-conditioned realization. Agentic '
            'Vault v0.82.2 cites it as a design reference for its offline synthetic prospective-'
            'memory benchmark (scripts/evaluate_prospective_memory.py, comparing topic-match '
            'against condition-aware policies over 8 bilingual event sequences for on-time capture '
            'and early/late/duplicate/resolved/cancelled silence); no experiments are reproduced '
            'and no live scheduler, push notification, model call or vault write is added.'
        ),
    },
    {
        'url': 'https://github.com/astra-project/astra-spec',
        'kind': 'project',
        'role': 'reference',
        'aliases': ['ASTRA'],
        'tags': ['지식 그래프', '검증', '표준'],
        'citations': [
            ('docs/knowledge-impact.md', 'ASTRA (`astra-project/astra-spec`)'),
            ('docs/integrity-interop.md',
             '[astra-project/astra-spec](https://github.com/astra-project/astra-spec)'),
            ('docs/releases/v0.83.0.md',
             'ASTRA (`astra-project/astra-spec`, BSD-3-Clause / CC-BY-4.0)'),
        ],
        'note': (
            'Agentic Vault v0.83.0 independently reimplements the staleness-propagation, excluded-'
            'option and raw-versus-distilled separation patterns in pure Python stdlib without '
            'adopting the ASTRA schema or copying external code: vault_impact.py adds opt-in '
            'check --transitive (multi-hop staleness propagation and elementary cycle detection) '
            'and check-decisions (direct and inherited EXCLUDED_OPTION_SELECTED guards), and '
            'vault_claim_ledger.py adds optional source_role with --require-distilled-sources.'
        ),
    },
    {
        'url': 'https://github.com/cloudspannerecosystem/spannercg',
        'kind': 'project',
        'role': 'reference',
        'aliases': ['Spanner Code Graph'],
        'tags': ['메모리·검색', '지식 그래프', '에이전트'],
        'citations': [
            ('docs/recall-scope.md', 'Spanner Code Graph (`cloudspannerecosystem/spannercg`)'),
            ('docs/releases/v0.83.0.md',
             'Spanner Code Graph (`cloudspannerecosystem/spannercg`, MIT)'),
            ('scripts/evaluate_graph_recall.py',
             'Offline benchmark for SpannerCG-inspired graph recall controls'),
        ],
        'note': (
            'Agentic Vault v0.83.0 adapts the graph-recall and context-compaction patterns into '
            'pure Python stdlib without Spanner, SCIP or external code: opt-in --include-blast-'
            'radius (bounded 2-hop location-only reverse wikilink dependents with TOCTOU and fail-'
            'closed scan/index checks), --corroboration-boost (multi-term entry-point/centrality '
            'rescue) and --skeletonize-siblings (off-spine sibling compaction), exposed over read-'
            'only MCP vault_recall with strict boolean validation and benchmarked offline by '
            'scripts/evaluate_graph_recall.py.'
        ),
    },
    {
        'url': 'https://arxiv.org/abs/2612.17605',
        'kind': 'paper',
        'role': 'reference',
        'aliases': ['2612.17605'],
        'tags': ['메모리·검색', '평가·테스트', '에이전트'],
        'citations': [
            ('docs/memory-stage-evaluation.md',
             'Physics First Exam: Can Frontier Agents Complete Foundational Physics Experiments? (arXiv:2612.17605)'),
            ('docs/releases/v0.83.0.md', 'Physics First Exam (`arXiv:2612.17605`)'),
            ('scripts/evaluate_altered_constants.py',
             'Adapted methodologically from Physics First Exam (arXiv:2612.17605):'),
        ],
        'note': (
            'Agentic Vault v0.83.0 adapts the altered-constants counterfactual methodology and '
            'failure-attribution taxonomy into a pure-stdlib offline synthetic vault benchmark '
            '(scripts/evaluate_altered_constants.py, 6 altered-constant vault scenarios comparing '
            'prior_only_control, uncalibrated_control and vault_grounded_reference through real '
            'vault_recall.recall with zero deny-zone exposure; no physics simulator, external '
            'code or model calls).'
        ),
    },
    {
        'url': 'https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner',
        'other_urls': [
            'https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner?hl=en',
        ],
        'kind': 'article',
        'role': 'reference',
        'aliases': ['Google Cloud Blog: Cut AI coding agent token costs with code graphs on Spanner'],
        'tags': ['메모리·검색', '지식 그래프', '평가·테스트'],
        'citations': [
            ('docs/recall-scope.md',
             'Google Cloud Blog: Cut AI coding agent token costs with code graphs on Spanner'),
            ('docs/releases/v0.83.0.md', 'Google Cloud Blog의 코드 그래프 토큰 절감 설계'),
        ],
        'note': (
            'Agentic Vault v0.83.0 cites the post alongside SpannerCG as design motivation for '
            'opt-in graph-aware recall and sibling skeletonization (--include-blast-radius, '
            '--corroboration-boost, --skeletonize-siblings), measuring synthetic character '
            'reduction deterministically in scripts/evaluate_graph_recall.py without adopting '
            'Spanner or claiming real-world provider token savings.'
        ),
    },
]


def prepare(registry: dict, lines_at) -> dict:
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != BEFORE:
        raise ValueError(f'Expected the published {BEFORE[0]} Agentic Vault snapshot, got {snap}')
    tag, sha = AFTER
    updated = lines_at(sha)
    counts = repin(PLUGIN, registry, sha, lines_at(BEFORE[1]), updated)
    keys = {key for source in registry['sources'] for key in source['keys']}
    existing = {s['id']: s for s in registry['sources']}
    added, shared = [], []

    for spec in ADDITIONS:
        spec_keys = []
        for address in [spec['url'], *spec.get('other_urls', [])]:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'Invalid canonical identity: {address}')
            if ident['key'] not in spec_keys:
                spec_keys.append(ident['key'])
        key = spec_keys[0]
        evidence = [find_single_line(updated, sha, path, anchor, PLUGIN)
                    for path, anchor in spec['citations']]
        use = {'plugin': PLUGIN, 'role': spec['role'], 'evidence': evidence}

        if key in SHARED_EXPECTED_PRIOR:
            source = existing.get(key)
            if (source is None or source['kind'] != spec['kind']
                    or [entry['plugin'] for entry in source['uses']] != SHARED_EXPECTED_PRIOR[key]):
                raise ValueError(f'Unexpected prior uses for {key}')
            for extra_key in spec_keys[1:]:
                if extra_key in keys and extra_key not in source['keys']:
                    raise ValueError(f'Extra key collides with another source: {extra_key}')
                if extra_key not in source['keys']:
                    source['keys'].append(extra_key)
                    keys.add(extra_key)
            source['uses'].append(use)
            source['note'] += ' ' + spec['note']
            for field in ('tags', 'aliases'):
                source[field] = list(dict.fromkeys(source[field] + spec[field]))
            shared.append(key)
            continue

        if any(k in keys for k in spec_keys):
            raise ValueError(f'Duplicate canonical identity: {spec_keys}')
        public = {field: spec[field] for field in ('url', 'kind', 'title', 'aliases', 'note', 'tags', 'year')}
        registry['sources'].append({
            **public, 'id': key, 'keys': spec_keys,
            'uses': [use],
        })
        added.append(key)
        keys.update(spec_keys)

    snap.update(
        version=tag,
        commit=sha,
        url=f'https://github.com/Technoetic/{repository(PLUGIN)}/tree/{sha}',
    )
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return {'repinned': counts, 'added': added, 'shared': shared, 'audited': len(merged)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--av-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.av_repo), *parts]).decode('utf-8-sig')

    for tag, commit in (BEFORE, AFTER):
        resolved = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip()
        if resolved != commit:
            parser.error(f'Unexpected public release commit for {tag}: {resolved} != {commit}')

    @cache
    def lines(sha: str, path: str) -> list[str]:
        return git('show', f'{sha}:{path}').splitlines()

    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, lambda sha: lambda path: lines(sha, path))
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps({**report, 'applied': args.apply}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
