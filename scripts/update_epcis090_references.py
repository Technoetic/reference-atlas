"""Repin EPCIS & CBV v0.9.0 at its published tag and add evidence from the release table."""
from __future__ import annotations

import argparse
from functools import cache
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'scripts') not in sys.path:
    sys.path.insert(0, str(ROOT / 'scripts'))

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from sync_releases import publish
from update_epcis070_references import excerpt, repin

REGISTRY = Path('data/registry.source.json')
PLUGIN = 'epcis'
REPO = 'https://github.com/Technoetic/EPCIS-CBV'
PREVIOUS = ('v0.8.0', '0573b06e0ca1066c677ff3bbf3b80a75ebc29119')
CURRENT = ('v0.9.0', '63e10cd786a613519a07899ffb3237f61c3765fd')
FILE = 'docs/references.md'
SHARED = {
    'arxiv:1609.03065': 'https://arxiv.org/abs/1609.03065',
    'url:https://bioq.bio/docs': 'https://bioq.bio/docs',
    'url:https://astroq.ai3discovery.com/docs': 'https://astroq.ai3discovery.com/docs#cli',
    'url:https://ref.gs1.org/standards/epcis/2.0.1': 'https://ref.gs1.org/standards/epcis/2.0.1/',
    'url:https://ref.gs1.org/standards/cbv/2.0.0': 'https://ref.gs1.org/standards/cbv/2.0.0/',
}
ADDITIONS = {
    'arxiv:1609.03065': 'EPCIS & CBV v0.9.0은 출하 시점의 여러 직속 포장 후보를 보존하고 실제 스캔 경로를 별도로 셉니다.',
    'url:https://bioq.bio/docs': 'EPCIS & CBV v0.9.0 uses the documented scope distinction in /whereis to flag incomplete record-time evidence in local shipment traces.',
    'url:https://astroq.ai3discovery.com/docs': 'EPCIS & CBV v0.9.0 uses the /xmatch distinction between matched inputs and alternative candidates to report distinct serials and scanned paths separately.',
    'url:https://ref.gs1.org/standards/epcis/2.0.1': 'EPCIS & CBV v0.9.0 distinguishes unknown record times from later capture and checks sensor units against measurement types.',
    'url:https://ref.gs1.org/standards/cbv/2.0.0': 'EPCIS & CBV v0.9.0 reviews pairs across 72 measurement types and identifies Exposure as light exposure.',
}
NEW = [{'title': 'Why not?',
  'url': 'https://doi.org/10.1145/1559845.1559901',
  'kind': 'paper',
  'year': 2009,
  'aliases': ['Chapman & Jagadish 2009', 'Why-not provenance'],
  'tags': ['제조 이력 추적', '데이터 계약', '검증'],
  'note': '시점 조회에서 누락된 원본 근거를 역으로 확인해 저장 시각 미상과 지연 도착을 구분합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'Implementation feedback of the IVOA Provenance data model',
  'url': 'https://arxiv.org/abs/2007.08615',
  'kind': 'paper',
  'year': 2020,
  'aliases': ['IVOA Provenance implementation', 'arXiv:2007.08615'],
  'tags': ['제조 이력 추적', '데이터 계약', '검증'],
  'note': '조회 규칙 버전과 시점, 연결에 사용한 사건을 분리합니다. IVOA 형식 전체를 구현하지 않습니다.',
  'other': ['https://doi.org/10.48550/arXiv.2007.08615'],
  'role': 'reference'},
 {'title': 'Object traceability graph: Applying temporal graph traversals for efficient object traceability',
  'url': 'https://doi.org/10.1016/j.eswa.2020.113287',
  'kind': 'paper',
  'year': 2020,
  'aliases': ['Object traceability graph', 'Byun and Kim 2020'],
  'tags': ['제조 이력 추적', '시간', '지식 그래프'],
  'note': '추가와 해체를 시각 순으로 반영하고 출하·입고 순간의 활성 포장 관계를 보존합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'Processing Uncertain RFID Data in Traceability Supply Chains',
  'url': 'https://doi.org/10.1155/2014/535690',
  'kind': 'paper',
  'year': 2014,
  'aliases': ['Uncertain RFID data in supply chains', 'Xie et al. 2014'],
  'tags': ['제조 이력 추적', '시간', '지식 그래프'],
  'note': '직접 관측, 추론, 경쟁하는 포장 관계를 구분합니다. 현장 확률은 계산하지 않습니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'Studies in Astronomical Time Series Analysis. VI. Bayesian Block Representations',
  'url': 'https://arxiv.org/abs/1207.5578',
  'kind': 'paper',
  'year': 2013,
  'aliases': ['Bayesian Blocks', 'arXiv:1207.5578'],
  'tags': ['제조 이력 추적', '시간', '평가·테스트'],
  'note': '연속 구간별 분석의 비교 배경입니다. 이번 경계는 중앙 간격의 배수로 정하며 Bayesian Blocks 알고리즘은 실행하지 않습니다.',
  'other': ['https://doi.org/10.48550/arXiv.1207.5578', 'https://doi.org/10.1088/0004-637X/764/2/167'],
  'role': 'background'},
 {'title': 'Distortions in Periodicity Analysis of Blazars II: The Impact of Gaps',
  'url': 'https://arxiv.org/abs/2510.19610',
  'kind': 'paper',
  'year': 2025,
  'aliases': ['Impact of gaps in blazar time series', 'arXiv:2510.19610'],
  'tags': ['제조 이력 추적', '시간', '평가·테스트'],
  'note': '센서 값은 유지하고 기록 간격만 바꾸는 대조 시험을 구성했습니다.',
  'other': ['https://doi.org/10.48550/arXiv.2510.19610', 'https://doi.org/10.1093/mnras/staf1842'],
  'role': 'reference'},
 {'title': 'Comparison and evaluation of ontologies for units of measurement',
  'url': 'https://doi.org/10.3233/SW-180310',
  'kind': 'paper',
  'year': 2018,
  'aliases': ['Keil and Schindler', 'Units of measurement ontologies'],
  'tags': ['GS1', '검증', '온톨로지'],
  'note': '단위 코드의 존재, 물리적 차원 일치, 검토한 조합을 별도로 다룹니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'OpenLineage',
  'url': 'https://github.com/OpenLineage/OpenLineage',
  'kind': 'project',
  'year': None,
  'aliases': ['Open Lineage', 'DataQualityAssertionsDatasetFacet'],
  'tags': ['제조 이력 추적', '데이터 계약', '검증'],
  'note': '수량 계산과 검토 사유를 별개로 표시합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'PUG',
  'url': 'https://github.com/IITDBGroup/PUG',
  'kind': 'project',
  'year': None,
  'aliases': ['IITDBGroup/PUG', 'PUG provenance'],
  'tags': ['제조 이력 추적', '데이터 계약', '검증'],
  'note': '포장·해체·출하의 중간 근거가 가려진 사례를 합성 입력으로 재현합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'OpenTraceability',
  'url': 'https://github.com/ift-gftc/opentraceability',
  'kind': 'project',
  'year': None,
  'aliases': ['Open Traceability', 'ift-gftc/opentraceability'],
  'tags': ['제조 이력 추적', '시간', '지식 그래프'],
  'note': '포장의 유효 시점과 여러 의미로 쓰이는 B38을 시험합니다. 미확인 조합은 보류합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'Graphlib',
  'url': 'https://github.com/dagrejs/graphlib',
  'kind': 'project',
  'year': None,
  'aliases': ['dagrejs/graphlib'],
  'tags': ['제조 이력 추적', '시간', '지식 그래프'],
  'note': '상위 포장의 순환을 검토 사유로 기록하고 후보 연결을 보존합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'Lightkurve',
  'url': 'https://github.com/lightkurve/lightkurve',
  'kind': 'project',
  'year': None,
  'aliases': ['lightkurve/lightkurve'],
  'tags': ['제조 이력 추적', '시간', '평가·테스트'],
  'note': '관측 간격이 큰 시점을 기준으로 구간을 나누고 공백 양쪽의 비교 이웃을 분리합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'GS1 EPCIS and CBV Implementation Guideline 2.0',
  'url': 'https://ref.gs1.org/guidelines/epcis-cbv/2.0.0/',
  'kind': 'article',
  'year': 2023,
  'aliases': ['GS1 EPCIS CBV 적용 지침', 'EPCIS & CBV Implementation Guideline'],
  'tags': ['GS1', '표준', '제조 이력 추적'],
  'note': '팔레트의 출하를 근거로 제품의 이동을 추론할 때 포장과 해체 이력을 확인합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'UN/CEFACT Recommendation 20 — Codes for Units of Measure Used in International Trade',
  'url': 'https://service.unece.org/trade/uncefact/vocabulary/rec20/',
  'kind': 'format',
  'year': None,
  'aliases': ['UNECE Rec 20', 'UN/CEFACT Recommendation No. 20', '단위 공통 코드'],
  'tags': ['GS1', '표준', '데이터 계약'],
  'note': 'EPCIS 센서 수치에 쓰이는 단위 코드의 기준입니다. 코드와 물리량의 일치 여부를 분리해 검토합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'UnitUnity',
  'url': 'https://github.com/mgh128/UnitUnity',
  'kind': 'project',
  'year': None,
  'aliases': ['mgh128/UnitUnity', 'Rec 20 JSON-LD snapshot'],
  'tags': ['GS1', '검증', '데이터 계약'],
  'note': '2022년 2월 1일에 보관한 rec20.jsonld의 코드와 상태를 검사합니다. 최신 전체 목록의 적합성을 보증하지 않습니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'QUDT — Quantities, Units, Dimensions and Types',
  'url': 'https://github.com/qudt/qudt-public-repo',
  'kind': 'project',
  'year': None,
  'aliases': ['QUDT Units', 'qudt/qudt-public-repo'],
  'tags': ['검증', '표준', '온톨로지'],
  'note': 'QUDT.org의 단위 자료에서 공통 코드와 차원 벡터를 대조합니다. 각 조합의 허용 여부는 별도로 검토합니다.',
  'other': [],
  'role': 'reference'},
 {'title': 'QUDT Unit Vocabulary — Volt',
  'url': 'https://qudt.org/vocab/unit/V.html',
  'kind': 'article',
  'year': None,
  'aliases': ['unit:V', 'Volt (VLT)', '볼트 단위'],
  'tags': ['검증', '표준', '온톨로지'],
  'note': '볼트의 공통 코드 VLT와 전위차의 관계를 확인한 개별 어휘 항목입니다.',
  'other': [],
  'role': 'reference'}]


def evidence(read_lines, address):
    lines = read_lines(FILE)
    start = lines.index('<a id="evidence-v090"></a>')
    matches = [(n, text) for n, text in enumerate(lines, 1)
               if n > start + 1 and text.startswith('| [') and '](' + address in text]
    if len(matches) != 1:
        raise ValueError(f'Expected one v0.9.0 source row for {address}, found {len(matches)}')
    number, text = matches[0]
    return dict(file=FILE, line=number, url=f'{REPO}/blob/{CURRENT[1]}/{FILE}#L{number}',
                excerpt=excerpt(text))


def prepare(registry, lines_at):
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != PREVIOUS:
        raise ValueError('Expected the published EPCIS & CBV v0.8.0 snapshot')
    current = lines_at(CURRENT[1])
    counts = repin(PLUGIN, registry, CURRENT[1], lines_at(PREVIOUS[1]), current)
    sources = {s['id']: s for s in registry['sources']}
    used = {k for s in sources.values() for k in s['keys']}
    for sid, address in SHARED.items():
        entry = sources[sid]
        if canonical_key(address)['key'] not in entry['keys']:
            raise ValueError(f'Unexpected shared identity: {sid}')
        entry['note'] = entry['note'].rstrip() + ' ' + ADDITIONS[sid]
        row = evidence(current, address)
        use = next((u for u in entry['uses'] if u['plugin'] == PLUGIN), None)
        if use is None:
            entry['uses'].append(dict(plugin=PLUGIN, role='reference', evidence=[row]))
        elif any(e['url'] == row['url'] for e in use['evidence']):
            raise ValueError(f'Duplicate evidence for {sid}')
        else:
            use['evidence'].append(row)
    added = []
    for spec in NEW:
        entry = dict(spec)
        role = entry.pop('role')
        addresses = [entry['url'], *entry.pop('other')]
        keys = list(dict.fromkeys(canonical_key(address)['key'] for address in addresses))
        if used.intersection(keys) or any(k.startswith('name:') for k in keys):
            raise ValueError(f'Check source identities: {keys}')
        row = evidence(current, entry['url'])
        entry.update(id=keys[0], keys=keys, uses=[dict(plugin=PLUGIN, role=role, evidence=[row])])
        registry['sources'].append(entry)
        used.update(keys)
        added.append(keys[0])
    snap.update(version=CURRENT[0], commit=CURRENT[1], url=f'{REPO}/tree/{CURRENT[1]}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(repin=counts, shared=list(SHARED), added=added, total=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--epcis-repo', required=True, type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.epcis_repo), *parts]).decode('utf-8-sig')

    for tag, expected in (PREVIOUS, CURRENT):
        resolved = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip()
        if resolved != expected:
            parser.error(f'Unexpected revision for {tag}')

    @cache
    def lines_at(commit):
        @cache
        def read_lines(file):
            return git('show', f'{commit}:{file}').splitlines()
        return read_lines

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, lines_at)
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
