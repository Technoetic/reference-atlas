"""Pin EPCIS & CBV v0.7.0 in Reference Atlas.

Repins every existing EPCIS citation from v0.6.0 to the published v0.7.0
commit and registers the newly cited primary sources from docs/references.md:
the TSB-UAD benchmark paper and public repository plus the NeurIPS 2018
precision/recall for time-series paper added for the offline sensor benchmark.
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
        'prior_version': 'v0.6.0',
        'prior_commit': 'bdca9861dcf9dbdc18b3ac4f63690df46f5b2496',
        'tag': 'v0.7.0',
    },
}

NEW_SOURCES = {
    'epcis': [
        {
            'kind': 'paper',
            'title': 'TSB-UAD: An End-to-End Benchmark Suite for Univariate Time-Series Anomaly Detection',
            'url': 'https://www.vldb.org/pvldb/vol15/p1697-paparrizos.pdf',
            'year': 2022,
            'aliases': ['TSB-UAD', 'TSB-UAD PVLDB 2022'],
            'tags': ['제조 이력 추적', '평가·테스트', '시간'],
            'cites': [('docs/references.md', 'paparrizos.pdf')],
            'note': (
                'PVLDB 15(8):1697–1711 (2022) paper by Paparrizos, Kang, Boniol, Tsay, '
                'Palpanas and Franklin introducing TSB-UAD, an end-to-end benchmark suite for '
                'univariate time-series anomaly detection collected from more than one hundred '
                'papers (13,766 labeled series) and used to evaluate 12 representative methods '
                '(doi:10.14778/3529337.3529354). EPCIS & CBV v0.7.0 cites it as reference '
                'material for separating validation time series from operational data in its '
                'offline sensor regression benchmark (`npm run benchmark:sensor`, '
                'docs/sensor-benchmark.md); the benchmark bundles no TSB-UAD data, and its '
                'synthetic scores are not field performance or a suitability determination.'
            ),
        },
        {
            'kind': 'project',
            'title': 'TheDatumOrg/TSB-UAD',
            'url': 'https://github.com/TheDatumOrg/TSB-UAD',
            'year': 2021,
            'aliases': ['TSB-UAD benchmark repository', 'TheDatumOrg/TSB-UAD'],
            'tags': ['제조 이력 추적', '평가·테스트', '시간'],
            'cites': [('docs/references.md', 'TheDatumOrg/TSB-UAD')],
            'note': (
                'Apache-2.0 public repository (created 2021-10-03) accompanying the TSB-UAD '
                'benchmark suite for univariate time-series anomaly detection (Paparrizos et '
                'al., PVLDB 2022) with the benchmark code and data. EPCIS & CBV v0.7.0 cites '
                'it alongside the paper for optional external labeled time-series validation '
                '(`npm run benchmark:sensor -- --input labeled.json`, at most 12 series of 96 '
                'points with sorted non-overlapping inclusive labels); external data is '
                'neither bundled nor auto-downloaded, and thresholds are not re-tuned on it.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Precision and Recall for Time Series',
            'url': 'https://papers.neurips.cc/paper_files/paper/2018/hash/8f468c873a32bb0619eaeb2050ba45d1-Abstract.html',
            'year': 2018,
            'aliases': ['Tatbul et al. 2018', 'Precision and Recall for Time Series (NeurIPS 2018)'],
            'tags': ['제조 이력 추적', '평가·테스트', '시간'],
            'cites': [('docs/references.md', '8f468c873a32bb0619eaeb2050ba45d1-Abstract.html')],
            'note': (
                'NeurIPS 2018 (Advances in Neural Information Processing Systems 31) paper by '
                'Tatbul, Lee, Zdonik, Alam and Gottschlich introducing a range-based precision '
                'and recall model for time-series anomaly detection that extends point-based '
                'metrics and allows domain-specific preferences. EPCIS & CBV v0.7.0 cites it '
                'to distinguish point-based metrics from range-based evaluation in '
                'docs/sensor-benchmark.md; its verification script uses simple interval '
                'overlap and does not implement the full range-based precision/recall.'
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
    parser.add_argument('--epcis-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    repos = {'epcis': args.epcis_repo}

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
