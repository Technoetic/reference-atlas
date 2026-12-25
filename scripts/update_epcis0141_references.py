"""Pin EPCIS & CBV v0.14.1 in Reference Atlas.

Repins every existing epcis citation from v0.13.0 to the published v0.14.1
commit (which carries all v0.14.0 features plus the verified Romano et al.
arXiv:2110.08205 citation fix), registers the 10 new sources introduced by
v0.14.0/v0.14.1, and adds v0.14.0 evidence rows to existing BioQ and QUDT
sources. Writes atomically via sync_releases.publish.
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
import sync_releases  # noqa: E402

REGISTRY = Path('data/registry.source.json')

UPDATES = {
    'epcis': {
        'repo': 'EPCIS-CBV',
        'prior_version': 'v0.13.0',
        'prior_commit': '7ee3667c3e3603af1e9d9d3623c64fab82a69e7f',
        'tag': 'v0.14.1',
        'commit': '6f8512dc0a84ed0c1792c4d334e17f6c29a38825',
    },
}

NEW_SOURCES = [
    {
        'url': 'https://www.rfc-editor.org/rfc/rfc8785',
        'kind': 'format',
        'title': 'RFC 8785: JSON Canonicalization Scheme (JCS)',
        'year': 2020,
        'aliases': ['RFC 8785', 'JCS'],
        'tags': ['제조 이력 추적', '서명', '표준'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'rfc-editor.org/rfc/rfc8785'),
            ],
        },
        'note': (
            'IETF JSON Canonicalization Scheme (JCS) specifying UTF-16 code-unit key sorting and '
            'ES2015 deterministic number serialization. EPCIS & CBV v0.14.0/v0.14.1 implements '
            'RFC 8785 directly in kits/full/epcis/signing.cjs with zero external dependencies for '
            'offline eddsa-jcs-2022 signing and transparency-log leaf hashing.'
        ),
    },
    {
        'url': 'https://www.w3.org/TR/vc-data-integrity/',
        'kind': 'format',
        'title': 'Verifiable Credential Data Integrity 1.0',
        'year': 2025,
        'aliases': ['W3C VC Data Integrity 1.0', 'DataIntegrityProof'],
        'tags': ['제조 이력 추적', '서명', '표준'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'w3.org/TR/vc-data-integrity/'),
            ],
        },
        'note': (
            'W3C Recommendation defining DataIntegrityProof envelopes for securing Verifiable '
            'Credentials and JSON artifacts. EPCIS & CBV v0.14.0/v0.14.1 adopts its opt-in proof '
            'structure for DTE envelopes, validation receipts, judgment profiles and generic '
            'artifacts offline against caller-supplied public keys (no remote DID or status-list resolution).'
        ),
    },
    {
        'url': 'https://www.w3.org/TR/vc-di-eddsa/',
        'kind': 'format',
        'title': 'Data Integrity EdDSA Cryptosuites v1.0',
        'year': 2025,
        'aliases': ['W3C vc-di-eddsa', 'eddsa-jcs-2022'],
        'tags': ['제조 이력 추적', '서명', '표준'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'w3.org/TR/vc-di-eddsa/'),
            ],
        },
        'note': (
            'W3C Recommendation specifying the eddsa-jcs-2022 cryptosuite: '
            'SHA-256(JCS(proofConfig)) || SHA-256(JCS(unsecuredDocument)) signed with Ed25519 '
            'and encoded in multibase Base58btc (z). EPCIS & CBV v0.14.0/v0.14.1 implements '
            'eddsa-jcs-2022 via Node.js 22 native node:crypto without implementing eddsa-rdfc-2022.'
        ),
    },
    {
        'url': 'https://www.rfc-editor.org/rfc/rfc9943',
        'kind': 'format',
        'title': 'RFC 9943: An Architecture for Trustworthy and Transparent Digital Supply Chains',
        'year': 2026,
        'aliases': ['RFC 9943', 'IETF SCITT Architecture'],
        'tags': ['제조 이력 추적', '검증', '표준'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'rfc-editor.org/rfc/rfc9943'),
            ],
        },
        'note': (
            'IETF SCITT architecture for append-only supply-chain transparency logs and verifiable '
            'statements. EPCIS & CBV v0.14.0/v0.14.1 adapts the append-only Merkle log and '
            'consistency-proof architecture locally in kits/full/epcis/transparency.cjs without '
            'running a network SCITT transparency service or witness gossip protocol.'
        ),
    },
    {
        'url': 'https://www.rfc-editor.org/rfc/rfc9942',
        'kind': 'format',
        'title': 'RFC 9942: CBOR Object Signing and Encryption (COSE) Receipts',
        'year': 2026,
        'aliases': ['RFC 9942', 'IETF SCITT Receipts'],
        'tags': ['제조 이력 추적', '검증', '표준'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'rfc-editor.org/rfc/rfc9942'),
            ],
        },
        'note': (
            'IETF specification for Merkle inclusion receipts and transparency checkpoints. '
            'EPCIS & CBV v0.14.0/v0.14.1 mirrors the offline inclusion-receipt and prefix-consistency '
            'verification pattern over domain-separated SHA-256 JSON receipts (0x00/0x01) without '
            'binary COSE/CBOR encoding.'
        ),
    },
    {
        'url': 'https://arxiv.org/abs/1509.07267',
        'other_urls': ['https://www.ivoa.net/documents/VOUnits/'],
        'kind': 'paper',
        'title': 'IVOA recommendation: Units in the VO',
        'year': 2015,
        'aliases': ['VOUnits', 'arXiv:1509.07267'],
        'tags': ['제조 이력 추적', '단위', '검증'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'arxiv.org/abs/1509.07267'),
            ],
        },
        'note': (
            'IVOA standard for unambiguous machine-readable unit semantics and deprecated-unit '
            'flagging (Demleitner, Derriere, Gray, Louys, Ochsenbein). EPCIS & CBV v0.14.0/v0.14.1 applies '
            'its strict same-quantity conversion and deprecated-unit audit discipline in '
            'cbv/unit-convert.cjs without implementing an arbitrary compound VOUnits parser.'
        ),
    },
    {
        'url': 'https://github.com/ucum-org/ucum',
        'kind': 'project',
        'title': 'Unified Code for Units of Measure (UCUM)',
        'year': 2022,
        'aliases': ['UCUM'],
        'tags': ['제조 이력 추적', '단위', '표준'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'github.com/ucum-org/ucum'),
            ],
        },
        'note': (
            'Reference specification and code system for unambiguous unit conversion and '
            'affine-scale separation. EPCIS & CBV v0.14.0/v0.14.1 references its discipline for '
            'blocking cross-quantity conversions (e.g. Energy JOU vs Torque NU) and affine '
            'temperature ratios in weightedBlastRadius --convert-units.'
        ),
    },
    {
        'url': 'https://arxiv.org/abs/2312.08817',
        'kind': 'paper',
        'title': 'Gamma-ray burst detection with Poisson-FOCuS and other trigger algorithms',
        'year': 2023,
        'aliases': ['Poisson-FOCuS', 'arXiv:2312.08817'],
        'tags': ['제조 이력 추적', '시계열', '이상 탐지'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'arxiv.org/abs/2312.08817'),
            ],
        },
        'note': (
            'Dilillo, Ward, Eckley, Fearnhead et al. study on streaming FOCuS changepoint '
            'detection. EPCIS & CBV v0.14.0/v0.14.1 adopts the causal online pruning principle '
            'in sensor-focus.cjs (sensorTraceAnomaly --method focus-online) to guarantee 0/420 '
            'prefix-monotonicity violations on holdout sensor traces without adopting the '
            'gamma-ray Poisson background model.'
        ),
    },
    {
        'url': 'https://arxiv.org/abs/2110.08205',
        'kind': 'paper',
        'title': 'Fast Online Changepoint Detection via Functional Pruning CUSUM statistics',
        'year': 2021,
        'aliases': ['Gaussian-FOCuS', 'FOCuS', 'arXiv:2110.08205'],
        'tags': ['제조 이력 추적', '시계열', '이상 탐지'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'arxiv.org/abs/2110.08205'),
            ],
        },
        'note': (
            'Romano, Eckley, Fearnhead, Rigaill (JMLR 2023) quadratic functional-pruning CUSUM '
            '(Gaussian-FOCuS) algorithm. EPCIS & CBV v0.14.0/v0.14.1 implements the exact '
            'two-sided concave upper-envelope quadratic pruning rule in kits/full/epcis/sensor-focus.cjs '
            'with causal warmup median/MAD baseline and post-alarm reset.'
        ),
    },
    {
        'url': 'https://arxiv.org/abs/1304.6616',
        'kind': 'paper',
        'title': 'Weighted statistical parameters for irregularly sampled time series',
        'year': 2013,
        'aliases': ['arXiv:1304.6616', 'Rimoldini 2013'],
        'tags': ['제조 이력 추적', '시계열', '통계'],
        'cites': {
            'epcis': [
                ('docs/references.md', 'arxiv.org/abs/1304.6616'),
            ],
        },
        'note': (
            'Rimoldini (2013) weighted mean, variance and effective-sample-size formulation for '
            'unevenly spaced time series. EPCIS & CBV v0.14.0/v0.14.1 implements opt-in '
            'trapezoidal interval weighting and Kish n_eff in sensor-focus.cjs '
            '(sensorTraceAnomaly --interval-weighted) to expose burst-sampling bias without '
            'altering default k-NN alerts.'
        ),
    },
]

ADD_USES = [
    ('url:https://bioq.bio/docs', 'docs/references.md', 'BioQ (`/ot_stage_basis`)'),
    ('github:qudt/qudt-public-repo', 'docs/references.md', 'arxiv.org/abs/1509.07267'),
]

NOTE_ADDITIONS = {
    'url:https://bioq.bio/docs': (
        'EPCIS & CBV v0.14.0/v0.14.1 adapts the /ot_stage_basis decomposition pattern into '
        'contracts statusBasis (basis.cjs), ranking direct serial/class scans, transformation '
        'outputs, container-inferred states and retracted events to flag weak-basis promotions offline.'
    ),
    'github:qudt/qudt-public-repo': (
        'EPCIS & CBV v0.14.0/v0.14.1 extends verification of the same digest-pinned QUDT file to '
        'extract and verify all 112 conversionMultiplier/conversionOffset factors in '
        'cbv/unit-conversions.json for exact same-measurement conversions and weightedBlastRadius --convert-units.'
    ),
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
    repo = UPDATES[plugin]['repo']
    return dict(
        file=file,
        line=no,
        url=f'https://github.com/Technoetic/{repo}/blob/{commit}/{file}#L{no}',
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
    prefix = f"https://github.com/Technoetic/{UPDATES[plugin]['repo']}/blob/"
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


def add_existing_uses(registry: dict, commits: dict, lines_at) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    added = {}
    for sid, file, needle in ADD_USES:
        source = by_id[sid]
        evidence = find_single_line(lines_at('epcis', commits['epcis']),
                                    commits['epcis'], file, needle, 'epcis')
        use = next((u for u in source['uses'] if u['plugin'] == 'epcis'), None)
        if use is None:
            use = dict(plugin='epcis', role='reference', evidence=[])
            source['uses'].append(use)
        if any(row['url'] == evidence['url'] for row in use['evidence']):
            raise ValueError(f'evidence already present for {sid}')
        use['evidence'].append(evidence)
        added[sid] = len(use['evidence'])
    for sid, addition in NOTE_ADDITIONS.items():
        source = by_id[sid]
        if addition not in source.get('note', ''):
            source['note'] = (source.get('note', '').rstrip() + ' ' + addition).strip()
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
        }
    report['new'] = add_new_sources(registry, commits, lines_at)
    report['added_uses'] = add_existing_uses(registry, commits, lines_at)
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
    parser.add_argument('--epcis-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    repos = {'epcis': args.epcis_repo}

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
