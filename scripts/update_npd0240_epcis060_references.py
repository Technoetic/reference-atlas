"""Pin node-pg-defense v0.24.0 and EPCIS & CBV v0.6.0 in Reference Atlas.

Repins every existing node-pg-defense citation from v0.23.0 to the published
v0.24.0 commit and every EPCIS citation from v0.4.0 (Technoetic/epcis) to the
published v0.6.0 commit of the renamed Technoetic/EPCIS-CBV repository,
appends the v0.24.0 and v0.5.0/v0.6.0 evidence rows and alias keys to existing
sources, and registers the newly cited primary sources from both
docs/references.md files. Writes atomically via sync_releases.publish.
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
from reference_identity import canonical_key, repository, validate_catalog  # noqa: E402
import sync_releases  # noqa: E402

REGISTRY = Path('data/registry.source.json')

UPDATES = {
    'node-pg-defense': {
        'repo': 'node-pg-defense',
        'prior_version': 'v0.23.0',
        'prior_commit': 'be416b1ce0c8732f5b84287a8e898b8115e3eaa8',
        'tag': 'v0.24.0',
    },
    'epcis': {
        'repo': 'EPCIS-CBV',
        'prior_version': 'v0.4.0',
        'prior_commit': '78070aad78dd1d92b3c6ab0bd6d876b484f49178',
        'tag': 'v0.6.0',
    },
}

EXISTING_UPDATES = {
    'node-pg-defense': [
        {
            'id': 'github:brianc/node-postgres',
            'role': 'reference',
            'cites': [('docs/references.md', 'brianc/node-postgres/pull/3656')],
            'note_append': (
                ' Node PG Defense v0.24.0 (control 08) cites PR #3656 (merged 2026-05-11) '
                'with npm pg 8.21.0 / pg-connection-string 2.13.0 as the patch floor where '
                'Result rows and the connection-string parser use Object.create(null) for '
                'server-supplied column names.'
            ),
        },
        {
            'id': 'url:https://www.pgbouncer.org/config.html',
            'role': 'reference',
            'cites': [('docs/references.md', '[PgBouncer 설정 — server_reset_query')],
            'note_append': (
                ' Node PG Defense v0.24.0 (control 15) cites the server_reset_query and '
                'transaction pooling settings alongside the Now-Next PgBouncer/RLS article '
                'to require track_extra_parameters and read-back confirmation when a session '
                'SET leaks tenant context across pooled connections.'
            ),
        },
        {
            'id': 'url:https://www.postgresql.org/docs/17/protocol-flow.html',
            'role': 'reference',
            'cites': [('docs/references.md', 'protocol-flow.html#PROTOCOL-FLOW-SIMPLE-QUERY')],
            'note_append': (
                ' Node PG Defense v0.24.0 (control 09) cites 53.2.1 Simple Query as the protocol '
                'reason client.query(text) can stack semicolons, and points to named prepared '
                'statements in the extended query protocol as an alternative.'
            ),
        },
        {
            'id': 'url:https://nodejs.org/en/blog/vulnerability/december-2026-security-releases',
            'role': 'reference',
            'cites': [('docs/references.md', 'Node 2026-12 `CVE-2026-143941`')],
            'note_append': (
                ' Node PG Defense v0.24.0 (control 30) cites the same December 9, 2026 release '
                'notes for CVE-2026-143941 (HTTP/2 respondWithFD use-after-free); fixed versions '
                'match the existing 22.24.0/24.24.0/26.15.0 floors, so the floor is unchanged.'
            ),
        },
        {
            'id': 'url:https://knvd.krcert.or.kr/info/cve',
            'role': 'reference',
            'cites': [('docs/references.md', 'KISA KNVD 2026-12-11')],
            'note_append': (
                ' Node PG Defense v0.24.0 (control 30) cross-checks the KISA KNVD 2026-12-11 '
                'notice for CVE-2026-143941.'
            ),
        },
        {
            'id': 'github:porsager/postgres',
            'role': 'reference',
            'cites': [('docs/references.md', 'pq-doctor의 라이브')],
            'note_append': (
                ' Node PG Defense v0.24.0 (control 40) includes Postgres.js '
                'channel_binding=require with require_auth=scram-sha-256 in the control 40 '
                'check wording, listed alongside pq-doctor as an open-source PQC benchmark '
                'reference (no runtime calls).'
            ),
        },
        {
            'id': 'url:https://bioq.bio/docs',
            'role': 'reference',
            'cites': [('docs/references.md', 'pubchem_preferred`·`/overlay')],
            'note_append': (
                ' Node PG Defense v0.24.0 absorbs only output formats from the BioQ API '
                'documentation (pubchem_preferred, overlay, tox/predict) into four offline '
                'report contracts (replacementChain, crossLayerConvergence, measuredVsPredicted, '
                'neighbourDensityAnomaly) with zero runtime calls.'
            ),
        },
        {
            'id': 'url:https://astroq.ai3discovery.com/docs',
            'role': 'reference',
            'cites': [('docs/references.md', 'AstroQ API Docs (`/anomaly/lightcurve`)')],
            'note_append': (
                ' Node PG Defense v0.24.0 absorbs only output formats from the AstroQ API '
                'documentation (anomaly/lightcurve) into the same four offline report '
                'contracts in lib/contracts.cjs with zero runtime calls.'
            ),
        },
        {
            'id': 'url:https://csrc.nist.gov/publications/detail/fips/203/final',
            'role': 'reference',
            'cites': [('docs/references.md', 'NIST FIPS 203](https://csrc.nist.gov/publications/detail/fips/203/final)')],
            'note_append': (
                ' Node PG Defense v0.24.0 cites FIPS 203 among the NIST standards used as '
                'design contracts for the four report output contracts '
                '(replacementChain, crossLayerConvergence, measuredVsPredicted, '
                'neighbourDensityAnomaly).'
            ),
        },
        {
            'id': 'url:https://csrc.nist.gov/publications/detail/fips/204/final',
            'role': 'reference',
            'cites': [('docs/references.md', '[FIPS 204](https://csrc.nist.gov/publications/detail/fips/204/final)')],
            'note_append': (
                ' Node PG Defense v0.24.0 cites FIPS 204 among the NIST standards used as '
                'design contracts for the four report output contracts '
                '(replacementChain, crossLayerConvergence, measuredVsPredicted, '
                'neighbourDensityAnomaly).'
            ),
        },
        {
            'id': 'url:https://csrc.nist.gov/publications/detail/fips/205/final',
            'role': 'reference',
            'cites': [('docs/references.md', '[FIPS 205](https://csrc.nist.gov/publications/detail/fips/205/final)')],
            'note_append': (
                ' Node PG Defense v0.24.0 cites FIPS 205 among the NIST standards used as '
                'design contracts for the four report output contracts '
                '(replacementChain, crossLayerConvergence, measuredVsPredicted, '
                'neighbourDensityAnomaly).'
            ),
        },
        {
            'id': 'url:https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf',
            'role': 'reference',
            'cites': [('docs/references.md', 'NIST IR 8547 (Final 2026-10-27)')],
            'note_append': (
                ' Node PG Defense v0.24.0 cites NIST IR 8547 among the NIST standards used as '
                'design contracts for the four report output contracts '
                '(replacementChain, crossLayerConvergence, measuredVsPredicted, '
                'neighbourDensityAnomaly).'
            ),
        },
    ],
    'epcis': [
        {
            'id': 'url:https://ref.gs1.org/standards/epcis/2.0.1',
            'role': 'reference',
            'cites': [
                ('docs/references.md', 'epcis/2.0.1/#page=63'),
                ('docs/references.md', 'epcis/2.0.1/#page=68'),
            ],
            'note_append': (
                ' EPCIS & CBV v0.6.0/v0.5.0 cites pages 63 and 68 for aggregate observation '
                'state guidance and sensor fields, and pairs EPCIS 2.0.1 with CBV 2.0.0, the '
                'pinned JSON-LD context and the CBV ontology in verify-standards.py.'
            ),
        },
    ],
}

NEW_SOURCES = {
    'node-pg-defense': [
        {
            'kind': 'paper',
            'title': "When Randomness Isn't Random: Practical Fault Attack on Post-Quantum Lattice Standards",
            'url': 'https://eprint.iacr.org/2025/2009',
            'year': 2025,
            'aliases': ['ePrint 2025/2009', "When Randomness Isn't Random"],
            'tags': ['보안', 'PQC', '검증'],
            'cites': [('docs/references.md', 'eprint.iacr.org/2025/2009')],
            'note': (
                'IACR ePrint 2025/2009 presenting practical laser fault-injection attacks on the '
                'random seed pointer used in ML-KEM/ML-DSA polynomial sampling, with full key and '
                'message recovery and signature forgery shown on an STM32H7 microcontroller '
                '(Kelassery Valsaraj, Ravi, Bhasin & Wu, 2025). Node PG Defense v0.24.0 (control '
                '72, lib/pqc-kit.cjs) adds assertSeedEntropy and importSeededKeyPair with '
                'fingerprint recomputation, timingSafeEqual comparison and seed-copy wipeBuffers.'
            ),
        },
        {
            'kind': 'paper',
            'title': "Rejected Signatures' Challenges Pose New Challenges: Key Recovery of CRYSTALS-Dilithium via Side-Channel Attacks",
            'url': 'https://eprint.iacr.org/2025/214',
            'year': 2025,
            'aliases': ['ePrint 2025/214', 'Rejected Signatures Challenges'],
            'tags': ['보안', 'PQC'],
            'cites': [('docs/references.md', 'eprint.iacr.org/2025/214')],
            'note': (
                'IACR ePrint 2025/214 (TCHES 2025) recovering CRYSTALS-Dilithium keys through '
                'side-channel leakage of rejected signature challenges (Zhou, Wang, Sun & Yu, '
                '2025). Node PG Defense v0.24.0 (control 73, lib/pqc-scan.cjs) adds a review '
                'signal when application or pure-JS rejection sampling lacks constant-time '
                'evidence (dudect, ct-verif) or native delegation.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Universally Composable Hybrid PAKE Secure Against Harvest-Now-Decrypt-Later Attacks',
            'url': 'https://eprint.iacr.org/2026/1832',
            'year': 2026,
            'aliases': ['ePrint 2026/1832'],
            'tags': ['보안', 'PQC', '프로토콜'],
            'cites': [('docs/references.md', 'eprint.iacr.org/2026/1832')],
            'note': (
                'IACR ePrint 2026/1832 presenting a universally composable hybrid PAKE protocol '
                'secure against harvest-now-decrypt-later attacks (Vazirinejad, Hao, Lyu & Liu, '
                '2026). Node PG Defense v0.24.0 records hybrid PAKE only as an SHNDL roadmap '
                'item for control 40 without changing its pass criteria, because hybrid PAKE is '
                'not yet standardized or deployed.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Efficient Threshold ML-DSA',
            'url': 'https://eprint.iacr.org/2026/013',
            'year': 2026,
            'aliases': ['ePrint 2026/013'],
            'tags': ['보안', 'PQC'],
            'cites': [('docs/references.md', 'eprint.iacr.org/2026/013')],
            'note': (
                'IACR ePrint 2026/013 presenting efficient threshold ML-DSA signatures (Celi, '
                'del Pino, Espitau, Niot & Prest, 2026). Node PG Defense v0.24.0 keeps threshold '
                'ML-DSA as a watch item for control 58, separate from the FIPS 204 single-key '
                'baseline, because nonce DKG and proactive refresh assumptions are required.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'FIPS 204-Compatible Threshold ML-DSA via Shamir Nonce DKG',
            'url': 'https://arxiv.org/abs/2601.20917',
            'year': 2026,
            'aliases': ['Shamir Nonce DKG', 'Threshold ML-DSA Shamir Nonce DKG'],
            'tags': ['보안', 'PQC'],
            'cites': [
                ('docs/references.md', 'arXiv:2601.20917'),
                ('docs/controls.md', 'arXiv:2601.20917'),
            ],
            'note': (
                'arXiv:2601.20917 presenting threshold ML-DSA (FIPS 204) with Shamir nonce DKG '
                'that produces standard 3.3 KB signatures verifiable by unmodified implementations '
                '(Kao, 2026). Node PG Defense v0.24.0 cites it alongside ePrint 2026/013 as a '
                'threshold ML-DSA watch item for control 58 without promoting it into pass '
                'criteria (docs/controls.md, docs/references.md).'
            ),
        },
        {
            'kind': 'article',
            'title': 'npm pg — version history (8.21.0, 2026-05-18)',
            'url': 'https://www.npmjs.com/package/pg',
            'other_urls': ['https://www.npmjs.com/package/pg?activeTab=versions'],
            'year': 2026,
            'aliases': ['npm pg versions', 'pg 8.21.0'],
            'tags': ['보안·안전', 'SQL', 'Node.js'],
            'cites': [('docs/references.md', 'npmjs.com/package/pg?activeTab=versions')],
            'note': (
                'npm package page and version history for the pg Node.js PostgreSQL client. Node '
                'PG Defense v0.24.0 sets pg 8.21.0 (2026-05-18) / pg-connection-string 2.13.0 as '
                'the patch floor for server-supplied column name prototype pollution, where '
                'Result rows and the connection-string parser use Object.create(null) '
                '(lib/advisories.cjs, control 08).'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Silent Spring: Prototype Pollution Leads to Remote Code Execution in Node.js',
            'url': 'https://arxiv.org/abs/2207.11171',
            'year': 2022,
            'aliases': ['Silent Spring'],
            'tags': ['보안', 'Node.js'],
            'cites': [('docs/references.md', 'arXiv:2207.11171')],
            'note': (
                'arXiv:2207.11171 (USENIX Security 2023) study of prototype pollution leading to '
                'remote code execution in Node.js through universal gadgets (Shcherbakov, Balliu '
                '& Staicu, 2022). Cited by Node PG Defense v0.24.0 (control 08) as background '
                'for requiring __proto__/constructor/prototype guards when merging result rows '
                'into plain objects (lib/js-scan.cjs).'
            ),
        },
        {
            'kind': 'article',
            'title': 'PgBouncer and RLS: tenant context, SET LOCAL, shared plans',
            'url': 'https://now-next.nl/en/insights/pgbouncer-row-level-security-tenant-context/',
            'year': 2026,
            'aliases': ['Now-Next PgBouncer RLS'],
            'tags': ['PostgreSQL', '보안·안전', 'SQL'],
            'cites': [('docs/references.md', 'now-next.nl/en/insights/pgbouncer-row-level-security-tenant-context')],
            'note': (
                'Now-Next article (2026-10-01) measuring RLS behind PgBouncer in transaction '
                'mode: autocommit set_config(..., true) applies to one statement only, a '
                'session-scoped SET left on a pooled server connection leaks another tenant rows '
                'to the next client, and one plan is shared across tenants. Node PG Defense '
                'v0.24.0 (control 15, lib/js-scan.cjs, lib/sql-scan.cjs) detects set_config/SET '
                'outside a BEGIN~COMMIT block in JS AST and SQL statement streams and requires '
                'track_extra_parameters plus read-back confirmation.'
            ),
        },
        {
            'kind': 'project',
            'title': 'gusitllc/fail-closed-dual-axis-tenant-rls-schema-firewall',
            'url': 'https://github.com/gusitllc/fail-closed-dual-axis-tenant-rls-schema-firewall',
            'year': 2026,
            'aliases': ['fail-closed-dual-axis-tenant-rls-schema-firewall'],
            'tags': ['PostgreSQL', '보안·안전', 'SQL'],
            'cites': [('docs/references.md', 'github.com/gusitllc/fail-closed-dual-axis-tenant-rls-schema-firewall')],
            'note': (
                'AGPL-3.0 pooling-safe, dual-axis, fail-closed database facade that bounds '
                'untrusted autonomous-agent query authors on both domain and tenant axes in one '
                'code path. Cited by Node PG Defense v0.24.0 (control 15) alongside the Now-Next '
                'PgBouncer/RLS article for tenant-context leak checks; no code is included.'
            ),
        },
        {
            'kind': 'article',
            'title': 'MCP vulnerability case study: SQL injection in the Postgres MCP server',
            'url': 'https://securitylabs.datadoghq.com/articles/mcp-vulnerability-case-study-SQL-injection-in-the-postgresql-mcp-server/',
            'year': 2025,
            'aliases': ['Datadog MCP PostgreSQL case study'],
            'tags': ['보안', 'SQL', '에이전트'],
            'cites': [('docs/references.md', 'securitylabs.datadoghq.com/articles/mcp-vulnerability-case-study')],
            'note': (
                'Datadog Security Labs case study (2025-08-21) showing SQL injection in the '
                'reference Postgres MCP server that bypassed its read-only restriction. Node PG '
                'Defense v0.24.0 (control 09, lib/js-scan.cjs) detects semicolon stacking in '
                'client.query(text) and BEGIN TRANSACTION READ ONLY wrapper escapes '
                '(COMMIT; DROP SCHEMA public CASCADE), and points to named prepared statements '
                'and least-privilege roles in the extended protocol as alternatives.'
            ),
        },
        {
            'kind': 'article',
            'title': 'CVE-2026-126837 — MongoDB Node.js driver DNS SRV host validation flaw (CWE-180)',
            'url': 'https://www.cve.org/CVERecord?id=CVE-2026-126837',
            'year': 2026,
            'aliases': ['CVE-2026-126837'],
            'tags': ['보안', 'Node.js'],
            'cites': [('docs/references.md', 'CVE-2026-126837')],
            'note': (
                'CVE record for a CWE-180 validation flaw in MongoDB Node.js driver SRV seedlist '
                'hosts (3.3.3–7.7.x, fixed 7.8.0) where a hostname passes endsWith/includes and '
                'the original string is then used to build the connection address. Node PG '
                'Defense v0.24.0 (control 36, Validate Before Canonicalize, lib/js-scan.cjs) '
                'flags that flow as a review signal when domainToASCII and forbidden-code-point '
                'rejection evidence is missing.'
            ),
        },
        {
            'kind': 'format',
            'title': 'WHATWG URL Standard',
            'url': 'https://url.spec.whatwg.org/',
            'year': None,
            'aliases': ['WHATWG URL Standard', 'URL Standard authority state'],
            'tags': ['표준', '보안·안전'],
            'cites': [('docs/references.md', 'url.spec.whatwg.org/#authority-state')],
            'note': (
                'WHATWG living URL Standard whose authority-state parsing rules describe how '
                'hostnames are canonicalized (domainToASCII, forbidden code points). Node PG '
                'Defense v0.24.0 (control 36) cites the authority-state section when flagging '
                'endsWith/includes hostname checks followed by URL or host construction.'
            ),
        },
        {
            'kind': 'article',
            'title': 'CVE-2026-143941 — Node.js HTTP/2 respondWithFD use-after-free (CWE-416, CVSS 7.5)',
            'url': 'https://www.cve.org/cverecord?id=CVE-2026-143941',
            'year': 2026,
            'aliases': ['CVE-2026-143941'],
            'tags': ['보안', 'Node.js'],
            'cites': [('docs/references.md', 'CVE-2026-143941')],
            'note': (
                'CVE record for a use-after-free (CWE-416, CVSS 7.5) in Node.js HTTP/2 '
                'respondWithFD() when an in-flight file read is reset (remote crash). Node PG '
                'Defense v0.24.0 (control 30) annotates its Node container message and baseline '
                'note with CVE-2026-143941; the fixed releases match the existing 22.24.0, '
                '24.24.0 and 26.15.0 floors, so the floors are unchanged.'
            ),
        },
        {
            'kind': 'project',
            'title': 'fakiolinho/pq-doctor',
            'url': 'https://github.com/fakiolinho/pq-doctor',
            'year': 2026,
            'aliases': ['pq-doctor'],
            'tags': ['보안', 'PQC', '평가·테스트'],
            'cites': [('docs/references.md', 'github.com/fakiolinho/pq-doctor')],
            'note': (
                'MIT-licensed (2026) audit tool checking hosts, endpoints, containers, Kubernetes, '
                'cloud accounts and device traffic for ML-KEM key exchange, with live postgres:// '
                'and Node X25519MLKEM768 probes. Node PG Defense v0.24.0 (control 40) lists it '
                'only as an external benchmark to compare offline contracts against; no runtime '
                'calls are made.'
            ),
        },
    ],
    'epcis': [
        {
            'kind': 'format',
            'title': 'GS1 EPC Tag Data Standard (TDS) 2.3',
            'url': 'https://ref.gs1.org/standards/tds/2.3.0/',
            'year': 2025,
            'aliases': ['GS1 TDS 2.3', 'EPC Tag Data Standard 2.3'],
            'tags': ['GS1', '표준', '제조 이력 추적'],
            'cites': [
                ('docs/references.md', 'ref.gs1.org/standards/tds/2.3.0'),
                ('docs/cbv.md', 'ref.gs1.org/standards/tds/2.3.0/'),
            ],
            'note': (
                'GS1 EPC Tag Data Standard release 2.3 (ratified Oct 2025) defining the Electronic '
                'Product Code and Gen 2 tag memory contents. EPCIS & CBV v0.6.0 moves URN ↔ GS1 '
                'Digital Link rules, check digits, field widths and percent encoding for 16 '
                'schemes into its own implementation (kits/full/epcis/digitallink.cjs) and checks '
                'SGTIN/LGTIN/SSCC/SGLN/PGLN structure; GCP length is supplied by the caller '
                'instead of downloading the GS1 registry, and the full TDS is not implemented.'
            ),
        },
        {
            'kind': 'format',
            'title': 'GS1 Digital Link Standard',
            'url': 'https://ref.gs1.org/standards/digital-link/',
            'year': None,
            'aliases': ['GS1 Digital Link'],
            'tags': ['GS1', '표준', '제조 이력 추적'],
            'cites': [('docs/references.md', 'ref.gs1.org/standards/digital-link')],
            'note': (
                'GS1 Digital Link standard defining the web URI representation of GS1 '
                'identifiers. EPCIS & CBV v0.6.0 implements URN ↔ Digital Link conversion for 16 '
                'schemes with its own code and 16 public round-trip test vectors '
                '(kits/full/epcis/digitallink.cjs), without downloading the GS1 registry.'
            ),
        },
        {
            'kind': 'project',
            'title': 'openepcis/openepcis-epc-digitallink-translator',
            'url': 'https://github.com/openepcis/openepcis-epc-digitallink-translator',
            'year': 2026,
            'aliases': ['openepcis-epc-digitallink-translator'],
            'tags': ['GS1', '표준', '제조 이력 추적'],
            'cites': [('docs/references.md', 'github.com/openepcis/openepcis-epc-digitallink-translator')],
            'note': (
                'Apache-2.0 Java library and Quarkus extension converting EPC URNs to GS1 '
                'Digital Link web URIs and back, validating check digits and GCP length. EPCIS & '
                'CBV v0.6.0 cites it as reference material for its own offline digitallink.cjs '
                'conversion; no code is included.'
            ),
        },
        {
            'kind': 'format',
            'title': 'UNTP Digital Traceability Events 0.8.0',
            'url': 'https://untp.unece.org/docs/specification/traceability-event/',
            'year': 2026,
            'aliases': ['UNTP DTE', 'Digital Traceability Events 0.8.0'],
            'tags': ['GS1', '표준', '형식', '제조 이력 추적'],
            'cites': [('docs/references.md', 'untp.unece.org/docs/specification/traceability-event')],
            'note': (
                'UN/CEFACT UN Transparency Protocol Digital Traceability Events specification '
                '(v0.8.0). EPCIS & CBV v0.6.0 reflects the W3C VC v2 / UNTP / GS1 EPCIS 2.0.1 '
                'context order, the [DigitalTraceabilityEvent, VerifiableCredential] type array, '
                'credentialSubject array and issuer shape in a light envelope adapter '
                '(kits/full/epcis/dte.cjs); original events are not modified and only offline '
                'structure validation is performed, with signature verification left as a later '
                'boundary.'
            ),
        },
        {
            'kind': 'article',
            'title': 'GS1 Verifiable Credentials and end-to-end traceability (Draft v0.4, 2022)',
            'url': 'https://ref.gs1.org/docs/2022/GS1-WhitePaper-VerifiableCredentials-EPCIS-end-to-end-traceability',
            'year': 2022,
            'aliases': ['GS1 VC White Paper'],
            'tags': ['GS1', '표준', '보안·안전', '제조 이력 추적'],
            'cites': [('docs/references.md', 'GS1-WhitePaper-VerifiableCredentials-EPCIS-end-to-end-traceability')],
            'note': (
                'GS1 white paper (draft v0.4, 2022) on Verifiable Credentials and end-to-end '
                'traceability. EPCIS & CBV v0.6.0 implements a masking projection that replaces '
                'object URIs with hash URIs and party/location GLNs with DID mappings or hashes, '
                'plus plaintext knowledge-graph connectivity checks; hashes carry '
                'domain-separation tags, and preimage guessability and DID resolution limits are '
                'documented in docs/epcis.md.'
            ),
        },
        {
            'kind': 'project',
            'title': 'jchen7222/supply-chain-event-platform',
            'url': 'https://github.com/jchen7222/supply-chain-event-platform',
            'year': 2026,
            'aliases': ['supply-chain-event-platform'],
            'tags': ['제조 이력 추적', '시간', '데이터 계약'],
            'cites': [('docs/references.md', 'github.com/jchen7222/supply-chain-event-platform')],
            'note': (
                'MIT-licensed bitemporal event-sourced supply-chain platform (append-only ledger, '
                'point-in-time folds, ErrorDeclaration corrections). EPCIS & CBV v0.6.0 reflects '
                'the separation of event_time and record_time, ErrorDeclaration corrections '
                'reusing event_id, and the deterministic as_of fold_state view in '
                'kits/full/epcis/fold.cjs and its fixed tests; the existing PostgreSQL schema is '
                'unchanged.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'OreProof: Verifiable Provenance with Limited Disclosure for Critical-Minerals Supply Chains Using Zero-Knowledge Proofs',
            'url': 'https://arxiv.org/abs/2609.00340',
            'year': 2026,
            'aliases': ['OreProof'],
            'tags': ['제조 이력 추적', '보안·안전', '검증'],
            'cites': [('docs/references.md', 'arxiv.org/abs/2609.00340')],
            'note': (
                'arXiv:2609.00340 (submitted 2026-08-31) design-science account of OreProof, a '
                'critical-minerals traceability platform combining on-chain/off-chain data, '
                'Groth16 zero-knowledge selective disclosure, Merkle-batched anchoring and '
                'UNTP-aligned verifiable credentials (Hrabar et al., 2026). EPCIS & CBV v0.6.0 '
                'adopts only the principle of keeping sensitive attributes off-chain and '
                'surfacing uncertainty as a separate state, adding salted SHA-256 commitment '
                'helpers (commitValue/verifyCommitment); Groth16 ZK predicate proofs are not '
                'implemented.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Building Digital Product Passports: EPCIS 2.0 Meets Knowledge Graphs',
            'url': 'https://doi.org/10.1109/RFID64926.2025.11015538',
            'year': 2025,
            'aliases': ['EPCIS 2.0 Meets Knowledge Graphs'],
            'tags': ['제조 이력 추적', '지식 그래프'],
            'cites': [('docs/references.md', 'doi.org/10.1109/RFID64926.2025.11015538')],
            'note': (
                'IEEE International Conference on RFID 2025 paper (Tolcha, Park & Kim) on building '
                'digital product passports by combining EPCIS 2.0 with knowledge graphs. EPCIS & '
                'CBV v0.6.0 cites it as motivation for GS1-key-based knowledge graphs and DPP '
                'history queries; a persistent knowledge-graph projection is left as a roadmap '
                'item, and v0.6.0 offers only local trace and co-occurrence contracts.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'AgriTrust: an adaptable semantic and geospatial framework for reconciling EUDR and Brazilian regulatory compliance',
            'url': 'https://www.frontiersin.org/journals/sustainable-food-systems/articles/10.3389/fsufs.2026.2003270/full',
            'year': 2026,
            'aliases': ['AgriTrust'],
            'tags': ['제조 이력 추적', '지식 그래프', '표준'],
            'cites': [('docs/references.md', 'frontiersin.org/journals/sustainable-food-systems/articles/10.3389/fsufs.2026.2003270')],
            'note': (
                'Frontiers in Sustainable Food Systems article (2026) presenting AgriTrust, a '
                'semantic and geospatial framework reconciling EUDR and Brazilian regulatory '
                'compliance. EPCIS & CBV v0.6.0 drew on its input/output lineage, distinction '
                'between unverifiable and failed, and data-contract/VC/mass-balance principles '
                'to add reviewRequired, fail-closed and UNMAPPED_RESOURCE states to contract '
                'results; SHACL/ODRL stores are not included.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Oliot EPCIS: An open-source EPCIS 2.0 system for supply chain transparency',
            'url': 'https://doi.org/10.1016/j.softx.2023.101477',
            'year': 2023,
            'aliases': ['Oliot EPCIS'],
            'tags': ['제조 이력 추적', 'SQL'],
            'cites': [('docs/references.md', 'doi.org/10.1016/j.softx.2023.101477')],
            'note': (
                'SoftwareX 23 (2023) paper by Ahn et al. describing Oliot EPCIS, an open-source '
                'EPCIS 2.0 system. EPCIS & CBV v0.6.0 cites it as the comparison basis for '
                'document-database choices on flexible EPCIS 2.0 extension fields; v0.6.0 adds '
                'no MongoDB dependency and keeps PostgreSQL 17 JSONB + GIN.'
            ),
        },
        {
            'kind': 'project',
            'title': 'openepcis/openepcis-dpp-ready',
            'url': 'https://github.com/openepcis/openepcis-dpp-ready',
            'year': 2026,
            'aliases': ['openepcis-dpp-ready'],
            'tags': ['GS1', '지식·온톨로지', '제조 이력 추적'],
            'cites': [('docs/references.md', 'github.com/openepcis/openepcis-dpp-ready')],
            'note': (
                'Apache-2.0 semantic vocabulary framework for Digital Product Passports '
                'harmonising GS1, EU ESPR, UNTP and CEN/CENELEC JTC 24. EPCIS & CBV v0.6.0 '
                'records it as a reference implementation for DPP vocabulary alignment; no '
                'runtime ontology download is added.'
            ),
        },
        {
            'kind': 'project',
            'title': 'saturnis-io/ephemeris',
            'url': 'https://github.com/saturnis-io/ephemeris',
            'year': 2026,
            'aliases': ['ephemeris'],
            'tags': ['제조 이력 추적', 'PostgreSQL'],
            'cites': [('docs/references.md', 'github.com/saturnis-io/ephemeris')],
            'note': (
                'Apache-2.0 open-core track-and-trace serialization engine for packaging lines '
                '(MQTT ingestion, EPCIS 2.0, PostgreSQL event store). EPCIS & CBV v0.6.0 cites '
                'it as a reference implementation for PostgreSQL JSONB + ltree hierarchies; it '
                'adds no ltree extension dependency (extension-free Lite kit, 24 controls '
                'unchanged).'
            ),
        },
        {
            'kind': 'format',
            'title': 'GS1 CBV 2.0.0 (Core Business Vocabulary)',
            'url': 'https://ref.gs1.org/standards/cbv/2.0.0/',
            'year': 2022,
            'aliases': ['GS1 CBV 2.0.0', 'CBV 2.0.0'],
            'tags': ['GS1', '표준', '제조 이력 추적'],
            'cites': [
                ('docs/references.md', '[GS1 CBV 2.0.0](https://ref.gs1.org/standards/cbv/2.0.0/)'),
                ('docs/references.md', 'cbv/2.0.0/#page=44'),
                ('docs/references.md', 'cbv/2.0.0/#page=96'),
                ('docs/cbv.md', 'GS1 CBV 2.0.0](https://ref.gs1.org/standards/cbv/2.0.0/)'),
            ],
            'note': (
                'GS1 Core Business Vocabulary 2.0.0 standard (ratified Jun 2022). EPCIS & CBV '
                'v0.6.0/v0.5.0 reflects its chapters 5–8 (sender/receiver differences, reserved '
                'namespaces, eight vocabulary groups and roles) in local checks, verifies 180 '
                'terms and 106 web-URI/URN pairs against the pinned ontology SHA-256, and '
                'compares against CBV 1.2.2 only as a difference marker without claiming legal '
                'compliance.'
            ),
        },
        {
            'kind': 'format',
            'title': 'GS1 CBV — Previous editions archive',
            'url': 'https://ref.gs1.org/standards/cbv/archive',
            'year': None,
            'aliases': ['GS1 CBV archive'],
            'tags': ['GS1', '표준'],
            'cites': [('docs/references.md', 'ref.gs1.org/standards/cbv/archive')],
            'note': (
                'GS1 archive page linking previous editions of the Core Business Vocabulary. '
                'EPCIS & CBV v0.6.0 cites it alongside CBV 2.0.0 for comparing the 1.2.2 edition '
                'as a difference marker only (not automatic migration or compliance).'
            ),
        },
        {
            'kind': 'format',
            'title': 'GS1 EPCIS 2.0.1 JSON-LD Context',
            'url': 'https://ref.gs1.org/standards/epcis/2.0.1/epcis-context.jsonld',
            'year': None,
            'aliases': ['EPCIS 2.0.1 JSON-LD context'],
            'tags': ['GS1', '표준', '형식'],
            'cites': [
                ('docs/references.md', '[JSON-LD 컨텍스트](https://ref.gs1.org/standards/epcis/2.0.1/epcis-context.jsonld)'),
            ],
            'note': (
                'GS1 EPCIS 2.0.1 JSON-LD context (SHA-256 pinned in scripts/verify-standards.py). '
                'EPCIS & CBV v0.6.0/v0.5.0 validates 180 terms, field web URIs and 106 matching '
                'URN pairs against the pinned context and ontology, and uses the fixed context '
                'address for @context.'
            ),
        },
        {
            'kind': 'format',
            'title': 'GS1 CBV 2.0.0 Ontology (Turtle)',
            'url': 'https://ref.gs1.org/standards/epcis/2.0.1/cbv-ontology.ttl',
            'year': None,
            'aliases': ['CBV ontology'],
            'tags': ['GS1', '표준', '온톨로지'],
            'cites': [
                ('docs/references.md', 'ref.gs1.org/standards/epcis/2.0.1/cbv-ontology.ttl'),
                ('docs/cbv.md', 'ref.gs1.org/standards/epcis/2.0.1/cbv-ontology.ttl'),
            ],
            'note': (
                'GS1 CBV ontology (Turtle) shipped with EPCIS 2.0.1. EPCIS & CBV v0.5.0/v0.6.0 '
                'checks the 106 web URI/URN pairs against this pinned ontology SHA-256.'
            ),
        },
        {
            'kind': 'format',
            'title': 'SEMIC Core Business Vocabulary 2.3.0',
            'url': 'https://semiceu.github.io/Core-Business-Vocabulary/releases/2.3.0/',
            'year': 2026,
            'aliases': ['SEMIC CBV 2.3.0'],
            'tags': ['표준', '지식·온톨로지'],
            'cites': [
                ('docs/references.md', '[SEMIC Core Business Vocabulary 2.3.0]'),
                ('docs/cbv.md', 'semiceu.github.io/Core-Business-Vocabulary/releases/2.3.0/'),
            ],
            'note': (
                'EU SEMIC Core Business Vocabulary 2.3.0 specification describing legal entities '
                'and registration numbers. EPCIS & CBV v0.5.0/v0.6.0 reads a limited LegalEntity '
                'example structure and documents the mapping to GS1 parties as an explicit '
                'synthetic contract.'
            ),
        },
        {
            'kind': 'format',
            'title': 'SEMIC Core Business Vocabulary 2.3.0 JSON-LD Context',
            'url': 'https://semiceu.github.io/Core-Business-Vocabulary/releases/2.3.0/context/core-business-ap.jsonld',
            'year': 2026,
            'aliases': ['SEMIC CBV context'],
            'tags': ['표준', '형식', '온톨로지'],
            'cites': [('docs/references.md', 'core-business-ap.jsonld')],
            'note': (
                'Pinned JSON-LD context for SEMIC Core Business Vocabulary 2.3.0. EPCIS & CBV '
                'v0.5.0/v0.6.0 pins its SHA-256 in scripts/verify-standards.py for the limited '
                'LegalEntity example structure.'
            ),
        },
        {
            'kind': 'format',
            'title': 'GS1 CBV 1.2.2 (prior edition)',
            'url': 'https://ref.gs1.org/standards/cbv/1.2.2/',
            'year': None,
            'aliases': ['GS1 CBV 1.2.2'],
            'tags': ['GS1', '표준'],
            'cites': [('docs/cbv.md', '[CBV 1.2.2](https://ref.gs1.org/standards/cbv/1.2.2/)')],
            'note': (
                'Prior GS1 Core Business Vocabulary 1.2.2 edition. EPCIS & CBV v0.5.0/v0.6.0 '
                'compares it with CBV 2.0.0 (75 of 76 retained, transforming excluded, 105 '
                'added) as a difference marker only; the result is not automatic migration or '
                'compliance.'
            ),
        },
    ],
}


def excerpt(line: str, limit: int = 220) -> str:
    text = ' '.join(line.strip().split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str, label: str) -> dict:
    prefix = f'https://github.com/Technoetic/{repository(label)}/blob/'
    hits = [(i, line) for i, line in enumerate(read_lines(file), 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'Expected 1 match for {needle!r} in {file} ({label}), found {len(hits)}')
    number, line = hits[0]
    return dict(
        file=file,
        line=number,
        url=f'{prefix}{commit}/{file}#L{number}',
        excerpt=excerpt(line),
    )


def repin(plugin: str, registry: dict, commit: str, old_lines, new_lines) -> dict:
    prefix = f'https://github.com/Technoetic/{repository(plugin)}/blob/'
    moved = unchanged = 0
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
                row['url'] = f'{prefix}{commit}/{file}#L{new_no}'
    return dict(moved=moved, unchanged=unchanged)


def apply_existing_updates(plugin: str, registry: dict, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    updated = {}
    for spec in EXISTING_UPDATES[plugin]:
        source = by_id.get(spec['id'])
        if source is None:
            raise ValueError(f'Missing existing source {spec["id"]}')
        evidence = [find_single_line(read_lines, commit, f, n, plugin) for f, n in spec['cites']]
        use = next((u for u in source['uses'] if u['plugin'] == plugin), None)
        if use is None:
            source['uses'].append(dict(plugin=plugin, role=spec['role'], evidence=evidence))
        else:
            use['role'] = spec['role']
            seen = {(r['file'], r['line']) for r in use['evidence']}
            use['evidence'].extend(r for r in evidence if (r['file'], r['line']) not in seen)
        if spec.get('note_append') and spec['note_append'].strip() not in source.get('note', ''):
            source['note'] = source.get('note', '') + spec['note_append']
        updated[spec['id']] = len(evidence)
    return updated


def add_new_sources(plugin: str, registry: dict, commit: str, read_lines) -> dict:
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s['keys']}
    added = {}
    for spec in NEW_SOURCES[plugin]:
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
        evidence = [find_single_line(read_lines, commit, f, n, plugin) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            tags=spec['tags'], keys=keys, aliases=spec['aliases'], note=spec['note'],
            uses=[dict(plugin=plugin, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, repos: dict, commits: dict, lines_at) -> dict:
    report = {}
    for plugin, spec in UPDATES.items():
        snap = registry['snapshots'][plugin]
        if (snap['version'], snap['commit']) != (spec['prior_version'], spec['prior_commit']):
            raise ValueError(f'Expected {plugin} {spec["prior_version"]} ({spec["prior_commit"]}), got {snap}')
        old_lines = lines_at(repos[plugin], spec['prior_commit'])
        new_lines = lines_at(repos[plugin], commits[plugin])
        comments = {}
        comments['repin'] = repin(plugin, registry, commits[plugin], old_lines, new_lines)
        comments['existing'] = apply_existing_updates(plugin, registry, commits[plugin], new_lines)
        comments['new'] = add_new_sources(plugin, registry, commits[plugin], new_lines)
        snap.update(
            version=spec['tag'],
            commit=commits[plugin],
            url=f'https://github.com/Technoetic/{spec["repo"]}/tree/{commits[plugin]}',
        )
        report[plugin] = comments
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    report['total_merged'] = len(merged)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--npd-repo', type=Path, required=True)
    parser.add_argument('--epcis-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    repos = {'node-pg-defense': args.npd_repo, 'epcis': args.epcis_repo}

    def git(repo: Path, *parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(repo), *parts]).decode('utf-8')

    commits = {}
    for plugin, spec in UPDATES.items():
        expected_repo = args.npd_repo if plugin == 'node-pg-defense' else args.epcis_repo
        resolved = git(expected_repo, 'rev-parse', '--verify', '--end-of-options',
                       f'refs/tags/{spec["tag"]}^{{commit}}').strip()
        if not re.fullmatch(r'[a-f0-9]{40}', resolved):
            parser.error(f'{spec["tag"]} did not resolve to a commit')
        prior = git(expected_repo, 'rev-parse', '--verify', '--end-of-options',
                    f'refs/tags/{spec["prior_version"]}^{{commit}}').strip()
        if prior != spec['prior_commit']:
            parser.error(f'{spec["prior_version"]} resolved to {prior}, expected {spec["prior_commit"]}')
        commits[plugin] = resolved

    @cache
    def lines_for(repo: Path, commit: str, file: str) -> list[str]:
        return git(repo, 'show', f'{commit}:{file}').lstrip('\ufeff').split('\n')

    def lines_at(repo: Path, commit: str):
        return functools_partial(lines_for, repo, commit)

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, repos, commits, lines_at)
    if args.apply:
        sync_releases.publish(ROOT, registry, original)
    print(json.dumps(dict(**report, commits=commits, applied=args.apply), ensure_ascii=False, indent=2))


def functools_partial(fn, *args):
    def call(file):
        return fn(*args, file)
    return call


if __name__ == '__main__':
    main()
