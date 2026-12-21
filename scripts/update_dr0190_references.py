"""Reproduce the v0.18.1 to v0.19.0 Decision Router update from its two public tags."""

import argparse
from functools import cache
import json
from pathlib import Path
import subprocess

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from sync_releases import publish
from update_dr0181_references import find_single_line, repin


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'decision-router'
BEFORE = ('v0.18.1', 'cb950e3e839f23a1c05dfdd44bd13e9d2cd117e3')
AFTER = ('v0.19.0', '6b79fe7ab6df6e408271f808f5a1a5d14ae1a1aa')
SHARED = {
    'github:astra-project/astra-spec',
    'github:cloudspannerecosystem/spannercg',
    'url:https://www.anthropic.com/research/progress-on-flashprove',
}
ADDITIONS = [
    {
        'title': "Physics First Exam: Can Frontier Agents Complete Foundational Physics Experiments?",
        'url': "https://arxiv.org/abs/2612.17605",
        'kind': 'paper', 'year': 2026, 'role': 'reference',
        'aliases': ["Physics First Exam","PFE","arXiv:2612.17605"],
        'tags': ["평가·테스트","에이전트","신뢰성"],
        'citations': [
            ('docs/references.md', '2612.17605'),
            ('docs/deviations.md', '### Physics First Exam budget protocol'),
            ('decision_router/evidence.py', 'def budget_sweep('),
        ],
        'note': "Decision Router v0.19.0 holds budgets and grading criteria fixed across case orders and cache conditions. A failed or ungraded trial remains visible in the planned count. The 13 inputs are offline routing fixtures.",
    },
    {
        'title': "ASTRA specification for inspectable, reproducible AI-assisted science",
        'url': "https://github.com/astra-project/astra-spec",
        'kind': 'project', 'year': 2026, 'role': 'reference',
        'aliases': ["ASTRA specification","astra-project/astra-spec","ASTRA Spec"],
        'tags': ["표준","평가·테스트","검증"],
        'citations': [
            ('docs/references.md', 'astra-project/astra-spec'),
            ('docs/deviations.md', '### ASTRA evidence and alternatives'),
            ('decision_router/evidence.py', 'def compare_inputs('),
        ],
        'note': "Decision Router v0.19.0 links public case results to inputs, budgets, exclusions and summaries. Local configurations can be compared without disclosing any text or content hashes. The JSON report has its own schema.",
    },
    {
        'title': "Spanner Code Graph",
        'url': "https://github.com/cloudspannerecosystem/spannercg",
        'kind': 'project', 'year': 2026, 'role': 'reference',
        'aliases': ["SpannerCG","cloudspannerecosystem/spannercg"],
        'tags': ["도구 검색","라우팅","에이전트"],
        'citations': [
            ('docs/references.md', 'cloudspannerecosystem/spannercg'),
            ('docs/deviations.md', '### SpannerCG navigation'),
            ('decision_router/code_search.py', 'def match('),
        ],
        'note': "Decision Router v0.19.0 can reserve a candidate for a registered definition, caller, callee, impact or dependency tool. The optional generic mapping supports a single explore tool. The host declares index freshness and executes tools.",
    },
    {
        'title': "Cut AI coding agent token costs with code graphs on Spanner",
        'url': "https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner",
        'kind': 'article', 'year': 2026, 'role': 'reference',
        'aliases': ["Reduce your AI spend and accelerate coding agent development with Spanner Graph","Google Cloud code graph comparison"],
        'tags': ["도구 검색","평가·테스트","에이전트"],
        'citations': [
            ('docs/references.md', 'cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner'),
            ('docs/deviations.md', '### Google Cloud task comparisons'),
            ('decision_router/evidence.py', 'def task_costs('),
        ],
        'note': "Google Cloud compared code search workflows. Decision Router v0.19.0 reports host-measured calls, tokens, elapsed time and optional cost per successful task. Total costs include failures, setup and refresh when supplied. No provider savings figure is assumed.",
    },
    {
        'title': "Progress on FlashProve: New features and improved efficiency",
        'url': "https://www.anthropic.com/research/progress-on-flashprove",
        'kind': 'article', 'year': 2026, 'role': 'background',
        'aliases': ["Anthropic FlashProve progress","Progress on FlashProve"],
        'tags': ["검증","신뢰성","판단 모델"],
        'citations': [
            ('docs/references.md', 'progress-on-flashprove'),
            ('docs/deviations.md', '### FlashProve verification scope'),
            ('decision_router/router.py', 'def _verification_line('),
        ],
        'note': "Background for the optional verification summary in Decision Router v0.19.0. Model identifier checks and judgment arbitration are reported separately. Inference proofs are not checked and task grading stays with the host.",
    },
]


def prepare(registry, lines_at):
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != BEFORE:
        raise ValueError('Expected the published v0.18.1 Decision Router snapshot')
    tag, sha = AFTER
    updated = lines_at(sha)
    counts = repin(PLUGIN, registry, sha, lines_at(BEFORE[1]), updated)
    keys = {key for source in registry['sources'] for key in source['keys']}
    existing = {s['id']: s for s in registry['sources']}
    added, shared = [], []
    for spec in ADDITIONS:
        key = canonical_key(spec['url'])['key']
        if key.startswith('name:') or (key in keys and key not in SHARED):
            raise ValueError(f'Invalid or duplicate canonical identity: {key}')
        evidence = [find_single_line(updated, sha, path, anchor, PLUGIN)
                    for path, anchor in spec['citations']]
        use = {'plugin': PLUGIN, 'role': spec['role'], 'evidence': evidence}
        if key in SHARED:
            # Preserve the source identity, original artwork and EPCIS evidence.
            source = existing.get(key)
            if (source is None or source['kind'] != spec['kind']
                    or [entry['plugin'] for entry in source['uses']] != ['epcis']):
                raise ValueError(f'Unexpected prior uses for {key}')
            source['uses'].append(use)
            source['note'] += ' ' + spec['note']
            for field in ('tags', 'aliases'):
                source[field] = list(dict.fromkeys(source[field] + spec[field]))
            shared.append(key)
            continue
        public = {field: spec[field] for field in ('url', 'kind', 'title', 'aliases', 'note', 'tags', 'year')}
        registry['sources'].append({
            **public, 'id': key, 'keys': [key],
            'uses': [use],
        })
        added.append(key)
        keys.add(key)
    snap.update(version=tag, commit=sha, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{sha}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return {'repinned': counts, 'added': added, 'shared': shared, 'audited': len(merged)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dr-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.dr_repo), *parts]).decode('utf-8-sig')

    for tag, commit in (BEFORE, AFTER):
        if git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip() != commit:
            parser.error(f'Unexpected public release commit for {tag}')

    @cache
    def lines(sha, path):
        return git('show', f'{sha}:{path}').splitlines()

    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, lambda sha: lambda path: lines(sha, path))
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps({**report, 'applied': args.apply}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
