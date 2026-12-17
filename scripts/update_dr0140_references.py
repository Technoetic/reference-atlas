"""Pin agentic-vault-decision-router v0.14.0 in Reference Atlas.

Repins every existing agentic-vault-decision-router citation from v0.13.0 to the
published v0.14.0 commit, appends the v0.14.0 BioQ documentation use to the
existing BioQ source, and registers the five papers first cited in v0.14.0
(docs/references.md and docs/deviations.md section 9): Conformal Arbitrage
(arXiv:2506.00911), C3PO (arXiv:2511.07396), Ranking Beyond Retrieval
(arXiv:2612.06553), ToolQP / Beyond Single-Shot (arXiv:2601.07782) and the
Galaxy Morphology OOD detection paper (arXiv:2608.16654).
Writes through sync_releases.publish, which stages the registry, refreshes
artwork evidence links and rebuilds both exports atomically.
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
from reference_identity import canonical_key, validate_catalog  # noqa: E402
import sync_releases  # noqa: E402

REGISTRY = Path('data/registry.source.json')

PLUGIN = 'agentic-vault-decision-router'
PREFIX = f'https://github.com/Technoetic/{PLUGIN}/blob/'
PRIOR_VERSION = 'v0.13.0'
PRIOR_COMMIT = '0e7ffc98e79afed364adbaff1eb764a8b5b15ca2'
TAG = 'v0.14.0'

EXISTING_UPDATES = [
    {
        'id': 'url:https://bioq.bio/docs',
        'role': 'reference',
        'cites': [
            ('docs/references.md', 'BioQ API documentation: `potency_model` familiarity stratification'),
            ('docs/deviations.md', '### BioQ API documentation: `potency_model` familiarity stratification'),
        ],
        'note_append': (
            ' Agentic Vault Decision Router v0.14.0 cites the same documentation for design background on '
            'per-tier reporting: fit_profile --tiers applies the potency_model familiarity stratification to '
            'error rate, Brier, ECE and net benefit, and evaluate --tool-retrieval runs a seeded permutation '
            'null (cell_neighbour convention) over the hybrid-case fixture. Nothing calls BioQ at run time.'
        ),
    },
]

NEW_SOURCES = [
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Conformal Arbitrage: Risk-Controlled Balancing of Competing Objectives in Language Models',
        'url': 'https://arxiv.org/abs/2506.00911',
        'other_urls': [],
        'year': 2025,
        'aliases': ['Conformal Arbitrage'],
        'tags': ['판단 모델', '신뢰성', '라우팅', '검증'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2506.00911'),
            ('docs/deviations.md', '### [Conformal Arbitrage: Risk-Controlled Balancing'),
        ],
        'note': (
            'A post-hoc conformal risk control threshold that mediates between a primary model and a more '
            'conservative guardian under a user-specified quota on undesirable events (Overman & Bayati, '
            'arXiv:2506.00911, 2025). Agentic Vault Decision Router v0.14.0 partially adopts the gate shape: '
            'opt-in calibration.arbitrage_gate escalates a first judgment when its Venn-Abers interval is '
            'wider than max_width or its lower bound p0 is below min_p0, inside the existing escalation '
            'budget, in decision_router/calibration.py (arbitrage_decision, venn_abers_lookup) and router.py. '
            'The paper\'s quota calibration and its accuracy claims are not implemented or claimed.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': ('C3PO: Optimized Large Language Model Cascades with Probabilistic Cost Constraints '
                  'for Reasoning'),
        'url': 'https://arxiv.org/abs/2511.07396',
        'other_urls': [],
        'year': 2025,
        'aliases': ['C3PO', 'Cost Controlled Cascaded Prediction Optimization'],
        'tags': ['라우팅', '검증', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2511.07396'),
            ('docs/deviations.md', '### [C3PO: Optimized Large Language Model Cascades'),
        ],
        'note': (
            'Self-supervised LLM cascade optimization that bounds the probability of exceeding an inference '
            'cost budget with conformal prediction, needing only unlabeled model outputs (Valkanas et al., '
            'arXiv:2511.07396, 2025). Agentic Vault Decision Router v0.14.0 partially adopts the unlabeled '
            'budget search: opt-in certify --unlabeled-budget RATE grid-searches an escalation threshold '
            'from unlabeled (s_jev, s_gemini, agreed) logs under an escalation-rate budget and reports '
            'guarantee: none, in decision_router/calibration.py (unlabeled_budget_search). The paper\'s '
            'conformal cost guarantee and benchmark results are not reproduced or claimed.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': ('Ranking Beyond Retrieval: Bounded Personalization, LLM Reranking and Exact-Name '
                  'Resolution for Enterprise MCP Tool Discovery'),
        'url': 'https://arxiv.org/abs/2612.06553',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Ranking Beyond Retrieval', 'Bounded Personalization'],
        'tags': ['도구 검색', '라우팅', '평가·테스트', '에이전트'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2612.06553'),
            ('docs/deviations.md', '### [Ranking Beyond Retrieval: Bounded Personalization'),
        ],
        'note': (
            'Production MCP gateway study reporting that a bounded usage boost (retrieval top 20, capped at '
            '6% of the best fused score) and exact-name resolution raise tool hit rate where an unbounded '
            'personalization boost had pushed habitual tools above the correct one (Saha, Arulmozhi & '
            'Manoharan, arXiv:2612.06553, 2026). Agentic Vault Decision Router v0.14.0 partially adopts the '
            'bounded boost and exact-name fast path as opt-in settings in decision_router/catalog.py '
            '(apply_usage_boost, match_exact_names) with a report-only catalog_digest; the reported hit-rate '
            'gains, LLM predicate reranking and byte-identical description guarantee are not implemented here.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Beyond Single-Shot: Multi-step Tool Retrieval via Query Planning',
        'url': 'https://arxiv.org/abs/2601.07782',
        'other_urls': [],
        'year': 2026,
        'aliases': ['ToolQP', 'Beyond Single-Shot'],
        'tags': ['도구 검색', '메모리·검색', '라우팅'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2601.07782'),
            ('docs/deviations.md', '### [Beyond Single-Shot: Multi-step Tool Retrieval'),
        ],
        'note': (
            'ToolQP models tool retrieval as iterative query planning, decomposing an instruction into '
            'sub-tasks whose queries are matched against the retriever and trained with verifiable rewards '
            '(Fang & Glass, arXiv:2601.07782, 2026). Agentic Vault Decision Router v0.14.0 partially adopts '
            'only the fusion and evaluation parts: opt-in fusion: "peak" orders candidates by each tool\'s '
            'best rank across the dense and BM25 lists, and evaluate --tool-retrieval adds a seeded '
            'permutation null baseline, in decision_router/catalog.py (peak_rank_fusion, fusion_order_scores) '
            'and evaluate.py. Multi-step query planning and RLVR training are not implemented.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Galaxy Morphology Classification: Uncertainty Modeling and Out of Distribution Detection',
        'url': 'https://arxiv.org/abs/2608.16654',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Galaxy Morphology Classification', 'IsoMaxPlus OOD detection'],
        'tags': ['도구 검색', '신뢰성', '검증'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2608.16654'),
            ('docs/deviations.md', '### [Galaxy Morphology Classification: Uncertainty Modeling'),
        ],
        'note': (
            'Galaxy morphology classification with IsoMaxPlus distance-based class representations for '
            'out-of-distribution detection plus Monte Carlo dropout for calibration, found through the AstroQ '
            'literature index (Prakash, Desai & Srijith, Astronomy & Computing, arXiv:2608.16654, 2026). '
            'Agentic Vault Decision Router v0.14.0 partially adopts the density idea only: a k-NN cosine '
            'density d_knn over vectors already computed classifies tool queries as familiar / related / '
            'novel / unknown with no extra API call, and opt-in ood_escalate abstains on novel inputs, in '
            'decision_router/catalog.py (knn_density, classify_familiarity) and router.py. No model was '
            'trained with IsoMaxPlus and the paper\'s TNR/ECE figures are not claimed.'
        ),
    },
]


def excerpt(line: str, limit: int = 215) -> str:
    text = ' '.join(line.strip().split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str, label: str) -> dict:
    lines = read_lines(file)
    hits = [i for i, line in enumerate(lines, 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'{label}: expected 1 line matching {needle!r} in {file}, found {hits}')
    line_no = hits[0]
    return dict(
        file=file,
        line=line_no,
        excerpt=excerpt(lines[line_no - 1]),
        url=f'{PREFIX}{commit}/{file}#L{line_no}',
    )


def repin(registry: dict, commit: str, old_lines, new_lines) -> dict:
    moved = unchanged = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for row in use['evidence']:
                if row.get('historical'):
                    continue
                file, old_no = row['file'], row['line']
                old_text = old_lines(file)[old_no - 1]
                cur = new_lines(file)
                hits = [i for i, line in enumerate(cur, 1) if line == old_text]
                if len(hits) != 1:
                    raise ValueError(f'{source["id"]}: {file}#L{old_no} matched {hits} lines')
                new_no = hits[0]
                if new_no == old_no:
                    unchanged += 1
                else:
                    moved += 1
                row['line'] = new_no
                row['excerpt'] = excerpt(cur[new_no - 1])
                row['url'] = f'{PREFIX}{commit}/{file}#L{new_no}'
    return dict(moved=moved, unchanged=unchanged)


def apply_existing_updates(registry: dict, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    updated = {}
    for spec in EXISTING_UPDATES:
        source = by_id.get(spec['id'])
        if source is None:
            raise ValueError(f'Missing existing source {spec["id"]}')
        evidence = [find_single_line(read_lines, commit, f, n, spec['id']) for f, n in spec['cites']]
        use = next((u for u in source['uses'] if u['plugin'] == PLUGIN), None)
        if use is None:
            source['uses'].append(dict(plugin=PLUGIN, role=spec['role'], evidence=evidence))
        else:
            use['role'] = spec['role']
            seen = {(r['file'], r['line']) for r in use['evidence']}
            use['evidence'].extend(r for r in evidence if (r['file'], r['line']) not in seen)
        if spec.get('note_append') and spec['note_append'].strip() not in source.get('note', ''):
            source['note'] = source.get('note', '') + spec['note_append']
        updated[spec['id']] = len(evidence)
    return updated


def add_new_sources(registry: dict, commit: str, read_lines) -> dict:
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s['keys']}
    added = {}
    for spec in NEW_SOURCES:
        keys = []
        for address in [spec['url'], *spec['other_urls']]:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'No canonical key for {address}')
            if ident['key'] not in keys:
                keys.append(ident['key'])
        sid = keys[0]
        if sid in existing_ids or any(k in existing_keys for k in keys):
            raise ValueError(f'Source or key already exists: {keys}')
        evidence = [find_single_line(read_lines, commit, f, n, sid) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            keys=keys, aliases=spec['aliases'], tags=spec['tags'], note=spec['note'],
            uses=[dict(plugin=PLUGIN, role=spec['role'], evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, commit: str, old_lines, new_lines) -> dict:
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected {PLUGIN} {PRIOR_VERSION} ({PRIOR_COMMIT}), got {snap}')
    report = dict(repin=repin(registry, commit, old_lines, new_lines))
    report['existing'] = apply_existing_updates(registry, commit, new_lines)
    report['new'] = add_new_sources(registry, commit, new_lines)
    snap.update(version=TAG, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    report['total_merged'] = len(merged)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dr-repo', type=Path, required=True)
    parser.add_argument('--dr-commit', required=True)
    parser.add_argument('--public-ref', default=f'refs/tags/{TAG}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{40}', args.dr_commit):
        parser.error('Expected full 40-char commit SHA')

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.dr_repo), *parts]).decode('utf-8')

    resolved = git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip()
    if resolved != args.dr_commit:
        parser.error(f'{args.public_ref} resolved to {resolved}, expected {args.dr_commit}')
    prior = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{PRIOR_VERSION}^{{commit}}').strip()
    if prior != PRIOR_COMMIT:
        parser.error(f'{PRIOR_VERSION} resolved to {prior}, expected {PRIOR_COMMIT}')

    @cache
    def lines_at(commit: str, file: str) -> list[str]:
        return git('show', f'{commit}:{file}').lstrip('\ufeff').split('\n')

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, args.dr_commit,
                     lambda f: lines_at(PRIOR_COMMIT, f), lambda f: lines_at(args.dr_commit, f))
    if args.apply:
        sync_releases.publish(ROOT, registry, original)
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
