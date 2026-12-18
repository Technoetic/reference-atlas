"""Pin Semantic Crosscheck v0.57.0 and the sixteen citations in its reference section."""
from __future__ import annotations

import argparse
from functools import cache
import json
from pathlib import Path
import re
import subprocess

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from sync_releases import identifiers, normalize, pin, publish, rows

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'semantic-crosscheck'
BASE = '2c18c73548979129bb4a4fda7b8d9e350220cb1b'
TAG = 'v0.57.0'
DOC = 'docs/references.md'


def paper(number, title, alias, tags, note, doi=None):
    sid = 'arxiv:' + number
    keys = [sid, 'doi:10.48550/arxiv.' + number]
    if doi:
        keys.append(canonical_key(doi)['key'])
    return dict(id=sid, kind='paper', title=title, url='https://arxiv.org/abs/' + number,
                year=2000 + int(number[:2]), aliases=['arXiv:' + number, alias],
                tags=tags, keys=keys, note=note)


def project(repo, year, title, aliases, tags, note):
    # The year here is the creation year of the cited GitHub repository.
    url = 'https://github.com/' + repo
    sid = canonical_key(url)['key']
    return dict(id=sid, kind='project', title=title, url=url, year=year,
                aliases=[repo, *aliases], tags=tags, keys=[sid], note=note)


NEW = [
    paper('2412.09721', 'Using Felis to Represent the Semantics and Metadata of Astronomical Data Catalogs',
          'McCormick et al. on Felis', ['메타데이터', '데이터 계약'],
          'Semantic Crosscheck v0.57.0은 내보낸 계약에서 원본 지표 식별자를 다시 찾는다. '
          '같은 수량 열에 연결된 보유 재고와 위탁 재고를 각각의 선언으로 보존한다.'),
    paper('1502.00996', 'Learning from FITS: Limitations in use in modern astronomical research',
          'Learning from FITS', ['메타데이터', '데이터 계약'],
          '교환 형식의 한계를 다룬 연구다. Semantic Crosscheck v0.57.0은 필터값을 생략한 지표, '
          '일부만 표현한 규칙, 지원하지 않는 규칙을 별도로 집계한다.', '10.1016/j.ascom.2015.01.009'),
    paper('2612.02792', 'Gaia Data Release 4 Catalogue validation', 'Gaia DR4 catalogue validation',
          ['완전성', '검증'],
          'Semantic Crosscheck v0.57.0은 원본 설정과 출력 문서를 서로 다른 경로로 읽고 '
          '지표와 규칙의 누락, 중복, 속성 변경을 검사한다.'),
    paper('2609.08695', 'A Content-Addressed Workflow for Reproducible DANTE Gravitational-Wave Anomaly Analysis',
          'DANTE reproducibility workflow', ['재현성', '검증'],
          'Semantic Crosscheck v0.57.0은 과거에 기록한 결과와 현재 보고서에서 유효한 결과를 구별한다. '
          '선행 단계를 다시 실행하면 이전 검증의 효력이 사라질 수 있다.'),
    paper('1609.03065', 'Probabilistic Cross-Identification in Crowded Fields as an Assignment Problem',
          'Budavári and Basu on cross-identification', ['대조', '중복 키'],
          '여러 대응 후보를 보존하는 관점을 참고했다. Semantic Crosscheck v0.57.0은 결정적 업무 키로 '
          '일대다, 다대일, 다대다를 구별하며 일대일인 행만 값 비교에 반영한다.', '10.3847/0004-6256/152/4/86'),
    paper('2206.15447', 'Faro: A framework for measuring the scientific performance of petascale Rubin Observatory data products',
          'Guy et al. on Faro', ['데이터 품질', '평가·테스트'],
          '측정 단위별 검증에서 착안해 Semantic Crosscheck v0.57.0 회귀 시험에 '
          '총합이 같아도 개별 키에서 수량이 뒤바뀌는 사례를 포함했다.', '10.1117/12.2628887'),
    project('lsst/felis', 2018, 'Felis', ['Felis schema diff'], ['스키마', '데이터 계약'],
            'Felis의 스키마 비교 구현을 참고했다. Semantic Crosscheck v0.57.0은 물리 열마다 '
            '지표 연결과 숫자 규칙을 모두 모은 뒤 원본 선언과 대조한다.'),
    project('lsst/faro', 2020, 'Faro', ['Faro measurement pipelines'], ['데이터 품질', '검증'],
            'Rubin 관측별 측정 파이프라인을 참고했다. Semantic Crosscheck v0.57.0은 '
            '각 대조와 여러 대조의 합산 결과에서 키 대응 건수를 확인한다.'),
    project('pandas-dev/pandas', 2010, 'pandas', ['pandas.merge', 'pandas merge validation'], ['데이터 결합', '중복 키'],
            'pandas의 merge 유일성 검사를 참고했다. Semantic Crosscheck v0.57.0은 양쪽 키의 중복을 '
            '먼저 확인한다. 순서를 바꿔도 임의의 한 행이 비교 실적에 포함되지 않는다.'),
    project('argoproj/argo-rollouts', 2018, 'Argo Rollouts', ['Rollout analysis phases'], ['판정', '검증'],
            '측정과 집계 단계의 상태 구분을 참고했다. Semantic Crosscheck v0.57.0은 실제 실패, '
            '검증 근거의 소실, 과거 기록 부족으로 비교할 수 없는 상태를 구별한다.'),
]

REUSE = {
    'url:https://bioq.bio/docs': '명세가 허용한 범위와 실제 확인한 범위를 구별해 필터값을 생략한 계약을 부분 보존으로 표시한다.',
    'url:https://astroq.ai3discovery.com/docs': 'xmatch에서 입력과 대응 수의 구분을, revisit에서 유효한 근거의 변화 추적을 참고했다.',
    'github:bitol-io/open-data-contract-standard': 'ODCS v3.2.0 확장 속성으로 한 열에 연결된 지표 여러 개를 보존한다.',
    'github:datacontract/datacontract-cli': '외부 문서 검사와 원본 선언 보존 검사를 별개로 기록한다.',
    'github:morph-kgc/morph-kgc': '빈 노드가 있는 CSV 매핑을 선택적 그래프 비교에 추가했다.',
    'github:oxigraph/oxigraph': '엄격한 N-Triples 구문 분석 후 RDFC-1.0으로 빈 노드 이름에 독립적인 비교를 수행한다.',
}


def prepare(registry, commit, read_lines):
    snapshot = registry['snapshots'][PLUGIN]
    if (snapshot['version'], snapshot['commit']) != ('v0.56.0', BASE):
        raise ValueError('Expected the v0.56.0 baseline')
    if not re.fullmatch('[a-f0-9]{40}', commit) or commit == BASE:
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
                raise ValueError(f'Review required for {file}#{index}')
            index, = matches
            moved += 1
        row.update(line=index, url=pin(PLUGIN, commit, file, index))

    lines = read_lines(commit, DOC)
    start, = [i for i, line in enumerate(lines) if line.startswith(f'## {TAG} ')]
    section = lines[start:]
    locations = identifiers({DOC: section})
    if locations.keys() != {s['id'] for s in NEW} | REUSE.keys():
        raise ValueError('Unexpected identity in release references')

    def evidence(sid):
        line = start + locations[sid][1]
        return dict(file=DOC, line=line, url=pin(PLUGIN, commit, DOC, line),
                    excerpt=normalize(lines[line - 1]))

    by_id = {s['id']: s for s in registry['sources']}
    for sid, detail in REUSE.items():
        source = by_id[sid]
        use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
        use['evidence'].append(evidence(sid))
        source['note'] = source['note'].rstrip() + ' Semantic Crosscheck v0.57.0 — ' + detail

    taken = {key for s in registry['sources'] for key in [s['id'], *s['keys']]}
    for record in NEW:
        if taken.intersection(record['keys']):
            raise ValueError(f"Duplicate identity for {record['id']}")
        use = dict(plugin=PLUGIN, role='reference', evidence=[evidence(record['id'])])
        registry['sources'].append(dict(record, uses=[use]))
        taken.update(record['keys'])
    snapshot.update(version=TAG, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(moved=moved, new=len(NEW), reused=len(REUSE), commit=commit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sxc-repo', required=True, type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts):
        return subprocess.check_output(['git', '-C', args.sxc_repo, *parts]).decode('utf-8-sig')

    @cache
    def read_lines(sha, file):
        return git('show', f'{sha}:{file}').splitlines()

    commit = git('rev-parse', '--verify', f'refs/tags/{TAG}^{{commit}}').strip()
    if git('rev-parse', '--verify', 'refs/tags/v0.56.0^{commit}').strip() != BASE:
        parser.error('Prior tag changed')
    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, commit, read_lines)
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps(dict(report, applied=args.apply)))


if __name__ == '__main__':
    main()
