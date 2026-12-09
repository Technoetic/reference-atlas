"""Register the node-pg-defense v0.15.1 control-49 sources and repin the v0.14.0 citations.

Same shape as update_npd0140_references.py: repin every existing node-pg-defense citation to the
new commit (excerpts byte-identical), add the sources that control 49 and the v0.15.0/1 additions
actually cite, and bump the snapshot.
"""
import argparse
from datetime import datetime, timezone
from functools import cache
import json
from pathlib import Path
import re
import subprocess

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from update_npd0140_references import (
    CATALOG_CSV,
    CATALOG_JSON,
    PLUGIN,
    PREFIX,
    REGISTRY,
    ROOT,
    TAG as PRIOR_TAG,
    _repin_keep_excerpt,
    built_catalog,
    encode,
    write_files,
)
from update_av0521_references import ARTWORK

TAG = 'v0.15.1'
PRIOR_VERSION = 'v0.14.0'
PRIOR_COMMIT = 'a28b2bde7d9d339c9d1b5d581c5648a6b3febfa9'
AV_VERSION = 'v0.68.0'
SXC_VERSION = 'v0.46.0'

REFS = 'docs/references.md'


def _cite(needle):
    return (REFS, needle)


EXISTING_UPDATES = [
    dict(
        url='https://datatracker.ietf.org/doc/draft-ietf-uta-pqc-app',
        note_append=(
            'Node PG Defense v0.15.0 also cites section 6.5 for control 49: a PQ leaf under a classical CA is only half PQ, '
            'so the trust anchor decides whether the path is PQ.'
        ),
        cites=[_cite('[draft-ietf-uta-pqc-app §6.5')],
    ),
]


NEW_SOURCES = [
    dict(
        url='https://www.rfc-editor.org/rfc/rfc10024.html',
        other_urls=[],
        kind='format',
        title='RFC 10024: PQ/T Hybrid Key Agreement for TLS 1.3',
        year=2026,
        aliases=['PQ/T hybrid key agreement', 'X25519MLKEM768'],
        tags=['보안', 'TLS', 'PQC'],
        note=(
            'Final hybrid key-agreement groups for TLS 1.3 (X25519MLKEM768, SecP256r1MLKEM768, '
            'SecP384r1MLKEM1024). Control 49 pins the group list and flags a classical-only explicit '
            'list, because PostgreSQL 18/19 ssl_groups defaults to X25519:prime256v1 and an explicit '
            'list replaces the OpenSSL default.'
        ),
        cites=[_cite('49 · 그룹 핀 | [RFC 10024')],
    ),
    dict(
        url='https://www.postgresql.org/docs/18/runtime-config-connection.html',
        other_urls=[],
        kind='article',
        title='PostgreSQL 18: Connections and Authentication (ssl_groups)',
        year=2025,
        aliases=['PostgreSQL ssl_groups'],
        tags=['문서', 'PostgreSQL'],
        note=(
            'PostgreSQL connection settings. Control 49 reads ssl_groups from postgresql.conf and the '
            'v0.15.1 fix also catches a group assignment that wraps onto the next line; the default '
            'X25519:prime256v1 is what makes a hybrid group opt-in.'
        ),
        cites=[_cite('[PostgreSQL 18 — ssl_groups]')],
    ),
    dict(
        url='https://nodejs.org/api/tls.html',
        other_urls=[],
        kind='article',
        title='Node.js tls — getEphemeralKeyInfo and checkServerIdentity',
        year=2026,
        aliases=['Node.js TLS API'],
        tags=['문서', 'Node.js'],
        note=(
            'Node.js TLS API documentation. Control 49 asks for out-of-band proof of the negotiated '
            'group via socket.getEphemeralKeyInfo(), and control 40 flags a custom checkServerIdentity '
            'that can return undefined and skip hostname verification.'
        ),
        cites=[_cite('[node:tls — socket.getEphemeralKeyInfo()]')],
    ),
    dict(
        url='https://www.postgresql.org/docs/current/monitoring-stats.html',
        other_urls=[],
        kind='article',
        title='PostgreSQL: Monitoring pg_stat_ssl',
        year=2026,
        aliases=['pg_stat_ssl'],
        tags=['문서', 'PostgreSQL'],
        note=(
            'pg_stat_ssl view reference. It has no key-exchange group column, which is why control 49 '
            'does not accept a SQL-only "PQC verified" claim and asks for a socket-level or exporter-level '
            'proof instead.'
        ),
        cites=[_cite('[PostgreSQL — pg_stat_ssl]')],
    ),
    dict(
        url='https://nodejs.org/api/webcrypto.html',
        other_urls=[],
        kind='article',
        title='Node.js WebCrypto — encapsulate, getPublicKey, supports',
        year=2026,
        aliases=['Node.js WebCrypto API'],
        tags=['문서', 'Node.js'],
        note=(
            'WebCrypto SubtleCrypto KEM surface in Node.js. Control 41 warns that subtle.encapsulate/'
            'decapsulate needs an HKDF combiner and crypto.subtle.supports(), and that an ML-KEM public '
            'key comes from subtle.getPublicKey() rather than a raw-public KeyObject export.'
        ),
        cites=[_cite('[Node.js WebCrypto — encapsulate·getPublicKey·supports]')],
    ),
    dict(
        url='https://csrc.nist.gov/pubs/sp/800/38/d/final',
        other_urls=[],
        kind='paper',
        title='NIST SP 800-38D: Galois/Counter Mode (GCM) and GMAC',
        year=2007,
        aliases=['SP 800-38D', 'GCM IV requirements'],
        tags=['보안', '표준'],
        note=(
            'GCM specification. Section 8 recommends 96-bit IVs while accepting any length; control 42 '
            'therefore flags a literal AEAD nonce shorter than 96 bits, an 8- or 10-byte mistake that '
            'runtime never reports.'
        ),
        cites=[_cite('[NIST SP 800-38D §8.2 (GCM IV)]')],
    ),
    dict(
        url='https://docs.oasis-open.org/kmip/kmip-profiles/v3.0/kmip-profiles-v3.0.pdf',
        other_urls=[],
        kind='format',
        title='OASIS KMIP Profiles v3.0 (CSD02)',
        year=2026,
        aliases=['KMIP profiles 3.0', 'Quantum Safe Authentication Suite'],
        tags=['보안', '표준'],
        note=(
            'KMIP conformance profiles. The v3.0 Quantum Safe Authentication Suite admits only the '
            'three RFC 10024 hybrid groups and names ML-KEM/ML-DSA/SLH-DSA; the KMIP 2.1 "Quantum Safe" '
            'profile predates ML-KEM (McEliece/SPHINCS-256), which control 44 now distinguishes.'
        ),
        cites=[_cite('[OASIS KMIP Profiles v3.0 (CSD02)]')],
    ),
    dict(
        url='https://cyclonedx.org/docs/1.6/json/',
        other_urls=[],
        kind='format',
        title='CycloneDX 1.6 JSON schema (cryptoProperties / CBOM)',
        year=2024,
        aliases=['CycloneDX CBOM', 'CycloneDX 1.6'],
        tags=['형식', '보안'],
        note=(
            'CycloneDX 1.6 adds cryptoProperties for crypto assets (assetType, primitive, '
            'nistQuantumSecurityLevel 0-6, key state), which is the machine-checkable shape control 46 '
            'asks a CBOM to follow.'
        ),
        cites=[_cite('[CycloneDX 1.6 cryptoProperties]')],
    ),
    dict(
        url='https://www.ncsc.go.kr/',
        other_urls=[],
        kind='article',
        title='NCSC post-quantum transition guide (draft, 2026-11-16)',
        year=2026,
        aliases=['국가사이버안보센터', 'NCSC'],
        tags=['보안', 'PQC'],
        note=(
            'Korea National Cyber Security Center. The 2026-11-16 transition-guide drafts move the '
            'critical-system target to 2031 and add a prioritisation method; control 46 cites the draft '
            'as a draft, since the final versions are due in 2027.'
        ),
        cites=[_cite('[NCSC 양자내성암호 전환 가이드북 초안 (2026-11-16)]')],
    ),
    dict(
        url='https://www.kpqc.or.kr/',
        other_urls=[],
        kind='project',
        title='KpqC (Korean post-quantum cryptography)',
        year=2026,
        aliases=['KpqC', 'SMAUG-T', 'NTRU+', 'HAETAE', 'AIMer'],
        tags=['보안', 'PQC'],
        note=(
            'KpqC algorithm programme. The four selected candidates (SMAUG-T, NTRU+, HAETAE, AIMer) are '
            'still standardization-era targets, so control 46 treats the parameters as moving: AIMer '
            'replaced AIM2 with AIM3 in v3.0 after a 2026 attack.'
        ),
        cites=[_cite('| 46 · 한국 전환 |')],
    ),
    dict(
        url='https://www.rfc-editor.org/rfc/rfc9802.html',
        other_urls=[],
        kind='format',
        title='RFC 9802: Use of the HSS/LMS Hash-Based Signature Algorithm in X.509',
        year=2025,
        aliases=['HSS in X.509', 'LMS in X.509'],
        tags=['보안', '표준'],
        note=(
            'HSS/LMS certificates. Control 47 asks for a persisted one-time-signature index ledger: a '
            'reserve-then-sign step that survives a SIGKILLed worker or a restored snapshot, because an '
            'in-memory counter can replay an index.'
        ),
        cites=[_cite('[RFC 9802 §4 (HSS index 관리)]')],
    ),
    dict(
        url='https://csrc.nist.gov/pubs/sp/800/208/final',
        other_urls=[],
        kind='paper',
        title='NIST SP 800-208: Recommendation for Stateful Hash-Based Signature Schemes',
        year=2020,
        aliases=['SP 800-208', 'stateful hash-based signatures'],
        tags=['보안', '표준'],
        note=(
            'Stateful hash-based signature guidance (LMS/HSS, XMSS). Control 47 and control 49 use it '
            'for the one-time-key index rule: one signer, a persistent counter, and no parallel reuse.'
        ),
        cites=[_cite('[SP 800-208 §7]')],
    ),
    dict(
        url='https://googlechrome.github.io/chromerootprogram/cqrp/policy/',
        other_urls=[],
        kind='article',
        title='Chrome Quantum-resistant Root Program policy v1.0.0',
        year=2026,
        aliases=['CQRP', 'Chrome root program'],
        tags=['보안', 'TLS'],
        note=(
            'Chrome root-program policy for PQ certificates. It separates private PKI (where ML-DSA '
            'X.509 already works) from public endpoints (planned around Merkle Tree Certificates), which '
            'is the split control 49 keeps when judging whether a chain is PQ end to end.'
        ),
        cites=[_cite('[Chrome Quantum-resistant Root Program policy v1.0.0]')],
    ),
]


def prepare(registry, artwork, commit, read_lines):
    snap = registry['snapshots'][PLUGIN]
    if registry['snapshots']['agentic-vault']['version'] != AV_VERSION:
        raise ValueError('Expected agentic-vault ' + AV_VERSION)
    if registry['snapshots']['semantic-crosscheck']['version'] != SXC_VERSION:
        raise ValueError('Expected semantic-crosscheck ' + SXC_VERSION)
    if (snap['version'], snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected published {PRIOR_VERSION} baseline ({PRIOR_COMMIT})')

    remapped, prior_rows, moved = _repin_keep_excerpt(registry, read_lines, commit)
    for asset in artwork['assets']:
        for field in ('evidenceUrls', 'currentEvidenceUrls', 'generationEvidenceUrls'):
            if field in asset:
                asset[field] = [remapped.get(u, u) if u.startswith(PREFIX) else u for u in asset[field]]

    by_key = {k: s for s in registry['sources'] for k in s.get('keys', [s['id']])}
    for spec in EXISTING_UPDATES:
        ident = canonical_key(spec['url'])
        source = by_key[ident['key']]
        use = next(u for u in source['uses'] if u['plugin'] == PLUGIN)
        for file, needle in spec['cites']:
            hits = [(i, line) for i, line in enumerate(read_lines(file), 1) if needle in line]
            if len(hits) != 1:
                raise ValueError(f"Expected one citation of {needle!r} in {file}, found {len(hits)}")
            number, line = hits[0]
            row = dict(file=file, line=number, url=f'{PREFIX}{commit}/{file}#L{number}',
                       excerpt=' '.join(line.strip().split())[:280])
            if row['url'] not in {e['url'] for e in use['evidence']}:
                use['evidence'].append(row)
        append = spec['note_append']
        if append not in source['note']:
            source['note'] = source['note'].rstrip() + ' ' + append

    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s.get('keys', [s['id']])}
    added = {}
    for spec in NEW_SOURCES:
        keys = []
        for address in [spec['url'], *spec['other_urls']]:
            ident = canonical_key(address)
            if ident is None:
                raise ValueError(f'No canonical key for {address}')
            if ident['key'] not in keys:
                keys.append(ident['key'])
        sid = keys[0]
        if sid in existing_ids or any(k in existing_keys for k in keys):
            raise ValueError(f'Source or key already exists: {keys}')
        evidence = []
        for file, needle in spec['cites']:
            hits = [(i, line) for i, line in enumerate(read_lines(file), 1) if needle in line]
            if len(hits) != 1:
                raise ValueError(f'Expected one citation of {needle!r} in {file}, found {len(hits)}')
            number, line = hits[0]
            evidence.append(dict(file=file, line=number,
                                 url=f'{PREFIX}{commit}/{file}#L{number}',
                                 excerpt=' '.join(line.strip().split())[:280]))
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            keys=keys, aliases=spec['aliases'], tags=spec['tags'], note=spec['note'],
            uses=[dict(plugin=PLUGIN, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)

    snap.update(version=TAG, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    registry['updatedAt'] = datetime.now(timezone.utc).isoformat()
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(rebound=prior_rows, moved=moved, added=added, total=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugin', type=Path)
    parser.add_argument('commit')
    parser.add_argument('--public-ref', default=f'refs/tags/{TAG}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{40}', args.commit):
        parser.error('Expected a full Git commit ID')

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.plugin), *parts]).decode('utf-8')

    if args.apply:
        resolved = git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip()
        if resolved != args.commit:
            parser.error('The verified public ref must resolve to the supplied commit')

    @cache
    def read_lines(file):
        return git('show', f'{args.commit}:{file}').split('\n')

    registry = json.loads((ROOT / REGISTRY).read_text(encoding='utf-8'))
    artwork = json.loads((ROOT / ARTWORK).read_text(encoding='utf-8'))
    report = prepare(registry, artwork, args.commit, read_lines)
    encoded = encode(registry)
    catalog_json, catalog_csv = built_catalog(encoded)
    if args.apply:
        write_files({ROOT / REGISTRY: encoded, ROOT / ARTWORK: encode(artwork),
                     ROOT / CATALOG_JSON: catalog_json, ROOT / CATALOG_CSV: catalog_csv})
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
