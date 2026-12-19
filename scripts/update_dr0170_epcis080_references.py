"""Pin Decision Router v0.17.0 and EPCIS & CBV v0.8.0 in Reference Atlas.

Repins every existing decision-router citation from v0.16.0 to the published
v0.17.0 commit and every EPCIS citation from v0.7.0 to the published v0.8.0
commit, adds decision-router and epcis uses to the existing anthropics/via-align
source, and registers the Perplexity Hydra technical report and its public
repository first cited by both releases (docs/references.md and, for
decision-router, docs/deviations.md). Writes atomically via
sync_releases.publish.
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
    'decision-router': {
        'repo': 'decision-router',
        'prior_version': 'v0.16.0',
        'prior_commit': 'fb98af9f244b8580a02c7428bc2265266fd28843',
        'tag': 'v0.17.0',
        'commit': '1423ddbc090934c711edc1dc72956c6a18c73903',
    },
    'epcis': {
        'repo': 'EPCIS-CBV',
        'prior_version': 'v0.7.0',
        'prior_commit': 'd102aa993f8d60d86b72ee90d2f880173763b641',
        'tag': 'v0.8.0',
        'commit': '0573b06e0ca1066c677ff3bbf3b80a75ebc29119',
    },
}

VIA_ALIGN = {
    'id': 'github:anthropics/via-align',
    'tags': ['평가·테스트', '도구 검색', '제조 이력 추적'],
    'cites': {
        'decision-router': [
            ('docs/references.md', 'anthropics/via-align (Apache-2.0)'),
            ('docs/deviations.md', '### [anthropics/via-align (Apache-2.0)]'),
        ],
        'epcis': [
            ('docs/references.md', 'anthropics/via-align (Apache-2.0)'),
        ],
    },
    'note_append': (
        ' Decision Router v0.17.0 cites the README and METHODS.md as the pattern for opt-in '
        'tool-retrieval score_axes (relevance score beside length-adjusted z, disagreement warning and '
        'uncalibrated bands; the protein-scale 20/12 constants are not ported), tool_adjust third-party '
        'query -> neighbor -> hit vote with weaker-link strength and drop guards, content_key_order tie '
        'ordering and truncation monotonicity. EPCIS & CBV v0.8.0 cites the same README.md and METHODS.md '
        'for opt-in scoreAxes, 2-hop lotCooccurrence adjust, contentKeyOrder and truncationMonotonicity; '
        'C++/mkdssp/PDB/3D protein alignment is not ported.'
    ),
}

NEW_SOURCES = [
    {
        'url': 'https://r2cdn.perplexity.ai/research/perplexity-hydra-1.pdf',
        'kind': 'paper',
        'title': 'Hydra: Scaling Multi-Agent Reinforcement Learning for Research',
        'year': 2026,
        'aliases': [
            'Hydra: Scaling Multi-Agent Reinforcement Learning for Research',
            'Perplexity Hydra technical report',
            'Hydra (Perplexity Frontier Research)',
        ],
        'tags': ['라우팅', '제조 이력 추적', '평가·테스트'],
        'cites': {
            'decision-router': [
                ('docs/references.md', 'r2cdn.perplexity.ai/research/perplexity-hydra-1.pdf'),
                ('docs/deviations.md', '### [Hydra: Scaling Multi-Agent Reinforcement Learning for Research'),
            ],
            'epcis': [
                ('docs/references.md', 'r2cdn.perplexity.ai/research/perplexity-hydra-1.pdf'),
            ],
        },
        'note': (
            'Perplexity Frontier Research technical report by Gudibande et al. (PDF, last modified '
            '2026-12-16) on Hydra, an asynchronous multi-agent reinforcement learning system for '
            'research. Decision Router v0.17.0 takes router-sized patterns as opt-in features: '
            'bandit.reward_model "relative_usd_latency" normalises one USD cost scale and critical-path '
            'latency by the group mean (Eq.(2)/(4)/(5)) with a nonzero-group gate, zero-denominator skip '
            'and clamp01; a fixed failure_kind taxonomy excludes infra failures, trains policy failures as '
            'reward 0 and treats not_an_outcome rows as neither; evaluate/monitor report an error-as-zero '
            'view and audit flags with denominator-preserving clean metrics. EPCIS & CBV v0.8.0 adopts only '
            'the pattern for opt-in lineageLeadTime (max over parallel branches, sum over serial), '
            'classify/hygiene/errorAsZero, leakageAudit clean metrics, source/advisory/summary envelope '
            'and budget milestones. Hydra MoE RL training, SDK, SPACE sandbox, QuickJS code mode and '
            'context compression are out of scope; no code or data is bundled.'
        ),
    },
    {
        'url': 'https://github.com/perplexityai/hydra',
        'kind': 'project',
        'title': 'perplexityai/hydra',
        'year': 2026,
        'aliases': ['perplexityai/hydra', 'Hydra repository', 'Hydra multi-agent RL repository'],
        'tags': ['라우팅', '에이전트', '제조 이력 추적'],
        'cites': {
            'decision-router': [
                ('docs/references.md', 'perplexityai/hydra (Apache-2.0)'),
            ],
            'epcis': [
                ('docs/references.md', 'perplexityai/hydra (Apache-2.0)'),
            ],
        },
        'note': (
            'Apache-2.0 public repository (created 2026-12-16) accompanying the Hydra technical report. '
            'Decision Router v0.17.0 cites src/step_budget.rs only as design background: the '
            '50/75/90/95% StepBudget reminders and FORCE_ANSWER are deferred to the roadmap, while '
            'PeerErrorKind::{Policy, Upstream, Infra} informed the fixed failure_kind vocabulary. '
            'EPCIS & CBV v0.8.0 adopts the step_budget.rs 50/75/90/95% milestones as report-only '
            'budgetMilestones metadata with BUDGET_MILESTONE_* warnings that do not change returned '
            'counts, truncation or exit codes. No upstream code or dependency is used.'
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


def add_via_align_use(plugin: str, registry: dict, commit: str, read_lines) -> dict:
    source = next((s for s in registry['sources'] if s['id'] == VIA_ALIGN['id']), None)
    if source is None:
        raise ValueError(f'Missing existing source: {VIA_ALIGN["id"]}')
    for tag in VIA_ALIGN['tags']:
        if tag not in source['tags']:
            source['tags'].append(tag)
    rows = [find_single_line(read_lines, commit, f, n, plugin) for f, n in VIA_ALIGN['cites'][plugin]]
    use = next((u for u in source['uses'] if u['plugin'] == plugin), None)
    if use is None:
        source['uses'].append(dict(plugin=plugin, role='reference', evidence=rows))
    else:
        existing = {(r['file'], r['line'], r['url']) for r in use['evidence']}
        for row in rows:
            if (row['file'], row['line'], row['url']) not in existing:
                use['evidence'].append(row)
    if VIA_ALIGN['note_append'].strip() not in source['note']:
        source['note'] = source['note'].rstrip() + VIA_ALIGN['note_append']
    return dict(evidence=len(rows), plugins=[u['plugin'] for u in source['uses']])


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
            'via_align': add_via_align_use(plugin, registry, commits[plugin], new_lines),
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
    parser.add_argument('--dr-repo', type=Path, required=True)
    parser.add_argument('--epcis-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    repos = {'decision-router': args.dr_repo, 'epcis': args.epcis_repo}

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
