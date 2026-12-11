"""Pin agentic-vault-prompt-router v0.3.0 in Reference Atlas.

Repins all 9 existing agentic-vault-prompt-router (v0.2.1 -> v0.3.0) citations to
the published v0.3.0 commit, links 5 existing cross-axis Reference Atlas sources
without duplicating entries, and registers 24 newly cited primary sources
(18 papers + 6 open-source projects) from docs/references.md.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from functools import cache
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'scripts') not in sys.path:
    sys.path.insert(0, str(ROOT / 'scripts'))

from build_catalog import build as build_catalog_files, merge_sources
from reference_identity import canonical_key, validate_catalog

REGISTRY = Path('data/registry.source.json')
ARTWORK = Path('docs/card-artwork-unique-prompts.json')

PR_PLUGIN = 'agentic-vault-prompt-router'
PR_PREFIX = f'https://github.com/Technoetic/{PR_PLUGIN}/blob/'
PR_PRIOR_VERSION = 'v0.2.1'
PR_PRIOR_COMMIT = 'fa2cb2fdcf076e1af636b442f416ae630f853665'
PR_TAG = 'v0.3.0'

PR_SHIFTED_NEEDLES = [
    (
        '[모델별 검색 API](https://bizrouter.ai/docs/embeddings)',
        '[검색·재정렬 API](https://bizrouter.ai/docs/embeddings)',
    ),
]

EXISTING_UPDATES = [
    dict(
        id='arxiv:2407.02348',
        role='reference',
        cites=[('docs/references.md', 'arxiv.org/abs/2407.02348')],
        note_append=(
            ' Agentic Vault Prompt Router v0.3.0 adds explicit [agreed] / [conflict] cascade arbitration '
            'after Jev-to-Gemini escalation (prompt_router/calibration.py, prompt_router/router.py).'
        ),
    ),
    dict(
        id='arxiv:2610.05348',
        role='reference',
        cites=[('docs/references.md', 'arxiv.org/abs/2610.05348')],
        note_append=(
            ' Agentic Vault Prompt Router v0.3.0 uses explicit abstention wording when reranker scores '
            'fall below threshold so hosts do not fabricate tool calls (prompt_router/router.py, evaluate.py).'
        ),
    ),
    dict(
        id='github:ai3inc/opentoolsearch',
        role='reference',
        cites=[('docs/references.md', 'github.com/ai3inc/opentoolsearch')],
        note_append=(
            ' Agentic Vault Prompt Router v0.3.0 invokes the BizRouter-hosted 0.6B embed and rerank '
            'endpoints and preserves reranker relevance scores for black-box cutoff filtering.'
        ),
    ),
    dict(
        id='url:https://www.unicode.org/reports/tr39',
        role='reference',
        cites=[('docs/references.md', 'unicode.org/reports/tr39')],
        note_append=(
            ' Agentic Vault Prompt Router v0.3.0 applies NFKC normalization and Cf/Cc/BiDi/VS/CGJ/Tag '
            'stealth Unicode detection before scanning excerpts, labels, and catalog entries (prompt_router/inputs.py).'
        ),
    ),
    dict(
        id='arxiv:2403.14720',
        role='reference',
        cites=[('docs/references.md', 'arxiv.org/abs/2403.14720')],
        note_append=(
            ' Agentic Vault Prompt Router v0.3.0 rejects normalized delimiter spoofing in <route-input> '
            'and frames state and tool descriptions strictly as data (prompt_router/inputs.py, router.py).'
        ),
    ),
]

NEW_SOURCES = [
    dict(
        kind='paper',
        role='reference',
        title='UCCI: Calibrated Uncertainty for Cost-Optimal LLM Cascade Routing',
        url='https://arxiv.org/abs/2605.18796',
        other_urls=[],
        year=2026,
        aliases=['UCCI', 'Calibrated Uncertainty for Cost-Optimal LLM Cascade Routing'],
        tags=['판단 모델', '신뢰성', '평가·테스트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2605.18796')],
        note=(
            'Post-hoc isotonic calibration over margin uncertainty for cost-optimal cascade thresholds (Kotte, arXiv:2605.18796, 2026). '
            'Prompt Router v0.3.0 implements pure-stdlib PAVA isotonic calibration, top-1/top-2 margin calculation, and ECE measurement '
            'in prompt_router/calibration.py and prompt_router/evaluate.py; paper metrics are not claimed for the plugin.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='Calibration-Aware Uncertainty Cascades for Efficient Heterogeneous Model Collaboration',
        url='https://arxiv.org/abs/2609.11446',
        other_urls=[],
        year=2026,
        aliases=['CAUC', 'Calibration-Aware Uncertainty Cascades'],
        tags=['판단 모델', '신뢰성'],
        cites=[('docs/references.md', 'arxiv.org/abs/2609.11446')],
        note=(
            'Post-hoc independent per-model confidence calibration to establish a shared reliability scale across heterogeneous cascades '
            '(Zhang et al., arXiv:2609.11446, 2026). Prompt Router v0.3.0 adapts per-model monotone profiles and unified reliability '
            'arbitration across Jev, Gemini, and Wiz in prompt_router/calibration.py.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='Evaluating Escalation Signals for LLM Routing: Targets, Controls, and Five Ways to Fool Yourself',
        url='https://arxiv.org/abs/2610.07354',
        other_urls=[],
        year=2026,
        aliases=['Evaluating Escalation Signals for LLM Routing'],
        tags=['판단 모델', '평가·테스트', '검증'],
        cites=[('docs/references.md', 'arxiv.org/abs/2610.07354')],
        note=(
            'Diagnostic evaluation methodology for escalation signals in LLM routing (Pishehvar et al., arXiv:2610.07354, 2026). '
            'Prompt Router v0.3.0 includes question-only surface-difficulty and uniform random controls plus structural headroom '
            'reporting in prompt_router/evaluate.py.'
        ),
    ),
    dict(
        kind='paper',
        role='background',
        title='A Unified Approach to Routing and Cascading for LLMs',
        url='https://arxiv.org/abs/2410.10347',
        other_urls=[],
        year=2024,
        aliases=['Unified Approach to Routing and Cascading for LLMs'],
        tags=['판단 모델', '에이전트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2410.10347')],
        note=(
            'Theoretical framework unifying single-model routing and sequential cascading (Dekoninck et al., arXiv:2410.10347, 2024). '
            'Cited as design background for combining Wiz/Jev/Gemini routing with conditional Jev-to-Gemini escalation in prompt_router/router.py.'
        ),
    ),
    dict(
        kind='paper',
        role='background',
        title='CP-Router: An Uncertainty-Aware Router Between LLM and LRM',
        url='https://arxiv.org/abs/2505.19970',
        other_urls=[],
        year=2025,
        aliases=['CP-Router'],
        tags=['판단 모델', '신뢰성'],
        cites=[('docs/references.md', 'arxiv.org/abs/2505.19970')],
        note=(
            'Training-free, model-agnostic uncertainty routing using conformal prediction and entropy (arXiv:2505.19970, 2025). '
            'Cited as background alongside normalized_entropy in prompt_router/calibration.py.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods',
        url='https://doi.org/10.1145/1571941.1572114',
        other_urls=[],
        year=2009,
        aliases=['Reciprocal Rank Fusion', 'RRF'],
        tags=['도구 검색', '메모리·검색'],
        cites=[('docs/references.md', 'doi.org/10.1145/1571941.1572114')],
        note=(
            'Rank-based fusion combining multiple retrieval lists via sum 1/(k+r) without score normalization '
            '(Cormack, Clarke, and Buettcher, SIGIR 2009). Prompt Router v0.3.0 fuses pure-stdlib Okapi BM25 and dense cosine rankings '
            'in prompt_router/catalog.py.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='Towards Trustworthy Reranking: A Simple yet Effective Abstention Mechanism',
        url='https://arxiv.org/abs/2402.12997',
        other_urls=[],
        year=2024,
        aliases=['Towards Trustworthy Reranking'],
        tags=['도구 검색', '신뢰성'],
        cites=[('docs/references.md', 'arxiv.org/abs/2402.12997')],
        note=(
            'Lightweight black-box API reranker abstention and threshold evaluation protocol (arXiv:2402.12997, 2024). '
            'Prompt Router v0.3.0 preserves relevance_score via Client.rerank_scored() and filters weak or out-of-scope tool sets '
            'in prompt_router/catalog.py (filter_reranked).'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='ScaleMCP: Dynamic and Auto-Synchronizing Model Context Protocol Tools for LLM Agents',
        url='https://arxiv.org/abs/2505.06416',
        other_urls=[],
        year=2025,
        aliases=['ScaleMCP', 'Tool Document Weighted Average', 'TDWA'],
        tags=['도구 검색', '에이전트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2505.06416')],
        note=(
            'MCP tool indexing and Tool Document Weighted Average (TDWA) embedding strategy (arXiv:2505.06416, 2025). '
            'Prompt Router v0.3.0 adopts optional per-tool example queries with weighted multi-view embedding (name, description, examples) '
            'in prompt_router/catalog.py and prompt_router/index.py.'
        ),
    ),
    dict(
        kind='paper',
        role='background',
        title='Instinct-Reranker: From Ranking to Decisions in Retrieval',
        url='https://arxiv.org/abs/2612.00868',
        other_urls=[],
        year=2026,
        aliases=['Instinct-Reranker'],
        tags=['도구 검색', '판단 모델'],
        cites=[('docs/references.md', 'arxiv.org/abs/2612.00868')],
        note=(
            'Analysis of ranking versus calibrated keep/abstain decision thresholds in neural rerankers (arXiv:2612.00868, 2026). '
            'Cited as design background for separating candidate ordering from opt-in abstention cutoffs in prompt_router/catalog.py.'
        ),
    ),
    dict(
        kind='paper',
        role='background',
        title='RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via Retrieval-Augmented Generation',
        url='https://arxiv.org/abs/2505.03275',
        other_urls=[],
        year=2025,
        aliases=['RAG-MCP'],
        tags=['도구 검색', '에이전트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2505.03275')],
        note=(
            'External semantic retrieval layer offloading large MCP tool schemas to mitigate prompt bloat (arXiv:2505.03275, 2025). '
            'Cited as design background for top-k tool suggestion injection in prompt_router/router.py.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title="Retrieval Models Aren't Tool-Savvy: Benchmarking Tool Retrieval for Large Language Models",
        url='https://arxiv.org/abs/2503.01763',
        other_urls=[],
        year=2025,
        aliases=['ToolRet'],
        tags=['도구 검색', '평가·테스트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2503.01763')],
        note=(
            'Heterogeneous tool retrieval benchmark demonstrating failure modes of generic dense IR models on tool descriptions '
            '(ToolRet, arXiv:2503.01763, 2025). Motivates hybrid exact-slug and Korean/English tool retrieval tests in prompt_router/evaluate.py.'
        ),
    ),
    dict(
        kind='paper',
        role='background',
        title='MCP-Zero: Active Tool Discovery for Autonomous LLM Agents',
        url='https://arxiv.org/abs/2506.01056',
        other_urls=[],
        year=2025,
        aliases=['MCP-Zero'],
        tags=['도구 검색', '에이전트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2506.01056')],
        note=(
            'Active on-demand tool discovery architecture for autonomous agents (arXiv:2506.01056, 2025). '
            'Cited as architectural background for bounded on-demand catalog lookup in prompt_router/router.py.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='vCache: Verified Semantic Prompt Caching',
        url='https://arxiv.org/abs/2502.03771',
        other_urls=[],
        year=2025,
        aliases=['vCache'],
        tags=['신뢰성', '메모리·검색'],
        cites=[('docs/references.md', 'arxiv.org/abs/2502.03771')],
        note=(
            'Verified semantic caching with user-specified error-rate bounds (Schroeder et al., arXiv:2502.03771, 2025). '
            'Prompt Router v0.3.0 adapts an opt-in local descriptor decision cache bounded by per-entry error budget delta in prompt_router/cache.py.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='Semantic Caches for LLM Web Services Leave Their Error Budget Unspent',
        url='https://arxiv.org/abs/2611.02498',
        other_urls=[],
        year=2026,
        aliases=['Surplus semantic cache'],
        tags=['신뢰성', '메모리·검색'],
        cites=[('docs/references.md', 'arxiv.org/abs/2611.02498')],
        note=(
            'Error-budget ledger tracking realized cache errors under drift (Cui et al., arXiv:2611.02498, 2026). '
            'Prompt Router v0.3.0 tracks verified cache outcomes and evicts entries when disagreement breaches delta (prompt_router/cache.py).'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='Minim: Privacy-Aware Minimal View for Agents via Trusted Local Sanitization',
        url='https://arxiv.org/abs/2606.13949',
        other_urls=[],
        year=2026,
        aliases=['Minim', 'MINIM'],
        tags=['보안·안전', '에이전트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2606.13949')],
        note=(
            'Client-side trusted local broker enforcing Contextual Integrity via keep/abstract/prune sanitization '
            '(Zhang et al., arXiv:2606.13949, 2026). Prompt Router v0.3.0 adapts opt-in 3-tier PII abstraction with secret hard-blocking '
            'in prompt_router/inputs.py.'
        ),
    ),
    dict(
        kind='paper',
        role='background',
        title='PrivacyGuard: Device-Side PII Protection for Cloud-Based Mobile GUI Agents',
        url='https://arxiv.org/abs/2610.16778',
        other_urls=[],
        year=2026,
        aliases=['PrivacyGuard'],
        tags=['보안·안전', '에이전트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2610.16778')],
        note=(
            'Device-side PII protection before remote agent calls (arXiv:2610.16778, 2026). '
            'Cited as design background alongside local PII redaction in prompt_router/inputs.py.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='RouteLLM: Learning to Route LLMs with Preference Data',
        url='https://arxiv.org/abs/2406.18665',
        other_urls=[],
        year=2024,
        aliases=['RouteLLM paper'],
        tags=['판단 모델', '평가·테스트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2406.18665')],
        note=(
            'Preference-based strong/weak LLM routing evaluation framework (arXiv:2406.18665, 2024). '
            'Referenced for strong-model call-rate vs accuracy evaluation framing in prompt_router/evaluate.py.'
        ),
    ),
    dict(
        kind='paper',
        role='reference',
        title='RouterBench: A Benchmark for Multi-LLM Routing System',
        url='https://arxiv.org/abs/2403.12031',
        other_urls=[],
        year=2024,
        aliases=['RouterBench paper'],
        tags=['판단 모델', '평가·테스트'],
        cites=[('docs/references.md', 'arxiv.org/abs/2403.12031')],
        note=(
            'Multi-LLM routing cost-quality benchmark (arXiv:2403.12031, 2024). '
            'Referenced for cost-accuracy trade-off evaluation in prompt_router/evaluate.py.'
        ),
    ),
    dict(
        kind='project',
        role='background',
        title='vllm-project/semantic-router',
        url='https://github.com/vllm-project/semantic-router',
        other_urls=[],
        year=2026,
        aliases=['vLLM Semantic Router'],
        tags=['판단 모델', '신뢰성', '에이전트'],
        cites=[('docs/references.md', 'github.com/vllm-project/semantic-router')],
        note=(
            'Open-source system-level semantic router (Apache-2.0). Referenced for architectural patterns around signal routing, '
            'circuit breaking, and privacy-safe telemetry in prompt_router/cache.py and prompt_router/router.py; no code copied.'
        ),
    ),
    dict(
        kind='project',
        role='reference',
        title='ulab-uiuc/LLMRouter',
        url='https://github.com/ulab-uiuc/LLMRouter',
        other_urls=[],
        year=2026,
        aliases=['LLMRouter', 'xRouteBench'],
        tags=['판단 모델', '평가·테스트'],
        cites=[('docs/references.md', 'github.com/ulab-uiuc/LLMRouter')],
        note=(
            'Unified open-source LLM routing evaluation library (MIT). Referenced for structuring the offline routing benchmark '
            'harness in prompt_router/evaluate.py; no runtime dependency.'
        ),
    ),
    dict(
        kind='project',
        role='background',
        title='aurelio-labs/semantic-router',
        url='https://github.com/aurelio-labs/semantic-router',
        other_urls=[],
        year=2026,
        aliases=['Aurelio Semantic Router'],
        tags=['판단 모델', '도구 검색'],
        cites=[('docs/references.md', 'github.com/aurelio-labs/semantic-router')],
        note=(
            'Low-latency Python semantic routing layer (MIT). Referenced for local intent matching and threshold calibration design '
            'in prompt_router/inputs.py and prompt_router/calibration.py; no runtime dependency.'
        ),
    ),
    dict(
        kind='project',
        role='reference',
        title='lm-sys/RouteLLM',
        url='https://github.com/lm-sys/RouteLLM',
        other_urls=[],
        year=2024,
        aliases=['RouteLLM'],
        tags=['판단 모델', '평가·테스트'],
        cites=[('docs/references.md', 'github.com/lm-sys/RouteLLM')],
        note=(
            'Open-source strong/weak LLM router evaluation framework (Apache-2.0). Referenced for accuracy vs strong-model call-rate '
            'evaluation in prompt_router/evaluate.py; no runtime dependency.'
        ),
    ),
    dict(
        kind='project',
        role='reference',
        title='withmartian/routerbench',
        url='https://github.com/withmartian/routerbench',
        other_urls=[],
        year=2024,
        aliases=['RouterBench'],
        tags=['판단 모델', '평가·테스트'],
        cites=[('docs/references.md', 'github.com/withmartian/routerbench')],
        note=(
            'Open-source multi-LLM router evaluation benchmark (MIT). Referenced for cost-quality evaluation framing '
            'in prompt_router/evaluate.py; no runtime dependency.'
        ),
    ),
    dict(
        kind='project',
        role='background',
        title='langchain-ai/langgraph-bigtool',
        url='https://github.com/langchain-ai/langgraph-bigtool',
        other_urls=[],
        year=2026,
        aliases=['langgraph-bigtool'],
        tags=['도구 검색', '에이전트'],
        cites=[('docs/references.md', 'github.com/langchain-ai/langgraph-bigtool')],
        note=(
            'Persistent tool registry and dynamic retrieval pattern for large toolsets (MIT). Referenced for offline catalog warming '
            'and retrieval separation in prompt_router/catalog.py and prompt_router/index.py; no runtime dependency.'
        ),
    ),
]


def clip_excerpt(line: str, limit: int = 220) -> str:
    text = ' '.join(line.strip().split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, prefix: str, commit: str, file: str, needle: str, label: str) -> dict:
    hits = [(i, line) for i, line in enumerate(read_lines(file), 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'Expected 1 match for {needle!r} in {file} ({label}), found {len(hits)}')
    number, line = hits[0]
    return dict(
        file=file,
        line=number,
        url=f'{prefix}{commit}/{file}#L{number}',
        excerpt=clip_excerpt(line),
    )


def repin_plugin_citations(registry: dict, commit: str, read_lines) -> tuple[dict[str, str], int, int]:
    remapped: dict[str, str] = {}
    total = 0
    moved = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PR_PLUGIN:
                continue
            for row in use['evidence']:
                total += 1
                old_url = row['url']
                file = row['file']
                excerpt = row['excerpt']
                lines = read_lines(file)
                norm_lines = [' '.join(line.strip().split()) for line in lines]
                needle = excerpt[:-1] if excerpt.endswith('…') else excerpt
                hits = [i + 1 for i, norm in enumerate(norm_lines) if needle in norm]
                if len(hits) != 1:
                    for old_prefix, new_prefix in PR_SHIFTED_NEEDLES:
                        if old_prefix in excerpt:
                            hits = [i + 1 for i, norm in enumerate(norm_lines) if new_prefix in norm]
                            if len(hits) == 1:
                                row['excerpt'] = clip_excerpt(lines[hits[0] - 1])
                            break
                if len(hits) != 1:
                    raise ValueError(f'Could not uniquely repin {source["id"]} {file}:{row["line"]} hits={hits}')
                new_line = hits[0]
                if new_line != row['line']:
                    moved += 1
                row['line'] = new_line
                new_url = f'{PR_PREFIX}{commit}/{file}#L{new_line}'
                row['url'] = new_url
                remapped[old_url] = new_url
    return remapped, total, moved


def apply_existing_updates(registry: dict, artwork: dict, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    asset_by_id = {a['sourceId']: a for a in artwork['assets']}
    updated = {}
    for spec in EXISTING_UPDATES:
        sid = spec['id']
        source = by_id[sid]
        use = next((u for u in source['uses'] if u['plugin'] == PR_PLUGIN), None)
        if use is None:
            use = dict(plugin=PR_PLUGIN, role=spec['role'], evidence=[])
            source['uses'].append(use)
        existing_urls = {row['url'] for row in use['evidence']}
        added = 0
        for file, needle in spec['cites']:
            row = find_single_line(read_lines, PR_PREFIX, commit, file, needle, sid)
            if row['url'] not in existing_urls:
                use['evidence'].append(row)
                existing_urls.add(row['url'])
                added += 1
        note_append = spec.get('note_append')
        if note_append and note_append.strip() not in source.get('note', ''):
            source['note'] = (source.get('note', '').rstrip() + note_append).strip()
        if sid in asset_by_id:
            # Update current evidence pointers ONLY; never rewrite immutable generationEvidenceUrls.
            all_urls = [row['url'] for u in source['uses'] for row in u['evidence']]
            asset_by_id[sid]['evidenceUrls'] = list(all_urls)
            asset_by_id[sid]['currentEvidenceUrls'] = list(all_urls)
        updated[sid] = added
    return updated


def add_new_sources(registry: dict, commit: str, read_lines) -> dict:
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
        evidence = [find_single_line(read_lines, PR_PREFIX, commit, f, n, sid) for f, n in spec['cites']]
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
            uses=[dict(plugin=PR_PLUGIN, role=spec['role'], evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, artwork: dict, pr_commit: str, pr_read_lines) -> dict:
    pr_snap = registry['snapshots'][PR_PLUGIN]
    if (pr_snap['version'], pr_snap['commit']) != (PR_PRIOR_VERSION, PR_PRIOR_COMMIT):
        raise ValueError(f'Expected {PR_PLUGIN} {PR_PRIOR_VERSION} ({PR_PRIOR_COMMIT}), got {pr_snap}')

    pr_map, rebound, moved = repin_plugin_citations(registry, pr_commit, pr_read_lines)
    for asset in artwork['assets']:
        for field in ('evidenceUrls', 'currentEvidenceUrls'):
            if field in asset:
                asset[field] = [pr_map.get(url, url) if url.startswith(PR_PREFIX) else url for url in asset[field]]

    updated = apply_existing_updates(registry, artwork, pr_commit, pr_read_lines)
    added = add_new_sources(registry, pr_commit, pr_read_lines)

    pr_snap.update(
        version=PR_TAG,
        commit=pr_commit,
        url=f'https://github.com/Technoetic/{PR_PLUGIN}/tree/{pr_commit}',
    )
    now = datetime.now(timezone.utc).isoformat()
    registry['updatedAt'] = now
    artwork['updatedAt'] = now

    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(rebound=rebound, moved=moved, updated=updated, added=added, total_merged=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pr-repo', type=Path, required=True)
    parser.add_argument('--pr-commit', required=True)
    parser.add_argument('--public-ref', default=f'refs/tags/{PR_TAG}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    if not re.fullmatch(r'[a-f0-9]{40}', args.pr_commit):
        parser.error('Expected full 40-char commit SHA')

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.pr_repo), *parts]).decode('utf-8')

    resolved = git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip()
    if resolved != args.pr_commit:
        parser.error(f'{args.public_ref} resolved to {resolved}, expected {args.pr_commit}')

    @cache
    def pr_lines(file: str) -> list[str]:
        return git('show', f'{args.pr_commit}:{file}').split('\n')

    registry = json.loads((ROOT / REGISTRY).read_text(encoding='utf-8'))
    artwork = json.loads((ROOT / ARTWORK).read_text(encoding='utf-8'))
    report = prepare(registry, artwork, args.pr_commit, pr_lines)

    if args.apply:
        (ROOT / REGISTRY).write_text(
            json.dumps(registry, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
            newline='\n',
        )
        (ROOT / ARTWORK).write_text(
            json.dumps(artwork, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
            newline='\n',
        )
        build_catalog_files(ROOT)

    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
