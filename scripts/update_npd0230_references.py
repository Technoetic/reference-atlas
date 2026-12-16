"""Pin node-pg-defense v0.23.0 in Reference Atlas.

Repins every existing node-pg-defense citation from v0.19.0 to the published
v0.23.0 commit, links 4 cross-axis sources (arXiv:2612.11578,
google-research/symmetric-q-stability-lean, pgbouncer.org/config.html,
ECMA-424), appends v0.20.0..v0.23.0 evidence rows and alias keys to existing
node-pg-defense sources, and registers all 43 newly cited primary sources across
v0.20.0, v0.21.0, v0.22.0, and v0.23.0. Writes atomically via
sync_releases.publish.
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

PLUGIN = 'node-pg-defense'
PREFIX = f'https://github.com/Technoetic/{PLUGIN}/blob/'
PRIOR_VERSION = 'v0.19.0'
PRIOR_COMMIT = 'b21e98d6f77afd645034c6d1c9f1011f89598b5c'
TAG = 'v0.23.0'

ALIAS_KEYS = {
    'url:https://csrc.nist.gov/publications/detail/sp/800-227/final': [
        'https://csrc.nist.gov/pubs/sp/800/227/final',
    ],
    'url:https://www.ncsc.go.kr/': [
        'https://www.nis.go.kr/',
    ],
    'github:pgbouncer/pgbouncer': [
        'https://www.pgbouncer.org/changelog.html',
    ],
    'url:https://eprint.iacr.org/2024/039': [
        'https://datatracker.ietf.org/doc/draft-connolly-cfrg-xwing-kem-11/',
    ],
    'url:https://openssl-library.org/news/vulnerabilities-3.5': [
        'https://openssl-library.org/',
    ],
    'url:https://cyclonedx.org/docs/1.6/json': [
        'https://cyclonedx.org/',
    ],
}

EXISTING_UPDATES = [
    # --- 4 cross-axis sources gaining a node-pg-defense use ---
    {
        'id': 'arxiv:2612.11578',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '65 · 형식 검증 증거 등급'),
        ],
        'note_append': (
            ' Node PG Defense v0.20.0 (control 65) cites it strictly as a formal-verification '
            'methodology case (human-reviewed spec, standard-axiom trust base, machine-checked '
            'numeric certificates, zero sorry/native_decide), explicitly noting it is a Boolean '
            'noise-stability paper and not a cryptography reference.'
        ),
    },
    {
        'id': 'github:google-research/symmetric-q-stability-lean',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '65 · 형식 검증 증거 등급'),
        ],
        'note_append': (
            ' Node PG Defense v0.20.0 (control 65) cites this Lean 4 repository alongside '
            'arXiv:2612.11578 as a formal-verification evidence-grade exemplar (never as a '
            'cryptographic primitive source).'
        ),
    },
    {
        'id': 'url:https://www.pgbouncer.org/config.html',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '03 · PgBouncer 양쪽 TLS'),
        ],
        'note_append': (
            ' Node PG Defense v0.22.0 (control 03) inspects pgbouncer.ini for asymmetric '
            'client_tls_sslmode vs server_tls_sslmode plaintext gaps and missing '
            'track_extra_parameters in transaction pooling.'
        ),
    },
    {
        'id': 'url:https://ecma-international.org/publications-and-standards/standards/ecma-424',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '46 · CBOM 도구 연계'),
            ('docs/references.md', '09, 46, 보고서·CBOM 계약'),
        ],
        'note_append': (
            ' Node PG Defense v0.21.0/v0.23.0 (control 46) cites ECMA-424 CycloneDX 1.6 and '
            'ships native offline CycloneDX 1.6 CBOM export (--cbom-format cyclonedx-1.6) in '
            'lib/pqc-scan.cjs and scripts/verify-pqc.cjs.'
        ),
    },
    # --- Existing node-pg-defense sources gaining v0.20.0..v0.23.0 rows ---
    {
        'id': 'url:https://csrc.nist.gov/publications/detail/sp/800-227/final',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '41, 47 · 컴바이너 판정 기준'),
        ],
        'note_append': (
            ' Node PG Defense v0.21.0 and v0.23.0 implement the published SP 800-227 hybrid KEM '
            'combiner directly in the zero-dependency runtime kit lib/pqc-kit.cjs.'
        ),
    },
    {
        'id': 'url:https://www.ncsc.go.kr/',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '46, 50, 61 · 전환 일정 기준선'),
        ],
        'note_append': (
            ' Node PG Defense v0.21.0 aligns controls 46, 50, and 61 with the 2026-11-16 NIS/NCSC '
            'draft transition guidebook (2031 critical-system target, 2029-01 module PQ KEX mandate).'
        ),
    },
    {
        'id': 'github:pgbouncer/pgbouncer',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '03, 06, 16, 27, 30, 36, 42, 70, 71 · KNVD 2026-12 패치·규칙'),
        ],
        'note_append': (
            ' Node PG Defense v0.23.0 raises the PgBouncer container floor to 1.26.2 '
            '(2026-12-15 ten CVEs CVE-2026-145678..145687) and adds pgbouncer.ini auth_query '
            'NULL/expiry filter and auth_type plain/trust checks (controls 03 and 30).'
        ),
    },
    {
        'id': 'url:https://eprint.iacr.org/2024/039',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '41, 47 · X-Wing 혼동 방지'),
        ],
        'note_append': (
            ' Node PG Defense v0.22.0 adds static detection in lib/pqc-scan.cjs against confusing '
            'X-Wing individual-draft HPKE labels/identifiers with TLS 1.3 hybrid groups.'
        ),
    },
    {
        'id': 'url:https://openssl-library.org/news/vulnerabilities-3.5',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '39 · ssl_groups 기본값 함정'),
        ],
        'note_append': (
            ' Node PG Defense v0.21.0 also flags PostgreSQL 18/19 ssl_groups defaults that '
            'silently override OpenSSL 3.5 PQ-first TLS group defaults.'
        ),
    },
    {
        'id': 'url:https://knvd.krcert.or.kr/info/cve',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '30 · KNVD 국내 교차 확인'),
            ('docs/references.md', '30 · pgAdmin·pgvector·OpenSSL 하한'),
            ('docs/references.md', '72 · ML-KEM 키쌍 일치·수신자 디렉터리 인증'),
            ('docs/references.md', '73 · ML-DSA Hedged 서명·결함 주입·사이드채널·제로화'),
        ],
        'note_append': (
            ' Node PG Defense v0.20.0..v0.23.0 cross-checks KISA KNVD CVE/KEV records across '
            'controls 30, 62, 72, and 73 (including CVE-2026-75525, 115408, 3503, 22705, 24850, 144703).'
        ),
    },
    {
        'id': 'url:https://nodejs.org/en/blog/vulnerability/december-2026-security-releases',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '62 · 세션 재개 바인딩'),
            ('docs/references.md', '30, 36 · Node.js 2026-12 CVE 패턴'),
            ('docs/references.md', '71 · Node permission model'),
            ('docs/references.md', '03, 06, 16, 27, 30, 36, 42, 70, 71 · KNVD 2026-12 패치·규칙'),
        ],
        'note_append': (
            ' Node PG Defense v0.20.0..v0.23.0 expands static detection across CVE-2026-143947 '
            '(session resumption binding), CVE-2026-143946/123873 (permission model), '
            'CVE-2026-144277 (checkServerIdentity + TLS session), CVE-2026-144283 (secureConnection '
            'socket.destroy), and CVE-2026-143949 (BlockList + Worker).'
        ),
    },
    {
        'id': 'url:https://cyclonedx.org/docs/1.6/json',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '09, 46, 보고서·CBOM 계약'),
        ],
        'note_append': (
            ' Node PG Defense v0.23.0 implements native CycloneDX 1.6 JSON export '
            '(buildCycloneDxCbom, --cbom-format cyclonedx-1.6) and cross-format --cbom-diff.'
        ),
    },
    {
        'id': 'url:https://bioq.bio/docs',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '09, 46, 보고서·CBOM 계약'),
        ],
        'note_append': (
            ' Node PG Defense v0.23.0 absorbs four further offline verification contracts in '
            'lib/contracts.cjs with zero runtime calls: positiveControl synthetic vulnerability '
            'canary, layer-complete absenceProof, triple-input scanFingerprint, and pqcFeasibility.'
        ),
    },
    {
        'id': 'url:https://astroq.ai3discovery.com/docs',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '09, 46, 보고서·CBOM 계약'),
        ],
        'note_append': (
            ' Node PG Defense v0.23.0 absorbs offline revisit diffing (pg-defense diff, --cbom-diff), '
            'explicit evidenceTruncation reporting, operationalWarnings taxonomy, and bounded '
            'analytical SQL control 09 checks in lib/contracts.cjs and lib/js-scan.cjs with zero runtime calls.'
        ),
    },
    {
        'id': 'url:https://www.postgresql.org/docs/18/runtime-config-connection.html',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '39 · ssl_groups 기본값 함정'),
        ],
        'note_append': (
            ' Node PG Defense v0.21.0 detects omitted ssl_groups in TLS-enabled postgresql.conf '
            'because PostgreSQL 18 defaults overwrite OpenSSL 3.5 hybrid groups.'
        ),
    },
    {
        'id': 'url:https://www.nsa.gov/Cybersecurity/Quantum',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '46, 50, 61 · 전환 일정 기준선'),
        ],
        'note_append': (
            ' Node PG Defense v0.21.0 integrates NSA PP-26-4956 (2027-01-01 new NSS procurement '
            'compliance) into controls 46, 50, and 61.'
        ),
    },
    {
        'id': 'url:https://www.rfc-editor.org/info/rfc9881',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '63 · 핸드셰이크 ML-DSA 인증'),
        ],
        'note_append': (
            ' Node PG Defense v0.20.0 adds control 63 static detection for TLS 1.3 handshake '
            'signature_algorithms silent downgrade away from RFC 9881 ML-DSA.'
        ),
    },
    {
        'id': 'url:https://www.rfc-editor.org/info/rfc10073',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '63 · 핸드셰이크 ML-DSA 인증'),
        ],
        'note_append': (
            ' Node PG Defense v0.20.0 links control 63 handshake authentication checks to RFC 10073 '
            'composite ML-DSA profiles alongside RFC 9881.'
        ),
    },
    {
        'id': 'url:https://datatracker.ietf.org/doc/draft-ietf-hpke-pq',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '64 · ECH와 PQ 결합'),
        ],
        'note_append': (
            ' Node PG Defense v0.20.0 (control 64) applies HPKE-ML-KEM requirements to TLS ECH '
            'configs, and v0.23.0 ships reusable hpkeSeal/hpkeOpen in lib/pqc-kit.cjs.'
        ),
    },
    {
        'id': 'url:https://csrc.nist.gov/publications/detail/fips/203/final',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '67 · 역캡슐화 사이드채널·실패 오라클'),
        ],
        'note_append': (
            ' Node PG Defense v0.21.0 (control 67) cites FIPS 203 implicit-rejection silence '
            'requirements for ML-KEM decapsulation side-channel evidence.'
        ),
    },
    {
        'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-104872',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '03, 06, 16, 27, 30, 36, 42, 70, 71 · KNVD 2026-12 패치·규칙'),
        ],
        'note_append': (
            ' Node PG Defense v0.23.0 adds direct lockfile and JS/TS static detection for '
            '@opentelemetry/instrumentation-knex in lib/advisories.cjs and lib/js-scan.cjs (controls 27 and 30).'
        ),
    },
]

NEW_SOURCES = [
    # --- 22 sources first cited in Node PG Defense v0.23.0 (plus PG security hub shared with v0.22.0) ---
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'draft-ietf-lamps-pq-composite-kem — Composite ML-KEM for use in X.509 Public Key Infrastructure',
        'url': 'https://datatracker.ietf.org/doc/draft-ietf-lamps-pq-composite-kem/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['draft-ietf-lamps-pq-composite-kem', 'Composite ML-KEM'],
        'tags': ['보안', 'PQC', '표준', '프로토콜'],
        'cites': [('docs/references.md', 'draft-ietf-lamps-pq-composite-kem')],
        'note': (
            'IETF LAMPS draft specifying Composite ML-KEM combiners for X.509/PKIX. Node PG Defense '
            'v0.23.0 (control 72, lib/pqc-scan.cjs) tracks its draft boundary separately from finalized '
            'baselines and aligns lib/pqc-kit.cjs hybrid KEM combiners with SP 800-227.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'draft-ietf-tls-mlkem — ML-KEM Post-Quantum Key Agreement for TLS 1.3',
        'url': 'https://datatracker.ietf.org/doc/draft-ietf-tls-mlkem/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['draft-ietf-tls-mlkem', 'Pure ML-KEM TLS 1.3'],
        'tags': ['보안', 'PQC', 'TLS', '표준'],
        'cites': [('docs/references.md', 'draft-ietf-tls-mlkem')],
        'note': (
            'IETF TLS working-group draft defining pure ML-KEM key agreement for TLS 1.3. Node PG Defense '
            'v0.23.0 (control 72) distinguishes pure ML-KEM TLS drafts from finalized RFC 10024 hybrid groups.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'draft-ietf-jose-hpke-pq-pqt — JOSE HPKE PQ & PQ/T Algorithm Registrations',
        'url': 'https://datatracker.ietf.org/doc/draft-ietf-jose-hpke-pq-pqt/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['draft-ietf-jose-hpke-pq-pqt', 'PQ-JWE'],
        'tags': ['보안', 'PQC', '표준', '형식'],
        'cites': [('docs/references.md', 'draft-ietf-jose-hpke-pq-pqt')],
        'note': (
            'IETF JOSE draft registering post-quantum and hybrid HPKE algorithms for JWE (PQ-JWE). '
            'Node PG Defense v0.23.0 (control 72) flags undocumented draft PQ-JWE profiles in lib/pqc-scan.cjs.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'draft-ietf-jose-pq-composite-sigs — PQ/T Hybrid Composite Signatures for JOSE and COSE',
        'url': 'https://datatracker.ietf.org/doc/draft-ietf-jose-pq-composite-sigs/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['draft-ietf-jose-pq-composite-sigs', 'Composite PQ-JWT'],
        'tags': ['보안', 'PQC', '표준', '형식'],
        'cites': [('docs/references.md', 'draft-ietf-jose-pq-composite-sigs')],
        'note': (
            'IETF JOSE/COSE draft for PQ/T hybrid composite signatures. Node PG Defense v0.23.0 '
            '(control 72) isolates draft composite PQ-JWT usage from finalized RFC 9964 ML-DSA JWTs.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'draft-ietf-cose-pqc-kem — Post-Quantum Key Encapsulation Mechanisms (PQ KEMs) for COSE',
        'url': 'https://datatracker.ietf.org/doc/draft-ietf-cose-pqc-kem/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['draft-ietf-cose-pqc-kem', 'COSE PQ KEM'],
        'tags': ['보안', 'PQC', '표준', '형식'],
        'cites': [('docs/references.md', 'draft-ietf-cose-pqc-kem')],
        'note': (
            'IETF COSE draft registering post-quantum KEMs for COSE envelopes. Node PG Defense v0.23.0 '
            '(control 72) tracks draft COSE PQ KEM profiles in lib/pqc-scan.cjs.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'RFC 9980: Post-Quantum Cryptography in OpenPGP',
        'url': 'https://www.rfc-editor.org/info/rfc9980',
        'other_urls': [],
        'year': 2026,
        'aliases': ['RFC 9980', 'OpenPGP PQC'],
        'tags': ['보안', 'PQC', '표준', '형식'],
        'cites': [('docs/references.md', 'RFC 9980 (OpenPGP PQC)')],
        'note': (
            'IETF RFC 9980 defining ML-KEM and ML-DSA hybrid profiles for OpenPGP. Node PG Defense '
            'v0.23.0 includes RFC 9980 in the CBOM ietfFinal baseline and control 72 OpenPGP backup review.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'RFC 9807: The OPAQUE Augmented Password-Authenticated Key Exchange (aPAKE) Protocol',
        'url': 'https://www.rfc-editor.org/info/rfc9807',
        'other_urls': [],
        'year': 2026,
        'aliases': ['RFC 9807', 'OPAQUE aPAKE'],
        'tags': ['보안', '표준', '프로토콜'],
        'cites': [('docs/references.md', 'RFC 9807')],
        'note': (
            'IETF RFC 9807 specifying the OPAQUE aPAKE protocol. Node PG Defense v0.23.0 adds '
            'RFC 9807 to the finalized IETF baseline list in buildCbom() (lib/pqc-scan.cjs).'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'panva/jose',
        'url': 'https://github.com/panva/jose',
        'other_urls': [],
        'year': 2026,
        'aliases': ['jose', 'panva jose'],
        'tags': ['보안', 'PQC', 'Node.js'],
        'cites': [('docs/references.md', 'github.com/panva/jose')],
        'note': (
            'MIT-licensed JavaScript JOSE/JWT/JWK implementation supporting RFC 9964 AKP JWK and '
            'ML-DSA JWTs. Node PG Defense v0.23.0 aligns lib/pqc-kit.cjs signPqJwt/verifyPqJwt and '
            'exportAkpJwk with RFC 9964 empty-context interoperability (zero runtime dependency).'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'The Security of ML-DSA against Fault-Injection Attacks',
        'url': 'https://eprint.iacr.org/2025/904',
        'other_urls': [],
        'year': 2025,
        'aliases': ['ePrint 2025/904', 'ML-DSA Fault Attacks'],
        'tags': ['보안', 'PQC', '검증'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2025/904')],
        'note': (
            'IACR ePrint 2025/904 demonstrating secret-key recovery via single-fault differential '
            'fault attacks on deterministic ML-DSA signing. Node PG Defense v0.23.0 (control 73, '
            'lib/pqc-kit.cjs) forbids deterministic signing, enforces hedged mode, and adds verifyAfterSign.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Finding and Protecting the Weakest Link - On Side-Channel Attacks on y in Masked ML-DSA',
        'url': 'https://eprint.iacr.org/2025/276',
        'other_urls': [],
        'year': 2025,
        'aliases': ['ePrint 2025/276'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2025/276')],
        'note': (
            'IACR ePrint 2025/276 analyzing side-channel leakage on the masking nonce y in ML-DSA. '
            'Node PG Defense v0.23.0 (control 73) cites it as primary evidence for rejecting pure-JS '
            'ML-DSA implementations and requiring native constant-time crypto.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Solving Concealed ILWE and its Application for Breaking Masked Dilithium',
        'url': 'https://eprint.iacr.org/2025/1629',
        'other_urls': [],
        'year': 2025,
        'aliases': ['ePrint 2025/1629', 'Concealed ILWE'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2025/1629')],
        'note': (
            'IACR ePrint 2025/1629 breaking masked Dilithium/ML-DSA via concealed ILWE side-channel '
            'leakage. Cited by Node PG Defense v0.23.0 control 73 alongside ePrint 2025/276.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Unlocking the True Potential of Decryption Failure Oracles: A Hybrid Adaptive-LDPC Attack on ML-KEM Using Imperfect Oracles',
        'url': 'https://eprint.iacr.org/2026/070',
        'other_urls': [],
        'year': 2026,
        'aliases': ['ePrint 2026/070'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2026/070')],
        'note': (
            'IACR ePrint 2026/070 demonstrating adaptive-LDPC key recovery from imperfect ML-KEM '
            'decryption failure oracles. Reinforces Node PG Defense v0.23.0 constant-time decapsulation '
            'and implicit-rejection controls.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'HIT: Single-Pass Inference for Single-Trace NTT Side-Channel Attacks',
        'url': 'https://eprint.iacr.org/2026/2865',
        'other_urls': [],
        'year': 2026,
        'aliases': ['ePrint 2026/2865', 'HIT NTT'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2026/2865')],
        'note': (
            'IACR ePrint 2026/2865 demonstrating single-trace NTT side-channel attacks on lattice '
            'implementations. Cited by Node PG Defense v0.23.0 control 73 for native constant-time evidence.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'oreparaz/dudect',
        'url': 'https://github.com/oreparaz/dudect',
        'other_urls': [],
        'year': 2017,
        'aliases': ['dudect'],
        'tags': ['보안', 'PQC', '평가·테스트'],
        'cites': [('docs/references.md', 'github.com/oreparaz/dudect')],
        'note': (
            'Statistical constant-time timing-leakage tester ("dude, is my code constant time?"). '
            'Node PG Defense v0.23.0 controls 67 and 73 require dudect or equivalent constant-time '
            'timing evidence for PQC deployment sign-off.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'aws/aws-lc',
        'url': 'https://github.com/aws/aws-lc',
        'other_urls': [],
        'year': 2026,
        'aliases': ['AWS-LC'],
        'tags': ['보안', 'PQC', '검증'],
        'cites': [('docs/references.md', 'github.com/aws/aws-lc')],
        'note': (
            'AWS LibCrypto general-purpose cryptographic library with formally verified ML-KEM/ML-DSA '
            'assembly and FIPS validation. Cited by Node PG Defense v0.23.0 control 73 as a hardened '
            'native PQC implementation reference.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'knex/knex',
        'url': 'https://github.com/knex/knex',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Knex.js', 'CVE-2026-142190'],
        'tags': ['보안', 'SQL', 'Node.js'],
        'cites': [('docs/references.md', 'Knex (`knex/knex`)')],
        'note': (
            'Knex.js SQL query builder for Node.js. Node PG Defense v0.23.0 adds knex <= 3.3.0 '
            'watchlist advisory detection and JS AST/TS token detection for dynamic or quote-containing '
            '.enu()/.enum() PostgreSQL DDL SQL injection (CVE-2026-142190, controls 06 and 30).'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'dalibo/postgresql_anonymizer',
        'url': 'https://gitlab.com/dalibo/postgresql_anonymizer',
        'other_urls': [],
        'year': 2026,
        'aliases': ['PostgreSQL Anonymizer', 'anon', 'CVE-2026-136498', 'CVE-2026-136493'],
        'tags': ['보안', 'PostgreSQL', 'SQL'],
        'cites': [('docs/references.md', 'gitlab.com/dalibo/postgresql_anonymizer')],
        'note': (
            'Dalibo PostgreSQL Anonymizer (anon) extension. Following KNVD 2026-12 advisories '
            '(CVE-2026-136493..136498 including CVSS 9.9 SECURITY DEFINER unqualified type-cast '
            'pg_temp shadowing), Node PG Defense v0.23.0 adds SQL rules in lib/sql-scan.cjs (controls 16 and 70).'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'timescale/pgvectorscale',
        'url': 'https://github.com/timescale/pgvectorscale',
        'other_urls': [],
        'year': 2026,
        'aliases': ['pgvectorscale', 'CVE-2026-116489'],
        'tags': ['보안', 'PostgreSQL'],
        'cites': [('docs/references.md', 'github.com/timescale/pgvectorscale')],
        'note': (
            'Timescale pgvectorscale DiskANN vector search extension for PostgreSQL. Node PG Defense '
            'v0.23.0 flags container images below 0.9.1 for DiskANN type-confusion CVE-2026-116489 (controls 30 and 70).'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'pgvector/pgvector',
        'url': 'https://github.com/pgvector/pgvector',
        'other_urls': [],
        'year': 2026,
        'aliases': ['pgvector', 'CVE-2026-103484', 'CVE-2026-3172'],
        'tags': ['보안', 'PostgreSQL'],
        'cites': [
            ('docs/references.md', '03, 06, 16, 27, 30, 36, 42, 70, 71 · KNVD 2026-12 패치·규칙'),
            ('docs/references.md', '30 · pgAdmin·pgvector·OpenSSL 하한'),
        ],
        'note': (
            'Open-source vector similarity search extension for PostgreSQL. Node PG Defense v0.22.0 '
            'and v0.23.0 flag pgvector images below 0.8.7 for IVFFlat OOB write CVE-2026-103484 and '
            'HNSW CVE-2026-3172 (control 30).'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'open-telemetry/opentelemetry-js-contrib',
        'url': 'https://github.com/open-telemetry/opentelemetry-js-contrib',
        'other_urls': [],
        'year': 2026,
        'aliases': ['opentelemetry-js-contrib', '@opentelemetry/instrumentation-knex'],
        'tags': ['보안', 'Node.js'],
        'cites': [('docs/references.md', 'github.com/open-telemetry/opentelemetry-js-contrib')],
        'note': (
            'OpenTelemetry JavaScript instrumentation modules including @opentelemetry/instrumentation-knex. '
            'Node PG Defense v0.23.0 detects its lockfile pin and JS/TS import for db.user trace span '
            'exposure CVE-2026-104872 (controls 27 and 30).'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'percona/pg_tde',
        'url': 'https://github.com/percona/pg_tde',
        'other_urls': [],
        'year': 2026,
        'aliases': ['pg_tde', 'Percona pg_tde'],
        'tags': ['보안', 'PostgreSQL', 'PQC'],
        'cites': [('docs/references.md', 'github.com/percona/pg_tde')],
        'note': (
            'Percona Transparent Data Encryption (TDE) extension for PostgreSQL. Node PG Defense '
            'v0.23.0 (control 42, lib/sql-scan.cjs) surfaces CREATE EXTENSION pg_tde with an explicit '
            'boundary note that block-level TDE does not replace app-layer PQC envelope encryption or WAL ML-KEM wrapping.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'PostgreSQL: Security Information',
        'url': 'https://www.postgresql.org/support/security/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['PostgreSQL Security Information', 'CVE-2026-120145', 'CVE-2026-120153'],
        'tags': ['보안', 'PostgreSQL', 'SQL'],
        'cites': [
            ('docs/references.md', '03, 06, 16, 27, 30, 36, 42, 70, 71 · KNVD 2026-12 패치·규칙'),
            ('docs/references.md', '38 · 구독 소유자'),
        ],
        'note': (
            'Official PostgreSQL Security Information portal publishing core server advisories. '
            'Node PG Defense v0.22.0 and v0.23.0 reference it for subscription catalog replication '
            'code execution (CVE-2026-120145, control 38) and @extschema@ substitution SQL injection '
            '(CVE-2026-120153, control 70).'
        ),
    },
    # --- 11 sources first cited in Node PG Defense v0.22.0 ---
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'draft-ietf-plants-merkle-tree-certs — Merkle Tree Certificates',
        'url': 'https://datatracker.ietf.org/doc/draft-ietf-plants-merkle-tree-certs/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['draft-ietf-plants-merkle-tree-certs', 'Merkle Tree Certificates', 'MTC PLANTS'],
        'tags': ['보안', 'PQC', '표준', '프로토콜'],
        'cites': [('docs/references.md', 'draft-ietf-plants-merkle-tree-certs')],
        'note': (
            'IETF PLANTS working-group draft specifying Merkle Tree Certificates (inclusion proofs, '
            'cosigner checkpoints, landmark freshness). Node PG Defense v0.22.0 adds control 69 '
            'static checks at warning level while the draft remains non-final.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'PostgreSQL 18 Documentation — 19.11. Client Connection Defaults (extension_control_path)',
        'url': 'https://www.postgresql.org/docs/18/runtime-config-client.html',
        'other_urls': [],
        'year': 2026,
        'aliases': ['extension_control_path', 'PostgreSQL 18 runtime-config-client'],
        'tags': ['보안', 'PostgreSQL'],
        'cites': [('docs/references.md', 'runtime-config-client.html')],
        'note': (
            'Official PostgreSQL 18 documentation for extension_control_path search precedence. '
            'Node PG Defense v0.22.0 (control 70) detects writable or relative paths placed ahead of '
            '$system/$libdir that allow malicious extension control-file shadowing.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'CloudNativePG (Image Volume Extensions)',
        'url': 'https://cloudnative-pg.io/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['CloudNativePG', 'CNPG'],
        'tags': ['보안', 'PostgreSQL'],
        'cites': [('docs/references.md', 'cloudnative-pg.io')],
        'note': (
            'Apache-2.0 Kubernetes operator for PostgreSQL supporting immutable OCI Image Volume '
            'Extensions. Node PG Defense v0.22.0 (control 70) recommends read-only OCI extension '
            'mounts with pinned versions and digest evidence.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'Node.js Documentation — Permissions (Permission Model)',
        'url': 'https://nodejs.org/api/permissions.html',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Node.js Permission Model', '--permission'],
        'tags': ['보안', 'Node.js'],
        'cites': [('docs/references.md', 'nodejs.org/api/permissions.html')],
        'note': (
            'Official Node.js Permission Model documentation. Node PG Defense v0.22.0 (control 71) '
            'flags --allow-fs-read=*/--allow-fs-write=* wildcard grants and combined '
            '--allow-child-process + --allow-addons flags across containers, package.json, and JS/TS.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'pgAdmin 4',
        'url': 'https://www.pgadmin.org/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['pgAdmin', 'CVE-2026-145783'],
        'tags': ['보안', 'PostgreSQL'],
        'cites': [('docs/references.md', 'www.pgadmin.org')],
        'note': (
            'PostgreSQL administration platform. Node PG Defense v0.22.0 (control 30) flags '
            'pgAdmin 4 container images below 9.20 for server-mode Kerberos authentication bypass '
            'CVE-2026-145783 and inspects AUTHENTICATION_SOURCES kerberos config.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'PostgreSQL 18 Documentation — 20.15. OAuth Authorization/Authentication',
        'url': 'https://www.postgresql.org/docs/18/auth-oauth.html',
        'other_urls': [],
        'year': 2026,
        'aliases': ['PostgreSQL 18 OAuth', 'oauth_validator_libraries'],
        'tags': ['보안', 'PostgreSQL', 'TLS'],
        'cites': [('docs/references.md', 'auth-oauth.html')],
        'note': (
            'Official PostgreSQL 18 OAuth 2.0 bearer-token authentication guide. Node PG Defense '
            'v0.22.0 (control 37) enforces hostssl for oauth rules and treats oauth_validator_libraries '
            'as trusted server-side native code.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'prisma/prisma',
        'url': 'https://github.com/prisma/prisma',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Prisma ORM', 'Prisma'],
        'tags': ['보안', 'SQL', 'Node.js'],
        'cites': [('docs/references.md', 'github.com/prisma/prisma')],
        'note': (
            'Apache-2.0 TypeScript ORM for Node.js and PostgreSQL. Node PG Defense v0.22.0 '
            '(controls 04, 07, 08) detects passing or spreading req.body/query/params directly into '
            'ORM where/data clauses where operator objects widen equality checks.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'typeorm/typeorm',
        'url': 'https://github.com/typeorm/typeorm',
        'other_urls': [],
        'year': 2026,
        'aliases': ['TypeORM'],
        'tags': ['보안', 'SQL', 'Node.js'],
        'cites': [('docs/references.md', 'github.com/typeorm/typeorm')],
        'note': (
            'MIT-licensed TypeScript/JavaScript ORM supporting PostgreSQL. Cited alongside Prisma in '
            'Node PG Defense v0.22.0 (controls 04, 07, 08) for ORM operator-injection detection.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'NVD — CVE-2026-142201 (pg-protocol startup NUL-byte server parameter injection)',
        'url': 'https://nvd.nist.gov/vuln/detail/CVE-2026-142201',
        'other_urls': [],
        'year': 2026,
        'aliases': ['CVE-2026-142201', 'pg-protocol NUL'],
        'tags': ['보안', 'PostgreSQL', 'Node.js'],
        'cites': [('docs/references.md', 'CVE-2026-142201')],
        'note': (
            'NVD advisory for pg-protocol startup() failing to reject embedded NUL bytes in connection '
            'values (enabling server parameter injection such as search_path). Node PG Defense v0.22.0 '
            'tracks it as a watchlist advisory and flags request-rooted connection values (control 36).'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Every Signing Leaks: Breaking Falcon via Floating-Point Conversion Leakage',
        'url': 'https://eprint.iacr.org/2026/2124',
        'other_urls': [],
        'year': 2026,
        'aliases': ['ePrint 2026/2124', 'Every Signing Leaks'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2026/2124')],
        'note': (
            'IACR ePrint 2026/2124 demonstrating Falcon/FN-DSA key recovery from floating-point '
            'conversion side-channel leakage. Node PG Defense v0.22.0 (control 66) requires '
            'constant-time evidence before any online Falcon signing.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Falcon Key Recovery from Joint Sampler Leakages',
        'url': 'https://eprint.iacr.org/2026/2656',
        'other_urls': [],
        'year': 2026,
        'aliases': ['ePrint 2026/2656', 'Falcon SamplerZ Leakage'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'eprint.iacr.org/2026/2656')],
        'note': (
            'IACR ePrint 2026/2656 demonstrating Falcon/FN-DSA key recovery from joint SamplerZ '
            'side-channel leakages. Cited by Node PG Defense v0.22.0 control 66 alongside ePrint 2026/2124.'
        ),
    },
    # --- 10 sources first cited in Node PG Defense v0.21.0 and v0.20.0 ---
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'wolfSSL Embedded SSL/TLS Library (ML-KEM partial comparison oracle CVE-2026-10097 / 6330)',
        'url': 'https://www.wolfssl.com/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['wolfSSL', 'CVE-2026-10097', 'CVE-2026-6330'],
        'tags': ['보안', 'PQC', 'TLS'],
        'cites': [('docs/references.md', 'www.wolfssl.com')],
        'note': (
            'wolfSSL embedded TLS library whose SIMD ML-KEM partial ciphertext comparison created '
            'a plaintext-checking oracle recovering ~98% of ML-KEM-1024 secret keys (CVE-2026-10097 / '
            'CVE-2026-6330, fixed in 5.9.2). Cited by Node PG Defense v0.21.0 control 67.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'KyberSlash: Division-timing side-channel vulnerabilities in Kyber and ML-KEM',
        'url': 'https://kyberslash.cr.yp.to/',
        'other_urls': [],
        'year': 2024,
        'aliases': ['KyberSlash'],
        'tags': ['보안', 'PQC'],
        'cites': [('docs/references.md', 'kyberslash.cr.yp.to')],
        'note': (
            'Bernstein et al. KyberSlash disclosure documenting secret-dependent division timing '
            'in Kyber/ML-KEM decapsulation. Cited by Node PG Defense v0.21.0 control 67 alongside '
            'Clangover as motivating evidence for constant-time ML-KEM verification.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'draft-westerbaan-dnssec-mldsa — Module-Lattice Digital Signature Algorithm for DNSSEC',
        'url': 'https://datatracker.ietf.org/doc/draft-westerbaan-dnssec-mldsa/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['draft-westerbaan-dnssec-mldsa', 'DNSSEC ML-DSA-44'],
        'tags': ['보안', 'PQC', '표준', '프로토콜'],
        'cites': [('docs/references.md', 'draft-westerbaan-dnssec-mldsa')],
        'note': (
            'IETF draft specifying ML-DSA-44 (IANA algorithm 18) for DNSSEC zone signing and '
            'validation. Node PG Defense v0.21.0 (control 68) inspects named.conf, unbound.conf, '
            'and JS/TS resolver policies for downgrade and TCP fallback handling.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'IANA Domain Name System Security (DNSSEC) Algorithm Numbers',
        'url': 'https://www.iana.org/assignments/dns-sec-alg-numbers/dns-sec-alg-numbers.xhtml',
        'other_urls': [],
        'year': 2026,
        'aliases': ['IANA DNSSEC Algorithm Numbers'],
        'tags': ['보안', 'PQC', '표준'],
        'cites': [('docs/references.md', 'dns-sec-alg-numbers.xhtml')],
        'note': (
            'Official IANA registry of DNSSEC algorithm numbers including ML-DSA-44 (18). Used by '
            'Node PG Defense v0.21.0 control 68 to distinguish classical-only vs PQ-enabled DNSSEC policies.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'draft-irtf-cfrg-hybrid-kems — Hybrid PQ/T Key Encapsulation Mechanisms',
        'url': 'https://datatracker.ietf.org/doc/draft-irtf-cfrg-hybrid-kems/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['draft-irtf-cfrg-hybrid-kems', 'CFRG Generic Hybrid KEMs'],
        'tags': ['보안', 'PQC', '표준', '프로토콜'],
        'cites': [('docs/references.md', 'draft-irtf-cfrg-hybrid-kems')],
        'note': (
            'IRTF CFRG specification for generic PQ/T hybrid KEM combiners. Node PG Defense v0.21.0 '
            '(controls 41 and 47) prioritizes CFRG hybrid KEMs over individual X-Wing drafts, and '
            'v0.23.0 implements CFRG-aligned hybrid KEM combiners in lib/pqc-kit.cjs.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'cryspen/libcrux (libcrux-ml-kem)',
        'url': 'https://github.com/cryspen/libcrux',
        'other_urls': [],
        'year': 2026,
        'aliases': ['libcrux', 'libcrux-ml-kem'],
        'tags': ['보안', 'PQC', '검증'],
        'cites': [('docs/references.md', 'github.com/cryspen/libcrux')],
        'note': (
            'Apache-2.0 formally verified Rust cryptographic library (hax/F* functional correctness '
            'and secret independence for ML-KEM). Node PG Defense v0.21.0 (control 65) cites its '
            'scope limits (compiled-binary side channels unverified, pre-1.0) to grade formal-verification claims.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'CycloneDX/cdxgen',
        'url': 'https://github.com/CycloneDX/cdxgen',
        'other_urls': [],
        'year': 2026,
        'aliases': ['cdxgen'],
        'tags': ['보안', 'PQC', '형식'],
        'cites': [('docs/references.md', 'github.com/CycloneDX/cdxgen')],
        'note': (
            'Apache-2.0 CycloneDX SBOM/CBOM generator for JS/TS and multi-language sources. Cited by '
            'Node PG Defense v0.21.0 control 46 as an optional external CBOM toolchain partner.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'PQCA/cbomkit',
        'url': 'https://github.com/PQCA/cbomkit',
        'other_urls': [],
        'year': 2026,
        'aliases': ['CBOMkit'],
        'tags': ['보안', 'PQC', '형식'],
        'cites': [('docs/references.md', 'github.com/PQCA/cbomkit')],
        'note': (
            'Apache-2.0 Linux Foundation PQCA Cryptography Bill of Materials scanner. Cited by '
            'Node PG Defense v0.21.0 control 46 alongside cdxgen for multi-language CBOM pipelines.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'RFC 9849 (draft-ietf-tls-esni): TLS Encrypted Client Hello (ECH)',
        'url': 'https://datatracker.ietf.org/doc/draft-ietf-tls-esni/',
        'other_urls': ['https://www.rfc-editor.org/info/rfc9849'],
        'year': 2026,
        'aliases': ['draft-ietf-tls-esni', 'RFC 9849', 'TLS ECH'],
        'tags': ['보안', 'PQC', 'TLS', '표준'],
        'cites': [('docs/references.md', 'draft-ietf-tls-esni')],
        'note': (
            'IETF TLS Encrypted Client Hello specification (RFC 9849 / draft-ietf-tls-esni). '
            'Node PG Defense v0.20.0 (control 64) checks ECHConfigList for hybrid/PQ HPKE KEMs, '
            'forbids plaintext SNI fallback, and requires ECH key rotation.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'NIST Post-Quantum Cryptography Standardization (HQC Selection & FIPS 206 FN-DSA Draft)',
        'url': 'https://csrc.nist.gov/projects/post-quantum-cryptography',
        'other_urls': [],
        'year': 2025,
        'aliases': ['NIST PQC Standardization', 'HQC selection', 'FIPS 206 FN-DSA'],
        'tags': ['보안', 'PQC', '표준'],
        'cites': [('docs/references.md', 'csrc.nist.gov/projects/post-quantum-cryptography')],
        'note': (
            'NIST PQC Standardization hub covering the 2025 HQC backup KEM selection and pending '
            'FIPS 206 (FN-DSA/Falcon) draft. Node PG Defense v0.20.0 (control 66) restricts HQC and '
            'FN-DSA to watchlist registration only and forbids production activation prior to final FIPS.'
        ),
    },
]


def excerpt(line: str, limit: int = 220) -> str:
    text = ' '.join(line.strip().split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str, label: str) -> dict:
    hits = [(i, line) for i, line in enumerate(read_lines(file), 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'Expected 1 match for {needle!r} in {file} ({label}), found {len(hits)}')
    number, line = hits[0]
    return dict(
        file=file,
        line=number,
        url=f'{PREFIX}{commit}/{file}#L{number}',
        excerpt=excerpt(line),
    )


def repin(registry: dict, commit: str, old_lines, new_lines) -> dict:
    moved = unchanged = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for row in use['evidence']:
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
                row['excerpt'] = excerpt(cur[new_no - 1])
                row['url'] = f'{PREFIX}{commit}/{file}#L{new_no}'
    return dict(moved=moved, unchanged=unchanged)


def add_alias_keys(registry: dict) -> int:
    by_id = {s['id']: s for s in registry['sources']}
    added = 0
    for sid, addresses in ALIAS_KEYS.items():
        source = by_id[sid]
        for address in addresses:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'No strong key for {address}')
            if ident['key'] in source['keys']:
                continue
            source['keys'].append(ident['key'])
            if address not in source['aliases']:
                source['aliases'].append(address)
            added += 1
    return added


def apply_existing_updates(registry: dict, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    updated = {}
    for spec in EXISTING_UPDATES:
        source = by_id.get(spec['id'])
        if source is None:
            raise ValueError(f'Missing existing source {spec["id"]}')
        evidence = [find_single_line(read_lines, commit, f, n, spec['id']) for f, n in spec['cites']]
        use = next((u for u in source['uses'] if u['plugin'] == PLUGIN), None)
        if use is None:
            source['uses'].append(dict(plugin=PLUGIN, role=spec['role'], evidence=evidence))
        else:
            use['role'] = spec['role']
            seen = {(r['file'], r['line']) for r in use['evidence']}
            use['evidence'].extend(r for r in evidence if (r['file'], r['line']) not in seen)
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
        for address in [spec['url'], *spec['other_urls']]:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'No canonical key for {address}')
            if ident['key'] not in keys:
                keys.append(ident['key'])
        sid = keys[0]
        if sid in existing_ids or any(k in existing_keys for k in keys):
            raise ValueError(f'Source or key already exists: {keys}')
        evidence = [find_single_line(read_lines, commit, f, n, sid) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            keys=keys, aliases=spec['aliases'], tags=spec['tags'], note=spec['note'],
            uses=[dict(plugin=PLUGIN, role=spec['role'], evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, commit: str, old_lines, new_lines) -> dict:
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected {PLUGIN} {PRIOR_VERSION} ({PRIOR_COMMIT}), got {snap}')
    report = dict(repin=repin(registry, commit, old_lines, new_lines))
    report['alias_keys'] = add_alias_keys(registry)
    report['existing'] = apply_existing_updates(registry, commit, new_lines)
    report['new'] = add_new_sources(registry, commit, new_lines)
    snap.update(version=TAG, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    report['total_merged'] = len(merged)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--npd-repo', type=Path, required=True)
    parser.add_argument('--npd-commit', required=True)
    parser.add_argument('--public-ref', default=f'refs/tags/{TAG}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{40}', args.npd_commit):
        parser.error('Expected full 40-char commit SHA')

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.npd_repo), *parts]).decode('utf-8')

    resolved = git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip()
    if resolved != args.npd_commit:
        parser.error(f'{args.public_ref} resolved to {resolved}, expected {args.npd_commit}')
    prior = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{PRIOR_VERSION}^{{commit}}').strip()
    if prior != PRIOR_COMMIT:
        parser.error(f'{PRIOR_VERSION} resolved to {prior}, expected {PRIOR_COMMIT}')

    @cache
    def lines_at(commit: str, file: str) -> list[str]:
        return git('show', f'{commit}:{file}').lstrip('\ufeff').split('\n')

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, args.npd_commit,
                     lambda f: lines_at(PRIOR_COMMIT, f), lambda f: lines_at(args.npd_commit, f))
    if args.apply:
        sync_releases.publish(ROOT, registry, original)
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
