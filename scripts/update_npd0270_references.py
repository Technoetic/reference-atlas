"""Pin Node PG Defense v0.27.0 in Reference Atlas.

Repins every existing node-pg-defense citation from v0.26.0 to the published
v0.27.0 commit, appends the v0.27.0 evidence rows to the existing BioQ, AstroQ,
OpenSSL 3.5 advisory, KISA KNVD, brianc/node-postgres and PostgreSQL 18.6
release sources (adding the new OpenAPI and OpenSSL SecAdv URL keys), and
registers the newly cited primary sources from docs/references.md: ePrint
2026/1147, 2025/1956, 2024/1522, 2025/2025 and PostgreSQL CVE-2026-19385.
Writes atomically via sync_releases.publish.
"""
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

from build_catalog import merge_sources  # noqa: E402
from reference_identity import canonical_key, validate_catalog  # noqa: E402
from sync_releases import publish  # noqa: E402
from update_npd0250_references import find_single_line, repin  # noqa: E402

REGISTRY = Path('data/registry.source.json')
PLUGIN = 'node-pg-defense'
PREVIOUS = ('v0.26.0', '69d0e858a4cd9dc6f7b60bc6284da9fc139b8c21')
CURRENT = ('v0.27.0', '9a9826c72fe29bef9d21c40db973c98dd20ab013')

EXISTING_UPDATES = [
    {
        'id': 'url:https://bioq.bio/docs',
        'role': 'reference',
        'cites': [('docs/references.md', 'bioq.bio/static/openapi.json')],
        'add_keys': ['url:https://bioq.bio/static/openapi.json'],
        'add_aliases': ['https://bioq.bio/static/openapi.json', 'BioQ OpenAPI'],
        'note_append': (
            ' Node PG Defense v0.27.0 cites the BioQ OpenAPI document '
            '(/ot_evidence, /gtex_demography, /codon/health) beside the API docs only as a '
            'format reference for the evidenceTriangulation, cohortBiasSlice, '
            'periodicTimingSignal and surfaceHealthGate offline report contracts '
            '(lib/contracts.cjs, scripts/pg-defense.cjs); no runtime calls or code copying.'
        ),
    },
    {
        'id': 'url:https://astroq.ai3discovery.com/docs',
        'role': 'reference',
        'cites': [('docs/references.md', 'astroq.us/openapi.json')],
        'add_keys': ['url:https://astroq.us/openapi.json'],
        'add_aliases': ['https://astroq.us/openapi.json', 'AstroQ OpenAPI'],
        'note_append': (
            ' Node PG Defense v0.27.0 cites the AstroQ OpenAPI document (/periodogram, '
            '/health) only as a format reference for the periodicTimingSignal and '
            'surfaceHealthGate offline report contracts (lib/contracts.cjs, '
            'scripts/pg-defense.cjs); no runtime calls or code copying.'
        ),
    },
    {
        'id': 'url:https://openssl-library.org/news/vulnerabilities-3.5',
        'role': 'reference',
        'cites': [('docs/references.md', 'secadv/20261117.txt')],
        'add_keys': [
            'url:https://openssl-library.org/news/secadv/20261117.txt',
            'url:https://openssl-library.org/news/secadv/20261124.txt',
        ],
        'add_aliases': [
            'OpenSSL SecAdv 2026-11-17',
            'OpenSSL SecAdv 2026-11-24',
            'https://openssl-library.org/news/secadv/20261117.txt',
            'https://openssl-library.org/news/secadv/20261124.txt',
        ],
        'note_append': (
            ' Node PG Defense v0.27.0 expands OPENSSL_ADVISORIES to 15 advisories, adding '
            'CVE-2026-95691, 95692, 107493, 107494, 107496, 120667 (4.0/4.1 only), 121482, '
            '123780 (4.0/4.1 only) and 124709 from the KISA KNVD 2026-12-02 OpenSSL notice '
            'with OpenSSL SecAdv 2026-11-10, 2026-11-17, 2026-11-24 and 2026-12-01 '
            '(lib/pqc-runtime-evidence.cjs, lib/config-scan.cjs); the 3.5.10 / 4.0.4 / 4.1.1 '
            'floors are unchanged.'
        ),
    },
    {
        'id': 'url:https://knvd.krcert.or.kr/info/cve',
        'role': 'reference',
        'cites': [('docs/references.md', '11종')],
        'note_append': (
            ' Node PG Defense v0.27.0 (control 30) cross-checks the KISA KNVD 2026-12-02 '
            'OpenSSL notice (11 CVEs) and PostgreSQL CVE-2026-19385.'
        ),
    },
    {
        'id': 'github:brianc/node-postgres',
        'role': 'reference',
        'cites': [
            ('docs/references.md', 'brianc/node-postgres/pull/3746'),
            ('docs/references.md', 'brianc/node-postgres/issues/3655'),
            ('docs/references.md', 'brianc/node-postgres/issues/3651'),
            ('docs/references.md', 'CHANGELOG.md'),
        ],
        'note_append': (
            ' Node PG Defense v0.27.0 (controls 30, 36 and 40) adds static option checks for '
            'libpq channel_binding/require_auth from unmerged PR #3746 (2026-12-10, no '
            'version floor), the scramMaxIterations SCRAM iteration cap from issue #3655 and '
            'PR #3677 (included in pg 8.21.0 per its CHANGELOG), and the connection-string '
            'sslcert/sslkey/sslrootcert file read from issue #3651; the pg >= 8.21.0 floor '
            'is unchanged.'
        ),
    },
    {
        'id': 'url:https://www.postgresql.org/about/news/postgresql-186-1711-1615-1519-1424-and-19-beta-3-released-3365',
        'role': 'reference',
        'cites': [('docs/references.md', 'CVE-2026-19385')],
        'note_append': (
            ' Node PG Defense v0.27.0 (control 30) adds CVE-2026-19385 (pg_dump heap buffer '
            'overflow, CVSS 8.8, fixed in 18.6/17.11/16.15/15.19/14.24) to the container '
            'message and verification steps; the existing 18.7/17.12 floor already covers it.'
        ),
    },
]

NEW_SOURCES = [
    {
        'kind': 'paper',
        'title': 'FATT Chance: On the Robustness of Standalone and Hybrid ML-KEM Key Exchange in TLS 1.3',
        'url': 'https://eprint.iacr.org/2026/1147',
        'year': 2026,
        'aliases': [
            'ePrint 2026/1147',
            'FATT Chance',
            'Standalone and Hybrid ML-KEM Key Exchange in TLS 1.3',
        ],
        'tags': ['보안', 'PQC', 'TLS'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2026/1147')],
        'note': (
            'IACR ePrint 2026/1147 by Nadim Kobeissi (Symbolic Software, received 2026-06-02, '
            'revised 2026-06-08, CC BY-NC 4.0) extending the reftls ProVerif models with a '
            'faithful non-commutative KEM to analyze classical (EC)DHE, standalone ML-KEM and '
            'hybrid key exchange in TLS 1.3 as unbounded concurrent sessions. Standalone '
            'ML-KEM is a single point of failure: with the sole key-exchange secret exposed '
            'and no PSK salting the key schedule the server Finished message is forgeable, '
            'reusing an ML-KEM key forfeits forward secrecy, and the hybrid stays secure as '
            'long as either component survives. Node PG Defense v0.27.0 (controls 39 and 41, '
            'lib/pqc-scan.cjs, lib/controls.cjs) reports standalone ML-KEM groups without a '
            'hybrid prefix (ssl_groups = MLKEM768, ecdhCurve MLKEM768) as review signals and '
            'recommends hybrid groups with a fresh ephemeral ML-KEM key per handshake; no code '
            'is copied and no runtime calls are made.'
        ),
    },
    {
        'kind': 'paper',
        'title': 'A Chosen-Ciphertext Side-Channel Attack on Shuffled CRYSTALS-Kyber',
        'url': 'https://eprint.iacr.org/2025/1956',
        'year': 2025,
        'aliases': ['ePrint 2025/1956', 'Shuffled CRYSTALS-Kyber CCA', 'Shuffled Kyber CCA'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2025/1956')],
        'note': (
            'IACR ePrint 2025/1956 by Hao Zhang, Zewen Ye, Teng Wang, Yuanming Zhang, Tianyu '
            'Wang, Chengxuan Wang and Kejie Huang (Zhejiang University, received 2025-10-20, '
            'revised 2025-10-21, CC BY-NC 4.0) presenting a chosen-ciphertext side-channel '
            'attack on ML-KEM implementations with Fisher-Yates shuffled polynomial reduction: '
            'an MLP Hamming-weight classifier reaches 97.11% accuracy and full key recovery '
            'succeeds with an average of 10 + 354 × 3 ciphertext queries at a 97.98% success '
            'rate, 95.36% less effort than bit-flip techniques, because statistical features '
            'persist through shuffling. Node PG Defense v0.27.0 (controls 41 and 67, '
            'lib/pqc-scan.cjs) separates shuffling markers (shuffling, shuffleOnly, reason '
            'shuffle_only) from the three blinding/fault axes, records them in CBOM '
            'countermeasures.shuffling and never treats shuffling alone as completion of CCA '
            'countermeasures; no code is copied.'
        ),
    },
    {
        'kind': 'paper',
        'title': 'Mind the Faulty Keccak: A Practical Fault Injection Attack Scheme Apply to All Phases of ML-KEM and ML-DSA',
        'url': 'https://eprint.iacr.org/2024/1522',
        'year': 2024,
        'aliases': ['ePrint 2024/1522', 'Mind the Faulty Keccak', 'Faulty Keccak'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2024/1522')],
        'note': (
            'IACR ePrint 2024/1522 by Yuxuan Wang, Jintong Yu, Shipei Qu, Xiaolin Zhang, '
            'Xiaowei Li, Chi Zhang and Dawu Gu (Shanghai Jiao Tong University, received '
            '2024-09-27, revised 2025-02-13, CC BY 4.0) showing that loop-abort faults in '
            'Keccak enable six attacks on ML-KEM and five on ML-DSA across key generation, '
            'encapsulation, decapsulation, signing and verification: the faults are induced on '
            'ARM Cortex-M0+/M3/M4/M33 with 89.5% success and every proposed attack then '
            'succeeds with 100% probability. Node PG Defense v0.27.0 (controls 41, 67 and 73, '
            'lib/pqc-scan.cjs) adds a keccakIntegrity (impl/openssl/unknown) sub-item, flags '
            'direct Keccak/SHAKE loops without a keccak-integrity marker (doubleHashCheck, '
            'loopCountGuard) and states that native OpenSSL does not carry an assurance of '
            'physical fault resistance from this tool; no code is copied.'
        ),
    },
    {
        'kind': 'paper',
        'title': 'Migration to Post-Quantum Cryptography: From ECDSA to ML-DSA',
        'url': 'https://eprint.iacr.org/2025/2025',
        'year': 2025,
        'aliases': ['ePrint 2025/2025', 'From ECDSA to ML-DSA', 'ECDSA to ML-DSA migration'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2025/2025')],
        'note': (
            'IACR ePrint 2025/2025 by Daniel Dinu (Intel, received 2025-10-31, approved '
            '2025-11-03, CC BY 4.0) analyzing implementation attacks (side channel and fault '
            'injection) and countermeasures for ECDSA and ML-DSA signature generation during '
            'the post-quantum migration. Node PG Defense v0.27.0 (controls 63 and 73, '
            'lib/pqc-transition-evidence.cjs) records an IMPLEMENTATION_ATTACK_MAP showing '
            'that ECDSA nonce uniqueness and scalar blinding do not carry over to ML-DSA '
            '(carriedOver: false) and requires fresh evidence for six items: hedged '
            'randomization, rejection-sampling timing (CT-KAT robust), hint verification, '
            'verifyAfterSign/fault detection, secret buffer zeroization and Keccak integrity; '
            'no code is copied.'
        ),
    },
    {
        'kind': 'article',
        'title': 'PostgreSQL Security Information — CVE-2026-19385 (pg_dump heap buffer overflow executes arbitrary code)',
        'url': 'https://www.postgresql.org/support/security/CVE-2026-19385/',
        'year': 2026,
        'aliases': ['CVE-2026-19385', 'PostgreSQL CVE-2026-19385'],
        'tags': ['SQL', '보안·안전', '신뢰성'],
        'cites': [('docs/references.md', 'CVE-2026-19385')],
        'note': (
            'PostgreSQL security advisory CVE-2026-19385 (CVSS 3.0 8.8, '
            'AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H, client component): a heap buffer overflow '
            'in PostgreSQL pg_dump when handling long function transform lists lets an object '
            'creator execute arbitrary code as the operating system user running pg_dump; '
            'fixed in 18.6, 17.11, 16.15, 15.19 and 14.24 (2026-08-13). Node PG Defense '
            'v0.27.0 (control 30, lib/advisories.cjs, lib/controls.cjs) names it in the '
            'PostgreSQL container message and verification steps (running pg_dump for '
            'untrusted databases under an isolated OS account) and notes that the existing '
            '18.7/17.12/16.16/15.20 floor already covers it.'
        ),
    },
]


def apply_existing_updates(registry: dict, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    updated = {}
    for spec in EXISTING_UPDATES:
        source = by_id.get(spec['id'])
        if source is None:
            raise ValueError(f'Missing existing source {spec["id"]}')
        evidence = [find_single_line(read_lines, commit, f, n, PLUGIN) for f, n in spec['cites']]
        use = next((u for u in source['uses'] if u['plugin'] == PLUGIN), None)
        if use is None:
            source['uses'].append(dict(plugin=PLUGIN, role=spec['role'], evidence=evidence))
        else:
            use['role'] = spec['role']
            seen = {(r['file'], r['line']) for r in use['evidence']}
            use['evidence'].extend(r for r in evidence if (r['file'], r['line']) not in seen)
        for key in spec.get('add_keys', []):
            if key not in source['keys']:
                source['keys'].append(key)
        for alias in spec.get('add_aliases', []):
            if alias not in source['aliases']:
                source['aliases'].append(alias)
        if spec.get('note_append') and spec['note_append'].strip() not in source.get('note', ''):
            source['note'] = source.get('note', '') + spec['note_append']
        updated[spec['id']] = len(evidence)
    return updated


def add_new_sources(registry: dict, commit: str, read_lines) -> dict:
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
        evidence = [find_single_line(read_lines, commit, f, n, PLUGIN) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            tags=spec['tags'], keys=keys, aliases=spec['aliases'], note=spec['note'],
            uses=[dict(plugin=PLUGIN, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, lines_at) -> dict:
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != PREVIOUS:
        raise ValueError('Expected the pinned Node PG Defense v0.26.0 snapshot')
    old_lines = lines_at(PREVIOUS[1])
    new_lines = lines_at(CURRENT[1])
    counts = repin(PLUGIN, registry, CURRENT[1], old_lines, new_lines)
    existing = apply_existing_updates(registry, CURRENT[1], new_lines)
    added = add_new_sources(registry, CURRENT[1], new_lines)
    version, commit = CURRENT
    snap.update(version=version, commit=commit,
                url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(version=version, commit=commit, repinned=counts, existing=existing,
                added=added, merged=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--npd-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.npd_repo), *parts]).decode('utf-8-sig')

    for tag, expected in (PREVIOUS, CURRENT):
        actual = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip()
        if actual != expected:
            parser.error(f'{tag} resolved to {actual}, expected {expected}')

    def lines_at(commit):
        @cache
        def lines(file):
            return git('show', f'{commit}:{file}').lstrip('\ufeff').split('\n')
        return lines

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, lines_at)
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps({**report, 'applied': args.apply}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
