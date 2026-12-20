"""Pin Semantic Crosscheck v0.60.0 (from the v0.59.0 baseline), register eight
new pgvector/provenance verification sources, and append v0.60.0 citations for
AstroQ and BioQ."""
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
BASE = 'cc780c0711934497e7e30b37fd38f5572a79020e'
TAG = 'v0.60.0'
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
    paper(
        '2608.25185',
        'Analyzing and Reducing Search Quality Differences in Vector Similarity Search',
        'RCheck',
        ['PostgreSQL', '검증', '데이터 품질'],
        'Semantic Crosscheck v0.60.0은 pgvector 실측에서 전체 평균 recall이 개별 HNSW 쿼리의 '
        '꼬리 recall 급락을 가리는 현상을 근거로 pgvector:tail_recall(mean/min/p10/recall_std/'
        'tail_gap/tail_masked_by_mean) 오프라인 진단을 구현했다.',
    ),
    paper(
        '2506.02617',
        'Toward Understanding Bugs in Vector Database Management Systems',
        'VDBMS Bugs',
        ['데이터베이스', '검증', '신뢰성'],
        'Semantic Crosscheck v0.60.0은 15개 VDBMS 결함 분류에서 필터·ANN 결합 질의 결함 패턴을 '
        '참고해 pgvector-defaults --sql을 함수형 거리와 비물질화 CTE 별칭으로 확장했다.',
    ),
    paper(
        '2502.20812',
        'Towards Reliable Vector Database Management Systems: A Software Testing Roadmap for 2030',
        'VDBMS Testing Roadmap',
        ['데이터베이스', '검증', '신뢰성'],
        'Semantic Crosscheck v0.60.0은 VDBMS 테스팅 로드맵의 하이브리드 필터·선택도 검증 관점을 '
        '참고해 저선택도(filter_selectivity <= 0.1) recall 저하를 별도 집계한다.',
    ),
    paper(
        '2402.14480',
        'MeTMaP: Metamorphic Testing for Detecting False Vector Matching Problems in LLM Augmented Generation',
        'MeTMaP',
        ['데이터베이스', '검증', '대조'],
        'Semantic Crosscheck v0.60.0은 벡터 오매칭 메타모픽 관계를 참고해 pgvector-defaults의 '
        '거리 필터 스캔과 오프라인 recall/경계 불변식 점검을 설계했다.',
    ),
    project(
        'security-pride/VDBFuzz',
        2025,
        'VDBFuzz',
        ['VDBFuzz vector DB fuzzer'],
        ['PostgreSQL', '검증', '보안'],
        'Semantic Crosscheck v0.60.0은 VDBFuzz의 경계값 퍼징 사례를 참고해 pgvector:boundary_invariants '
        '(영벡터 코사인, halfvec 65504 초과, 차원 불일치, 비유한·잘못된 bit 좌표)를 오프라인 검증한다.',
    ),
    project(
        'Rivestack/pgvector-bench',
        2026,
        'pgvector-bench',
        ['pgvector recall benchmark'],
        ['PostgreSQL', '검증', '데이터 품질'],
        'Semantic Crosscheck v0.60.0은 exact-vs-ANN recall@k 측정 규약을 참고해 '
        'pgvector-defaults --recall 오프라인 fixture 스키마와 독립 recall@k 재계산을 구현했다.',
    ),
    paper(
        '2601.11415',
        'Auditing Frozen-Encoder Anomaly Detection Across Mechanical Systems: Representation Provenance, Calibration, and Protocol Effects',
        'Representation Provenance Audit',
        ['검증', '재현성', '신뢰성'],
        'Semantic Crosscheck v0.60.0은 체크포인트 키 불일치로 미초기화(<= 1e-12 노름)된 표현이 '
        '수치 재현을 통과한 사례를 근거로 self-audit --representation-audit와 epistemic_audit '
        '퇴화 입력 경고를 구현했다.',
    ),
    paper(
        '2611.05251',
        'A semi-autonomous multi-agent pipeline for high-energy astrophysics research with enforced provenance and verifiable self-extension',
        'Enforced Provenance Pipeline',
        ['에이전트', '검증', '재현성'],
        'Semantic Crosscheck v0.60.0은 보고 수치와 실행 산출물 건수의 2단 바인딩 검증을 '
        'disagreement.query_provenance_audit(self-audit --query-provenance)에 반영했다.',
    ),
]

REUSE = {
    'url:https://astroq.ai3discovery.com/docs': (
        'v0.60.0에서 POST /api/v1/controls/sample(seed·shortfall·후보 풀·공변량 균형)과 '
        'POST /api/v1/query(truncated·테이블별 build_id 프로비넌스) 계약을 '
        'compare.py·epistemic_audit.py·disagreement.py·self-audit에 오프라인 표준 라이브러리로 흡수했다.'
    ),
    'url:https://bioq.bio/docs': (
        'v0.60.0에서 /ot_stage_basis·/ot_evidence의 실행 근거 대 정적 선언 구분을 '
        'query_provenance_audit의 basis_tier(execution_oracle/recomputed 대 '
        'static_declaration/heuristic/undeclared)로 확장했다.'
    ),
}


def _excerpt(line: str) -> str:
    text = normalize(line)
    return text[:217].rstrip() + '…' if len(text) > 220 else text


def prepare(registry, commit, read_lines):
    snapshot = registry['snapshots'][PLUGIN]
    if (snapshot['version'], snapshot['commit']) != ('v0.59.0', BASE):
        raise ValueError('Expected the v0.59.0 baseline')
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
    start, = [i for i, line in enumerate(lines) if line.startswith('## v0.60.0 ')]
    section = lines[start:]
    locations = identifiers({DOC: section})
    if locations.keys() != {s['id'] for s in NEW} | REUSE.keys():
        raise ValueError(f'Unexpected identity in release references: {sorted(locations.keys())}')

    def evidence(sid):
        line = start + locations[sid][1]
        return dict(file=DOC, line=line, url=pin(PLUGIN, commit, DOC, line),
                    excerpt=_excerpt(lines[line - 1]))

    by_id = {s['id']: s for s in registry['sources']}
    for sid, detail in REUSE.items():
        source = by_id[sid]
        uses = [u for u in source['uses'] if u['plugin'] == PLUGIN]
        if uses:
            use, = uses
            use['evidence'].append(evidence(sid))
        else:
            source['uses'].append(dict(plugin=PLUGIN, role='reference',
                                       evidence=[evidence(sid)]))
        source['note'] = source['note'].rstrip() + ' Semantic Crosscheck — ' + detail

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
    if git('rev-parse', '--verify', 'refs/tags/v0.59.0^{commit}').strip() != BASE:
        parser.error('Prior tag changed')
    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, commit, read_lines)
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps(dict(report, applied=args.apply)))


if __name__ == '__main__':
    main()
