"""Pin Semantic Crosscheck v0.59.0 (from the v0.57.0 baseline, covering the
v0.58.0 and v0.59.0 reference sections) and register PurRDF and pgvector."""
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
BASE = 'c3d77caba203f1617a5a82473f21b8490847a52a'
TAG = 'v0.59.0'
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
    project('Blackcat-Informatics/purrdf', 2026, 'PurRDF', ['PurRDF SHACL engine'],
            ['SHACL', '검증'],
            'Semantic Crosscheck v0.59.0은 PurRDF 5.1.1(MIT OR Apache-2.0 OR MulanPSL-2.0, '
            'Python 3.13+)을 선택 오라클로 써서 SHACL 1.2 시험 모음의 EvalNodeExpr 276건과 '
            'Infer 42건을 실행한다. 고정 스위트 실측은 EvalNodeExpr 264건, Infer 41건 supported다.'),
    dict(id='url:http://w3id.org/rml', kind='format', title='RML vocabulary',
         url='https://w3id.org/rml/', year=None, aliases=['RML', 'RML 1.2'],
         tags=['RDF', '매핑'], keys=['url:http://w3id.org/rml', 'url:https://w3id.org/rml'],
         note='Semantic Crosscheck v0.59.0은 RML 1.2 어휘(http://w3id.org/rml/) 합성 케이스로 '
              'reifying map과 방향성 언어태그를 기록한다. RML-Core/IO/FNML은 Final Community '
              'Group Report이며 W3C Recommendation이 아니다.'),
]

REUSE = {
    'github:w3c/data-shapes': 'v0.58.0에서 핀을 4198021로 올리고 전 레인(core/sparql/node-expr/inference-rules/ui)을 열거했다.',
    'github:morph-kgc/morph-kgc': 'v0.59.0에서 2.11.0으로 올리고 RML 1.2 합성 케이스 2종을 추가했다.',
    'github:pgvector/pgvector': 'v0.59.0은 pgvector 1.0.0(PostgreSQL License) 기본값 변화를 캡처 fixture와 SQL 거리 필터 스캔으로 감지한다. 의존성은 아니다.',
    'github:datacontract/datacontract-cli': 'v0.59.0에서 1.3.0으로 올렸다. breaking 변경은 lint 경로 밖이다.',
}

def prepare(registry, commit, read_lines):
    snapshot = registry['snapshots'][PLUGIN]
    if (snapshot['version'], snapshot['commit']) != ('v0.57.0', BASE):
        raise ValueError('Expected the v0.57.0 baseline')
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
                # The cited line itself changed (e.g. a version bump in
                # THIRD_PARTY.md): relocate by the identifier URL it
                # carries and refresh the excerpt, only when unique.
                links = re.findall(r'\[[^\]]+\]\(https?://[^)\s]+\)', old)
                matches = [i for i, line in enumerate(lines, 1)
                           if links and all(link in line for link in links)]
                if len(matches) != 1:
                    raise ValueError(f'Review required for {file}#{index}')
                index, = matches
                row['excerpt'] = normalize(lines[index - 1])[:217].rstrip() + '…' if len(normalize(lines[index - 1])) > 220 else normalize(lines[index - 1])
            else:
                index, = matches
            moved += 1
        row.update(line=index, url=pin(PLUGIN, commit, file, index))

    lines = read_lines(commit, DOC)
    start, = [i for i, line in enumerate(lines) if line.startswith('## v0.58.0 ')]
    section = lines[start:]
    locations = identifiers({DOC: section})
    if locations.keys() != {s['id'] for s in NEW} | REUSE.keys():
        raise ValueError('Unexpected identity in release references')

    def evidence(sid):
        line = start + locations[sid][1]
        return dict(file=DOC, line=line, url=pin(PLUGIN, commit, DOC, line),
                    excerpt=normalize(lines[line - 1])[:217].rstrip() + '…' if len(normalize(lines[line - 1])) > 220 else normalize(lines[line - 1]))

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
    if git('rev-parse', '--verify', 'refs/tags/v0.57.0^{commit}').strip() != BASE:
        parser.error('Prior tag changed')
    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, commit, read_lines)
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps(dict(report, applied=args.apply)))


if __name__ == '__main__':
    main()
