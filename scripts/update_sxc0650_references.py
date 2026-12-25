"""Pin Semantic Crosscheck v0.65.0 (from the v0.64.0 snapshot).

Repins every existing semantic-crosscheck citation from v0.64.0 to the
published v0.65.0 commit, registers SSSOM and Cube (first cited as sources
by v0.65.0 in docs/references.md), and appends v0.65.0 evidence to the
SHACL 1.2 Profiling/Inference Rules and ODCS sources already registered.
New sources have no commissioned artwork and use the text fallback.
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
from reference_identity import canonical_key, validate_catalog  # noqa: E402
from sync_releases import normalize, pin, publish, rows  # noqa: E402

PLUGIN = 'semantic-crosscheck'
BASE = '55428a394d7f9777524bbf9f6b9dc6609045aef9'
BASE_TAG = 'v0.64.0'
TAG = 'v0.65.0'
COMMIT = 'dc6b5005416f5fe7d8ee0c6e2fd63bf82fc65d17'
DOC = 'docs/references.md'


def paper(number, title, alias, tags, note):
    sid = 'arxiv:' + number
    return dict(id=sid, kind='paper', title=title,
                url='https://arxiv.org/abs/' + number,
                year=2000 + int(number[:2]), aliases=['arXiv:' + number, alias],
                tags=tags, keys=[sid, 'doi:10.48550/arxiv.' + number], note=note)


def doi_paper(doi, title, year, alias, tags, note):
    sid = 'doi:' + doi
    return dict(id=sid, kind='paper', title=title, url='https://doi.org/' + doi,
                year=year, aliases=[alias], tags=tags, keys=[sid], note=note)


def project(repo, year, title, aliases, tags, note):
    url = 'https://github.com/' + repo
    sid = canonical_key(url)['key']
    return dict(id=sid, kind='project', title=title, url=url, year=year,
                aliases=[repo, *aliases], tags=tags, keys=[sid], note=note)


def article(url, title, year, aliases, tags, note, kind='article'):
    sid = canonical_key(url)['key']
    return dict(id=sid, kind=kind, title=title, url=url, year=year,
                aliases=aliases, tags=tags, keys=[sid], note=note)


# (record, needle locating its single evidence line in docs/references.md)
NEW = [
    (project('mapping-commons/sssom', 2026, 'SSSOM',
             ['SSSOM', 'sssom-schema 1.1.0a6', 'semapv'],
             ['온톨로지', '매핑', 'provenance'],
             'Semantic Crosscheck v0.65.0은 SSSOM 매핑 provenance를 표준 '
             '라이브러리 TSV 감사로 흡수했다: semapv justification 어휘, '
             '어휘 일치만으로 강한 술어를 주장하는 과잉 주장 탐지, 정규화 '
             'TSV 내보내기. 저장소 LICENSE 본문은 BSD-3-Clause, 패키지 '
             '메타데이터는 MIT로 병기했고 코드·스키마는 복사하지 않았다.'),
     'github.com/mapping-commons/sssom'),
    (project('cube-js/cube', 2026, 'Cube',
             ['Cube 1.8.47', '@cubejs-backend/native'],
             ['데이터베이스', '시맨틱 레이어', '검증'],
             'Semantic Crosscheck v0.65.0은 Cube 핀을 1.8.47로 올렸다'
             '(1.8.46 dev-token scope, 1.8.47 JWK use/alg 수정). Cube가 '
             '1.8.42에서 x86_64-apple-darwin native 빌드를 제거해 macOS '
             'Intel native 모듈은 더 이상 고정되지 않는다.'),
     'Cube 1.8.47 핀 상향'),
]

REUSE = {
    'url:https://www.w3.org/TR/shacl12-profiling': (
        'WD-shacl12-profiling-20261123',
        'Semantic Crosscheck v0.65.0은 Profiling Working Draft 규율을 '
        '선언 감사로 흡수했다: profile import·정의/사용 shape 구분. '
        'W3C Document License 2023에 따라 스펙 본문은 벤더링하지 않았고 '
        '적합성 주장이 아니다.'),
    'url:https://www.w3.org/TR/shacl12-inference-rules': (
        'WD-shacl12-inference-rules-20261215',
        'Semantic Crosscheck v0.65.0은 Inference Rules Working Draft의 '
        'sh:sourceRule provenance와 node expression 커버리지를 오라클 '
        '실행 기록 어휘로 감사한다. Working Draft 규율이며 적합성 '
        '주장이 아니다.'),
    'github:bitol-io/open-data-contract-standard': (
        'ODCS v3.2.0 델타',
        'Semantic Crosscheck v0.65.0은 ODCS v3.2.0 델타(context, '
        'semanticType, synonyms, vector)를 내보내기와 감사에 흡수했다. '
        'verifiedStatements는 검증 증거가 아니라 주장으로만 센다.'),
}


def _excerpt(line: str) -> str:
    text = normalize(line)
    return text[:217].rstrip() + '…' if len(text) > 220 else text


def prepare(registry, commit, read_lines):
    snapshot = registry['snapshots'][PLUGIN]
    if (snapshot['version'], snapshot['commit']) != (BASE_TAG, BASE):
        raise ValueError(f'Expected the {BASE_TAG} baseline, got {snapshot}')
    if commit != COMMIT:
        raise ValueError('Invalid release commit')
    moved = 0
    for row in rows(registry, PLUGIN):
        if row.get('historical'):
            continue
        file, index = row['file'], row['line']
        old = read_lines(BASE, file)[index - 1]
        lines = read_lines(commit, file)
        if row['url'] != pin(PLUGIN, BASE, file, index):
            raise ValueError(f'Unexpected old pin at {file}#{index}')
        if index > len(lines) or lines[index - 1] != old:
            matches = [i for i, line in enumerate(lines, 1) if line == old]
            if len(matches) != 1:
                links = re.findall(r'\[[^\]]+\]\(https?://[^)\s]+\)', old)
                matches = [i for i, line in enumerate(lines, 1)
                           if links and all(link in line for link in links)]
                if len(matches) != 1:
                    raise ValueError(f'Review required for {file}#{index}')
                index, = matches
                row['excerpt'] = _excerpt(lines[index - 1])
            else:
                index, = matches
            moved += 1
        row.update(line=index, url=pin(PLUGIN, commit, file, index))

    lines = read_lines(commit, DOC)

    def evidence(needle):
        hits = [i for i, line in enumerate(lines, 1) if needle in line]
        if len(hits) != 1:
            raise ValueError(f'{DOC}: expected 1 line matching {needle!r}, got {hits}')
        index = hits[0]
        return dict(file=DOC, line=index, url=pin(PLUGIN, commit, DOC, index),
                    excerpt=_excerpt(lines[index - 1]))

    by_id = {s['id']: s for s in registry['sources']}
    for sid, (needle, detail) in REUSE.items():
        source = by_id[sid]
        ev = evidence(needle)
        uses = [u for u in source['uses'] if u['plugin'] == PLUGIN]
        if uses:
            use, = uses
            if any(row['url'] == ev['url'] for row in use['evidence']):
                raise ValueError(f'evidence already present for {sid}')
            use['evidence'].append(ev)
        else:
            source['uses'].append(dict(plugin=PLUGIN, role='reference',
                                       evidence=[ev]))
        if detail:
            source['note'] = source['note'].rstrip() + ' ' + detail

    taken = {key for s in registry['sources'] for key in [s['id'], *s['keys']]}
    for record, needle in NEW:
        if taken.intersection(record['keys']):
            raise ValueError(f"Duplicate identity for {record['id']}")
        use = dict(plugin=PLUGIN, role='reference', evidence=[evidence(needle)])
        registry['sources'].append(dict(record, uses=[use]))
        taken.update(record['keys'])


    snapshot.update(version=TAG, commit=commit,
                    url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(moved=moved, new=len(NEW), reused=len(REUSE), commit=commit,
                total_merged=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sxc-repo', required=True, type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts):
        return subprocess.check_output(
            ['git', '-C', str(args.sxc_repo), *parts]).decode('utf-8-sig')

    @cache
    def read_lines(sha, file):
        return git('show', f'{sha}:{file}').splitlines()

    commit = git('rev-parse', '--verify', f'refs/tags/{TAG}^{{commit}}').strip()
    if git('rev-parse', '--verify', f'refs/tags/{BASE_TAG}^{{commit}}').strip() != BASE:
        parser.error('Prior tag changed')
    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, commit, read_lines)
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps(dict(report, applied=args.apply), ensure_ascii=False))


if __name__ == '__main__':
    main()
