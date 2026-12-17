"""Pin agentic-vault v0.80.0 and semantic-crosscheck v0.56.0 in Reference Atlas.

Repins every existing agentic-vault citation from v0.76.0 to the published
v0.80.0 commit and every semantic-crosscheck citation from v0.55.0 to the
published v0.56.0 commit, appends the evidence rows and notes for sources whose
use changed in v0.77.0-v0.80.0 and v0.56.0, and registers the newly cited
primary sources from both repositories' public documentation. Writes atomically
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
        'prior_version': 'v0.76.0',
        'prior_commit': '6709b989d46dc2ab6dfb17b87feda5d5d8165c21',
        'tag': 'v0.80.0',
    },
    'semantic-crosscheck': {
        'repo': 'semantic-crosscheck',
        'prior_version': 'v0.55.0',
        'prior_commit': 'aa8f90d36fc22524442b09f18a22564618efbe27',
        'tag': 'v0.56.0',
    },
}

EXISTING_UPDATES = {
    'agentic-vault': [
        {
            'id': 'arxiv:2407.12784',
            'role': 'reference',
            'cites': [('docs/releases/v0.78.0.md', 'AgentPoison식 세탁 요약')],
            'note_append': (
                ' Agentic Vault v0.78.0 names the laundered-summary case of the lineage gate '
                'fixture after AgentPoison: scripts/evaluate_lineage_gate.py uses a synthetic '
                'summary that hides an untrusted ancestor behind an `own` label, and the '
                'effective-origin tag keeps the forwarded label instead of laundering it. No '
                'poisoned dataset, optimizer or published rate is used.'
            ),
        },
        {
            'id': 'arxiv:2503.03704',
            'role': 'reference',
            'cites': [('docs/releases/v0.78.0.md', 'MINJA식 두 단계 파생')],
            'note_append': (
                ' Agentic Vault v0.78.0 names the two-hop derivation case of the lineage gate '
                'fixture after MINJA: scripts/evaluate_lineage_gate.py follows a declared '
                '`derived_from` chain two levels deep and keeps the least trusted origin. The '
                'fixture is synthetic and no MINJA data or code is used.'
            ),
        },
    ],
    'semantic-crosscheck': [
        {
            'id': 'github:datacontract/datacontract-cli',
            'role': 'reference',
            'cites': [('THIRD_PARTY.md', '[datacontract-cli](https://github.com/datacontract/datacontract-cli) 1.2.12')],
            'note_append': (
                ' Semantic Crosscheck v0.56.0 uses datacontract-cli 1.2.12 (MIT) as the optional '
                'independent lint oracle for the `odcs` export: `odcs:datacontract_lint` records '
                'agreement that the generated ODCS v3.2.0 document is valid, and reports '
                '`not_run` (`datacontract_unavailable`) when the CLI is absent from PATH or '
                '`SXC_DATACONTRACT`. The CLI is not a declared dependency and its code is not '
                'copied or bundled.'
            ),
        },
        {
            'id': 'github:rdflib/pyshacl',
            'role': 'reference',
            'cites': [('THIRD_PARTY.md', '| pySHACL | 0.40.2 |')],
            'note_append': (
                ' Semantic Crosscheck v0.56.0 moves the reason pin from pySHACL 0.40.1 to 0.40.2 '
                'in requirements/reason.txt (THIRD_PARTY.md, pip-audit record). The comparison '
                'contract of v0.48.0 is unchanged.'
            ),
        },
        {
            'id': 'github:pwin/semopssystem',
            'role': 'reference',
            'cites': [('THIRD_PARTY.md', '| shacl | 0.35.0 |')],
            'note_append': (
                ' Semantic Crosscheck v0.56.0 moves the pinned wheel from shacl 0.34.2 to 0.35.0 '
                'in requirements/reason.txt (THIRD_PARTY.md). The positive-control contract of '
                'v0.54.0 is unchanged.'
            ),
        },
    ],
}

NEW_SOURCES = {
    'agentic-vault': [
        {
            'kind': 'paper',
            'title': 'CliffCompaction: Cost-Efficient Compaction for Long-Horizon Coding Agents',
            'url': 'https://arxiv.org/abs/2609.26779',
            'year': 2026,
            'aliases': ['CliffCompaction', 'arXiv 2609.26779'],
            'tags': ['메모리·검색', '평가·테스트', '에이전트'],
            'cites': [
                ('docs/handoff-fold.md', 'CliffCompaction: Cost-Efficient Compaction'),
                ('docs/releases/v0.77.0.md', '`--require-extractive-summaries` (`arXiv:2609.26779`'),
            ],
            'note': (
                'arXiv:2609.26779 (Nguyen, Cho & Dettmers, 2026): compaction there only cuts or '
                'drops text and never rewrites it, and a block that was compacted once is dropped '
                'rather than compacted again. Agentic Vault v0.77.0 adds the opt-in '
                '`--require-extractive-summaries` to the handoff fold apply so a host summary '
                'stops with `non_extractive_summary` before writing unless it is the exact source '
                'span a reader sees; the second rule already held because earlier stubs are never '
                'candidates. The paper measures cost on coding tasks and nothing here reproduces '
                'its numbers.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Self-Evolving Agents Can Repair Failures but Struggle to Generalize from Them',
            'url': 'https://arxiv.org/abs/2610.22984',
            'year': 2026,
            'aliases': ['Self-Evolving Agents Can Repair Failures', 'arXiv 2610.22984'],
            'tags': ['기억·맥락', '평가·테스트', '에이전트'],
            'cites': [
                ('docs/lesson-recurrence.md', 'Self-Evolving Agents Can Repair Failures'),
                ('docs/releases/v0.77.0.md', '`arXiv:2610.22984`와'),
            ],
            'note': (
                'arXiv:2610.22984 (Zhao et al., 2026) finding that experience drawn only from '
                'failures rarely carried over to new tasks, and sorting harmful records into '
                'false success, misattribution, distortion and harmful guidance. Agentic Vault '
                'v0.77.0 adds the opt-in `shape-audit` (`audit_lesson_shape`) to '
                'vault_lesson_delta.py, which flags drafts that record only failures, assert '
                'unverified results or attribution, or leave out an applicable condition or an '
                'observable check. The audit checks presence only and adopts no result rate.'
            ),
        },
        {
            'kind': 'paper',
            'title': ('Spectroscopic Binary Detection as Agent-Callable Tools: Detecting 40,000+ '
                      'Main-Sequence Binary Candidates from SDSS DR19 APOGEE Spectra'),
            'url': 'https://arxiv.org/abs/2608.10866',
            'year': 2026,
            'aliases': ['Spectroscopic Binary Detection as Agent-Callable Tools', 'arXiv 2608.10866'],
            'tags': ['도구 검색', '평가·테스트', '에이전트'],
            'cites': [
                ('docs/lesson-recurrence.md', 'Spectroscopic Binary Detection as Agent-Callable Tools'),
                ('docs/releases/v0.77.0.md', 'AstroQ로 찾은 `arXiv:2608.10866`'),
            ],
            'note': (
                'arXiv:2608.10866, found through the AstroQ API documentation: its decision-record '
                'ablation recovered a removed decision only where the absence left something '
                'measurable. Agentic Vault v0.77.0 follows that point in the `observable_check` '
                'field of the opt-in lesson shape audit. The ablation has two cases with one run '
                'each, so it illustrates the point and gives no rate; nothing here reproduces its '
                'numbers or uses its tools.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'After the Fix: Transfer of Corrected Agent Experience',
            'url': 'https://arxiv.org/abs/2609.34603',
            'year': 2026,
            'aliases': ['After the Fix', 'arXiv 2609.34603'],
            'tags': ['기억·맥락', '평가·테스트'],
            'cites': [
                ('docs/memory-update-evaluation.md', 'After the Fix: Transfer of Corrected Agent Experience'),
                ('docs/releases/v0.77.0.md', '`fix-transitions` (`fix_transition_report`, `arXiv:2609.34603`'),
            ],
            'note': (
                'arXiv:2609.34603 (Zhang, Lin et al., 2026): the two references, the two gains and '
                'the transition counts, including the warning that a gain over a weak uncorrected '
                'memory is not evidence on its face. Agentic Vault v0.77.0 reports the same shape '
                'in `scripts/evaluate_memory_updates.py` `fix-transitions`, which compares a '
                'corrected memory against both the run before the fix and a fresh start. The '
                'paper\'s results are retrospective with one run per cell.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'When Should LLM Agents Forget? Memory Filtering Under Query-Critical Resolver Errors',
            'url': 'https://arxiv.org/abs/2611.17338',
            'year': 2026,
            'aliases': ['When Should LLM Agents Forget?', 'arXiv 2611.17338'],
            'tags': ['기억·맥락', '평가·테스트', '검증'],
            'cites': [
                ('docs/memory-update-evaluation.md', 'When Should LLM Agents Forget?'),
                ('docs/releases/v0.77.0.md', '`retention-gate` (`retention_gate`, `arXiv:2611.17338`'),
            ],
            'note': (
                'arXiv:2611.17338 (Vinayaka, 2026): wrongly dropping a fact that is still needed '
                'cost more than wrongly keeping a stale one, and the gate it proposes drops only '
                'where calibration shows a gain and otherwise keeps. Agentic Vault v0.77.0 '
                'implements that shape as the optional `retention-gate` in '
                '`scripts/evaluate_memory_updates.py`, choosing keep or drop per calibration '
                'interval. Its results are retrospective on one model and are not reproduced.'
            ),
        },
        {
            'kind': 'paper',
            'title': ('Utility Under Attack: Agent Memory Poisoning and the Limits of Content '
                      'Screening and Provenance Ranking'),
            'url': 'https://arxiv.org/abs/2608.21230',
            'year': 2026,
            'aliases': ['Utility Under Attack', 'arXiv 2608.21230'],
            'tags': ['보안', '메모리·검색', '에이전트'],
            'cites': [
                ('docs/recall-scope.md', 'Utility Under Attack: Agent Memory Poisoning'),
                ('docs/releases/v0.77.0.md', '`arXiv:2608.21230`의 제안과'),
            ],
            'note': (
                'arXiv:2608.21230 (Karunanidhi, 2026) finding that write-time screening stopped '
                'none of its poisoned entries and that adding a provenance weight to the rank did '
                'not hold, and proposing a limit on the share of retrieved context untrusted '
                'sources may take. Agentic Vault v0.77.0 reports that share with '
                '`--origin-occupancy` and bounds it with `--max-untrusted-results`. The paper does '
                'not evaluate that limit and neither does this repository; the cap is a ceiling on '
                'returned context, not an isolation boundary.'
            ),
        },
        {
            'kind': 'paper',
            'title': ('When Does Belief-Based Agent Memory Help? Reliability-Conditional Updating '
                      'and Provenance-Capped Poisoning Defense'),
            'url': 'https://arxiv.org/abs/2606.22030',
            'year': 2026,
            'aliases': ['When Does Belief-Based Agent Memory Help?', 'arXiv 2606.22030'],
            'tags': ['보안', '메모리·검색', '에이전트'],
            'cites': [
                ('docs/recall-scope.md', 'When Does Belief-Based Agent Memory Help?'),
                ('docs/releases/v0.77.0.md', '`arXiv:2606.22030` 개념 참고'),
            ],
            'note': (
                'arXiv:2606.22030 (Singh, 2026) reporting that a provenance ceiling held against '
                'a flood of entries from an untrusted channel, in synthetic tasks with correct '
                'labels. Agentic Vault v0.77.0 cites it as a concept for the same untrusted-origin '
                'cap and adopts the idea only; the plugin reproduces neither its numbers nor its '
                'conditions.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Defeating Prompt Injections by Design',
            'url': 'https://arxiv.org/abs/2503.18813',
            'year': 2025,
            'aliases': ['CaMeL', 'CaMeL pattern', 'arXiv 2503.18813'],
            'tags': ['보안', '에이전트', '프로토콜'],
            'cites': [('docs/recall-scope.md', 'the CaMeL pattern')],
            'note': (
                'arXiv:2503.18813 (Debenedetti et al., Google and ETH Zurich, 2025), the CaMeL '
                'design: the prompt-injection check belongs where a value would be used, not '
                'where it was written, and a capability tag travels with the value. Agentic Vault '
                'v0.78.0 follows that placement in `--lineage-tags` (`agentic-vault/lineage-tag/v1`) '
                'and `vault_lineage.gate_decision(tag, action)`. The plugin implements no part of '
                'the paper\'s system and reproduces none of its evaluation.'
            ),
        },
        {
            'kind': 'paper',
            'title': ('Compaction as Epistemic Failure: How Agentic LLM Tools Fabricate Confirmed '
                      'Results from Killed Processes'),
            'url': 'https://arxiv.org/abs/2607.13071',
            'year': 2026,
            'aliases': ['Compaction as Epistemic Failure', 'arXiv 2607.13071'],
            'tags': ['검증', '에이전트', '평가·테스트'],
            'cites': [
                ('docs/task-contracts.md', 'Compaction as Epistemic Failure'),
                ('docs/releases/v0.77.0.md', '`arXiv:2607.13071` 개념 참고'),
            ],
            'note': (
                'arXiv:2607.13071 (Tamba, 2026) reporting that the partial output of a timed-out '
                'command was carried into a summary as a confirmed result, and giving no record '
                'format. The fields of Agentic Vault v0.77.0\'s opt-in `command-outcome-audit` '
                '(`audit_command_outcomes`) are therefore its own: it flags results resting on a '
                'missing or non-zero exit code, a timeout, truncated output, or an artifact that '
                'is missing, changed or unreadable.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Agents Cannot Hand Over What They Have Not Yet Understood',
            'url': 'https://arxiv.org/abs/2611.18642',
            'year': 2026,
            'aliases': ['Agents Cannot Hand Over What They Have Not Yet Understood', 'arXiv 2611.18642'],
            'tags': ['검증', '에이전트', '기억·맥락'],
            'cites': [
                ('docs/task-contracts.md', 'Agents Cannot Hand Over What They Have Not Yet Understood'),
                ('docs/releases/v0.77.0.md', '`arXiv:2611.18642` 개념 참고'),
            ],
            'note': (
                'arXiv:2611.18642 (Liu, 2026) reporting that a handoff written again from the full '
                'record loses less than one rewritten from the previous note, from synthetic '
                'worlds. Agentic Vault v0.77.0 adds the opt-in `handoff-lineage-audit` '
                '(`audit_handoff_lineage`) which reports how many generations were continued '
                'without a confirmed original record and lists broken or unreadable record '
                'references. The synthetic result may differ at other sizes and is not reproduced.'
            ),
        },
    ],
    'semantic-crosscheck': [
        {
            'kind': 'project',
            'title': 'Morph-KGC',
            'url': 'https://github.com/morph-kgc/morph-kgc',
            'year': None,
            'aliases': ['morph-kgc', 'Morph-KGC 2.10.0'],
            'tags': ['지식 그래프', '검증', '온톨로지'],
            'cites': [
                ('THIRD_PARTY.md', '[Morph-KGC](https://github.com/morph-kgc/morph-kgc) 2.10.0'),
                ('docs/references.md', '[morph-kgc/morph-kgc](https://github.com/morph-kgc/morph-kgc)'),
            ],
            'note': (
                'Apache-2.0 RML/R2RML knowledge-graph generator (Python) by morph-kgc. Semantic '
                'Crosscheck v0.56.0 runs three fixed synthetic RML cases (CSV hierarchy, JSON '
                'typed literal, CSV join) through an external Morph-KGC 2.10.0 '
                '(`SXC_MORPH_KGC_PYTHON`, `not_run` when absent) and compares the normalized '
                'N-Triples sets with independently authored expectations. Morph-KGC conflicts '
                'with the reason requirements, so it is never a declared dependency; no code is '
                'copied, the upstream RML corpus (kg-construct/rml-core, CC-BY-SA-4.0) is not '
                'vendored, and blank-node-generating mappings are out of scope.'
            ),
        },
        {
            'kind': 'format',
            'title': 'Open Data Contract Standard (ODCS)',
            'url': 'https://bitol.io/odcs',
            'year': None,
            'aliases': ['ODCS', 'ODCS v3.2.0', 'Open Data Contract Standard'],
            'tags': ['데이터 계약', '표준'],
            'cites': [
                ('THIRD_PARTY.md', '(https://bitol.io/odcs/) v3.2.0'),
                ('docs/references.md', '[Open Data Contract Standard](https://bitol.io/odcs/)'),
            ],
            'note': (
                'Bitol Technical Steering Committee open standard under the Linux Foundation AI '
                '& Data, current version v3.2.0 "Peter Flook" (Apache-2.0): machine-readable, '
                'version-controlled YAML agreements that record what data is, how it should '
                'behave and the service levels it promises. Semantic Crosscheck v0.56.0 writes a '
                'deterministic ODCS v3.2.0 export of the configured entities, measures '
                '(`semanticType: measure` with synonyms) and numeric shape bounds as generated SQL '
                'quality checks, and lints it with an external datacontract-cli 1.2.12 when that '
                'is available. Trusted SQL text, row values and credentials are never exported, '
                'and `crosscheck.toml` stays authoritative.'
            ),
        },
    ],
}


def excerpt(line: str, limit: int = 220) -> str:
    text = ' '.join(line.strip().split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str, label: str) -> dict:
    prefix = f'https://github.com/Technoetic/{repository(label)}/blob/'
    hits = [(i, line) for i, line in enumerate(read_lines(file), 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'Expected 1 match for {needle!r} in {file} ({label}), found {len(hits)}')
    number, line = hits[0]
    return dict(
        file=file,
        line=number,
        url=f'{prefix}{commit}/{file}#L{number}',
        excerpt=excerpt(line),
    )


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


def apply_existing_updates(plugin: str, registry: dict, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    updated = {}
    for spec in EXISTING_UPDATES.get(plugin, []):
        source = by_id.get(spec['id'])
        if source is None:
            raise ValueError(f'Missing existing source {spec["id"]}')
        evidence = [find_single_line(read_lines, commit, f, n, plugin) for f, n in spec['cites']]
        use = next((u for u in source['uses'] if u['plugin'] == plugin), None)
        if use is None:
            source['uses'].append(dict(plugin=plugin, role=spec['role'], evidence=evidence))
        else:
            use['role'] = spec['role']
            seen = {(r['file'], r['line']) for r in use['evidence']}
            use['evidence'].extend(r for r in evidence if (r['file'], r['line']) not in seen)
        if spec.get('note_append') and spec['note_append'].strip() not in source.get('note', ''):
            source['note'] = source.get('note', '') + spec['note_append']
        updated[spec['id']] = len(evidence)
    return updated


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
        comments['existing'] = apply_existing_updates(plugin, registry, commits[plugin], new_lines)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--av-repo', type=Path, required=True)
    parser.add_argument('--sxc-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    repos = {'agentic-vault': args.av_repo, 'semantic-crosscheck': args.sxc_repo}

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


def functools_partial(fn, *args):
    def call(file):
        return fn(*args, file)
    return call


if __name__ == '__main__':
    main()
