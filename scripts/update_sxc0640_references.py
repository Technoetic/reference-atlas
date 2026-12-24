"""Pin Semantic Crosscheck v0.64.0 (from the v0.60.0 snapshot).

Repins every existing semantic-crosscheck citation from v0.60.0 to the
published v0.64.0 commit, registers the sources first cited by
v0.61.0-v0.64.0 in docs/references.md, and appends semantic-crosscheck
uses to sources already registered under other axes (including
axionMultiPhysics, first registered by EPCIS & CBV v0.13.0). New sources
have no commissioned artwork and use the text fallback. Writes atomically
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
from reference_identity import canonical_key, validate_catalog  # noqa: E402
from sync_releases import normalize, pin, publish, rows  # noqa: E402

PLUGIN = 'semantic-crosscheck'
BASE = 'cb989c149eb5e047b9abf550935b8da145e8898e'
BASE_TAG = 'v0.60.0'
TAG = 'v0.64.0'
COMMIT = '55428a394d7f9777524bbf9f6b9dc6609045aef9'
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
    (paper('2610.22442', 'SQLWitness', 'SQLWitness (An & Rigger)',
           ['SQL', '검증', '데이터베이스'],
           'Semantic Crosscheck v0.63.0은 질의 인식 리터럴 경계 후보 풀 추출과 '
           '분기 커버리지 포화 통계 추정기(Good-Turing/Rule-of-Three)의 알고리즘 '
           '원리만 표준 라이브러리로 구현했다. 외부 솔버 바이너리와 벤치마크는 제외했다.'),
     'arxiv.org/abs/2610.22442'),
    (project('wanteatfruit/SQLWitness', 2026, 'SQLWitness', ['SQLWitness repository'],
             ['SQL', '검증', '데이터베이스'],
             'SQLWitness(Apache-2.0) 저장소. Semantic Crosscheck v0.63.0은 알고리즘 '
             '원리만 참고했고 코드나 솔버 바이너리를 가져오지 않았다.'),
     'github.com/wanteatfruit/SQLWitness'),
    (doi_paper('10.14778/3749646.3749727', 'ParSEval', 2025,
               'ParSEval (Chen et al., PVLDB 18(11))',
               ['SQL', '검증', '데이터베이스'],
               'Semantic Crosscheck v0.63.0은 논리 분기 커버리지와 비공백 구별 '
               '픽스처 대 공허 0행 픽스처 분리 원리만 참고했다. 라이선스 미확인 '
               '외부 저장소 코드는 복사하지 않았다.'),
     'doi.org/10.14778/3749646.3749727'),
    (paper('2611.28516', 'SQLution', 'SQLution (Ding et al.)',
           ['SQL', '검증', '데이터베이스'],
           'Semantic Crosscheck v0.63.0은 최상위 ORDER BY 3분류와 집합 연산자·'
           '외부 조인 레짐 분류 원리만 흡수했다. 외부 SMT 인코더와 코드는 제외했다.'),
     'arxiv.org/abs/2611.28516'),
    (project('haoran-ding/SQLution', 2026, 'SQLution', ['SQLution repository'],
             ['SQL', '검증', '데이터베이스'],
             'SQLution(Apache-2.0) 저장소. Semantic Crosscheck v0.63.0은 분류 '
             '원리만 참고했고 코드를 가져오지 않았다.'),
     'github.com/haoran-ding/SQLution'),
    (paper('2612.04426', 'LensAudit', 'LensAudit',
           ['검증', '재현성', '신뢰성'],
           'Semantic Crosscheck v0.63.0은 잔차 0 통과라도 파라미터가 미결정인 '
           '퇴화 사례를 별도 공시하는 identifiability_audit을 구현했다.'),
     'arxiv.org/abs/2612.04426'),
    (paper('2611.17052', 'Auditing AI Peer Reviewers', 'Auditing AI Peer Reviewers',
           ['검증', '평가·테스트'],
           'Semantic Crosscheck v0.63.0은 4개 오류 유형 × 3개 심각도 층화 변조 '
           '검출 행렬과 청정 입력 오탐률 동시 측정을 구현했다.'),
     'arxiv.org/abs/2611.17052'),
    (paper('2609.00095', 'Detectability floor (arXiv:2609.00095)', 'detectability floor',
           ['검증', '신뢰성'],
           'Semantic Crosscheck v0.63.0은 검출 하한 아래 사례를 below_detectability_floor로 '
           '공시하는 detectability_floor_check를 구현했다. 공개 문서에는 논문 제목이 '
           '적혀 있지 않아 식별자로 보존했다.'),
     'arXiv:2609.00095'),
    (paper('2607.08044', 'Open-set rejection (arXiv:2607.08044)', 'open-set rejection',
           ['검증', '신뢰성'],
           'Semantic Crosscheck v0.63.0은 오픈셋 거부와 컨포멀 기권을 '
           'open_set_failure_classify의 out_of_taxonomy 버킷으로 구현했다. '
           '공개 문서에는 논문 제목이 적혀 있지 않아 식별자로 보존했다.'),
     'arXiv:2607.08044'),
    (paper('2607.07272', 'Conformal abstention (arXiv:2607.07272)', 'conformal abstention',
           ['검증', '신뢰성'],
           'Semantic Crosscheck v0.63.0은 컨포멀 신뢰도 기권을 '
           'open_set_failure_classify에 반영했다. 공개 문서에는 논문 제목이 '
           '적혀 있지 않아 식별자로 보존했다.'),
     'arXiv:2607.07272'),
    (project('apache/ossie', 2026, 'Apache Ossie', ['Open Semantic Interchange', 'OSI'],
             ['시맨틱', '데이터 품질'],
             'Semantic Crosscheck v0.63.0은 crosscheck.toml을 결정적 OSI 0.1.1 '
             'YAML로 내보내고 loss_disclosure를 기록하는 ossie.py를 구현했다. '
             '외부 변환기 바이너리와 BI 벤더 어댑터는 제외했다.'),
     'github.com/apache/ossie)'),
    (project('apache/ossie-converters', 2026, 'Apache Ossie Converters',
             ['ossie-converters'], ['시맨틱', '데이터 품질'],
             'Semantic Crosscheck v0.63.0은 Apache Ossie 변환기 저장소를 제외 '
             '범위 확인용으로 인용했다. 변환기 바이너리는 번들하지 않았다.'),
     'github.com/apache/ossie-converters'),
    (article('https://www.w3.org/TR/shacl12-profiling/',
             'W3C SHACL 1.2 Profiling (Working Draft 2026-12-15)', 2026,
             ['SHACL 1.2 Profiling WD'], ['시맨틱', '검증'],
             'Semantic Crosscheck v0.63.0은 2026-12 초안 메타데이터와 사례를 '
             'shacl12_corpus에 추가했다. 기존 고정 스위트 해시는 불변이다.',
             kind='format'),
     'w3.org/TR/shacl12-profiling'),
    (article('https://www.w3.org/TR/sparql12-rl/',
             'W3C SPARQL 1.2 RL (Working Draft 2026-12-14)', 2026,
             ['SPARQL 1.2 RL WD'], ['시맨틱', '검증'],
             'Semantic Crosscheck v0.63.0은 SPARQL 1.2 RL 초안의 층화 부정 '
             '검사를 오프라인으로 구현했다.', kind='format'),
     'w3.org/TR/sparql12-rl'),
    (project('eyereasoner/eyeleng', 2026, 'eyeleng', ['eyeleng SHACL engine'],
             ['시맨틱', '검증'],
             'Semantic Crosscheck v0.63.0은 eyeleng(MIT)을 선택 외부 실행기 '
             '훅으로만 연결했고 미설치 시 not_run으로 보고한다.'),
     'github.com/eyereasoner/eyeleng'),
    (paper('2507.12286',
           'SHACL Validation in the Presence of Ontologies', 'OWL×SHACL hazards',
           ['시맨틱', '검증'],
           'Semantic Crosscheck v0.63.0은 OWL 개방세계 공리와 SHACL 폐쇄세계 '
           '검증 결합 시의 부정/정의클래스 타깃 드리프트/폐포 의존 위험을 '
           '오프라인 진단한다.'),
     'arxiv.org/abs/2507.12286'),
    (doi_paper('10.24963/kr.2026/19',
               'Why(-Not)-Provenance for Datalog with Negation', 2026,
               'Why-Not provenance (KR 2026)', ['검증', '데이터베이스'],
               'Semantic Crosscheck v0.63.0은 층화 부정·SQL 3VL·필터·조인에 따른 '
               '누락 행 원인 증인을 값 유출 없이 산출하는 why_not_missing_row를 '
               '구현했다.'),
     '10.24963/kr.2026/19'),
    (paper('2609.06301', 'Linear Datalog to SQL', 'Linear Datalog to SQL',
           ['검증', '데이터베이스'],
           'Semantic Crosscheck v0.63.0은 Why-Not 증인 산출의 선형 Datalog-SQL '
           '대응을 참고했다.'),
     'arXiv:2609.06301'),
    (article('https://dev.meta.ai/docs/muse-glimmer', 'Muse Glimmer documentation',
             2026, ['Muse Glimmer'], ['에이전트'],
             'Semantic Crosscheck v0.62.0은 Muse Glimmer 문서를 제외 범위 확인용 '
             '비고로만 인용했다. 모델 자체는 구현하지 않았다.'),
     'dev.meta.ai/docs/muse-glimmer'),
]

# source id -> (needle in references.md, note suffix or None)
REUSE = {
    'github:astra-project/astra-spec': (
        'github.com/astra-project/astra-spec',
        'Semantic Crosscheck v0.61.0은 decisions 기각 대안 로그, claims의 '
        'DOI/URL+원문+해시 결속, universes 델타 정의와 stale 판정을 흡수했다. '
        'astra-tools CLI/SDK와 git-annex/LFS는 제외했다.'),
    'url:https://www.anthropic.com/research/progress-on-flashprove': (
        'anthropic.com/research/progress-on-flashprove',
        'Semantic Crosscheck v0.61.0은 worst-case 오차와 자기 기준선 이중 보고, '
        'close_variant 구조화 플래그, guardrail 사전 커밋-사후 해시 영수증, '
        '수락 집합 포함 검사를 흡수했다. zkSNARK 증명과 GPU 서버는 제외했다.'),
    'github:cloudspannerecosystem/spannercg': (
        'github.com/cloudspannerecosystem/spannercg',
        'Semantic Crosscheck v0.61.0은 census 스캔 경계와 설정 변경 시 '
        'blast-radius 역추적 리포트를 흡수했다. Spanner와 MCP 서버는 제외했다.'),
    'url:https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner': (
        'cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner',
        'Semantic Crosscheck v0.61.0은 SpannerCG census/impact 패턴의 출처로 '
        '인용했다. 블로그의 토큰 수치는 벤더 주장으로 취급해 근거로 쓰지 않았다.'),
    'arxiv:2612.17605': (
        'arxiv.org/abs/2612.17605',
        'Semantic Crosscheck v0.61.0은 altered-constant 변조 픽스처와 실패 '
        '귀인 축 분리를 흡수했다. 3D 시뮬레이터와 실험 데이터셋은 제외했다.'),
    'url:https://math.mit.edu/~drew/openai-bsd': (
        'math.mit.edu/~drew/openai-bsd/',
        'Semantic Crosscheck v0.62.0은 뷰를 T1~T4로 독립 재유도하고 변조 '
        '19계열을 탐지하는 Meta-Audit, challenge 계약, 완전 전개 명세 서명을 '
        '흡수했다. 수학 증명 본체와 Lean 커널은 제외했다.'),
    'github:openai/math': (
        'github.com/openai/math/blob/main/history.md',
        'Semantic Crosscheck v0.62.0은 철회 원고의 gap 설명·retraction 링크와 '
        '수정 논문의 이전 판본 보존 관례를 claims 상태/판본 계약으로 흡수했다. '
        '논문 내용과 Lean 형식화는 제외했다.'),
    'github:meta-models/muse-inference': (
        'github.com/meta-models/muse-inference',
        'Semantic Crosscheck v0.62.0은 짝 아티팩트 기동 거부 규칙을 source_id '
        '교차 바인딩과 다운스트림 exit 2 기동 거부로 차용했다. 런타임과 로컬 '
        '서버는 제외했다.'),
    'github:bsafdi/axionmultiphysics': (
        'github.com/bsafdi/axionMultiPhysics',
        'Semantic Crosscheck v0.64.0은 솔버·물리 모델을 제외하고 검증 규율만 '
        '패턴으로 재구현했다: 모든 솔브의 기록과 호출자 정확도 게이트·재시도 '
        '체인·비수렴 전용 종료 상태는 오라클 실행 기록(engine_failure를 '
        'findings·거부와 분리)으로, 기능별 beta 성숙도 라벨링은 단계 성숙도 '
        '레지스트리로 옮겼다. 코드 복사는 없다.'),
    'url:https://bioq.bio/docs': (
        'BioQ 미흡수 오프라인 인식론 계약',
        'Semantic Crosscheck v0.63.0은 미흡수 BioQ 계약(2단계 엔진 병합, '
        '계층 롤업, 분리 반분 재현, 적용성 3VL)을 오프라인 인식론 계약으로 '
        '흡수했다.'),
    'url:https://astroq.ai3discovery.com/docs': (
        'AstroQ 미흡수 오프라인 인식론 계약',
        'Semantic Crosscheck v0.63.0은 미흡수 AstroQ 계약(기준 객체 교정 공시, '
        '빌드 플립 매니페스트, policy_locked 층 상태)을 오프라인 인식론 '
        '계약으로 흡수했다.'),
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

    # DDLCheck is cited by name and venue only (no DOI/URL in the public
    # docs); keep it as an unresolved research name pinned to the citation.
    ev = evidence('DDLCheck (Song et al.')
    if 'name:ddlcheck' in taken:
        raise ValueError('Duplicate identity for name:ddlcheck')
    registry['sources'].append(dict(
        id='name:ddlcheck', kind='research-name', title='DDLCheck',
        url=ev['url'], year=2025, tags=['SQL', '검증', '데이터베이스'],
        keys=['name:ddlcheck'], aliases=['DDLCheck (Song et al., PVLDB 18(8))'],
        note=('Semantic Crosscheck v0.63.0은 CREATE+ALTER TABLE 진화 시퀀스와 '
              '신규 CREATE TABLE의 논리/물리 스키마 등가성 비교를 오프라인으로 '
              '구현했다. 공개 문서에는 DOI나 URL이 적혀 있지 않아 이름으로 '
              '보존했다.'),
        uses=[dict(plugin=PLUGIN, role='reference', evidence=[ev])],
        sourceLinkType='citation',
    ))

    snapshot.update(version=TAG, commit=commit,
                    url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(moved=moved, new=len(NEW) + 1, reused=len(REUSE), commit=commit,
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
