"""Pin node-pg-defense v0.17.0 and semantic-crosscheck v0.49.0 in Reference Atlas.

Repins all existing node-pg-defense (v0.15.1 -> v0.17.0) and semantic-crosscheck
(v0.46.0 -> v0.49.0) citations to the exact published commits, updates shared
OpenSSL/BioQ/AstroQ records without duplicating entries, and registers the newly
cited primary sources from node-pg-defense v0.16.0/v0.17.0 and
semantic-crosscheck v0.47.0/v0.48.0/v0.49.0.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from functools import cache
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / 'scripts') not in sys.path:
    sys.path.insert(0, str(ROOT / 'scripts'))

from build_catalog import build as build_catalog_files, merge_sources
from reference_identity import canonical_key, validate_catalog

REGISTRY = Path('data/registry.source.json')
ARTWORK = Path('docs/card-artwork-unique-prompts.json')

NPD_PLUGIN = 'node-pg-defense'
NPD_PREFIX = f'https://github.com/Technoetic/{NPD_PLUGIN}/blob/'
NPD_PRIOR_VERSION = 'v0.15.1'
NPD_PRIOR_COMMIT = '7bb63f46bcefcaf5109be4b3b80c6113f8f53a38'
NPD_TAG = 'v0.17.0'

SXC_PLUGIN = 'semantic-crosscheck'
SXC_PREFIX = f'https://github.com/Technoetic/{SXC_PLUGIN}/blob/'
SXC_PRIOR_VERSION = 'v0.46.0'
SXC_PRIOR_COMMIT = '41e0327cbba3624b6ffad9791106b32e61cc4499'
SXC_TAG = 'v0.49.0'

AV_VERSION = 'v0.68.0'
PR_VERSION = 'v0.2.1'

# Three docs/references.md rows in node-pg-defense expanded their control-range
# column between v0.15.1 and v0.16.0/v0.17.0; map those prefixes unambiguously.
NPD_SHIFTED_NEEDLES = [
    ('| 39–46 | [NIST FIPS 203 (ML-KEM)]', '| 39–46, 50, 55 | [NIST FIPS 203 (ML-KEM)]'),
    ('| 41, 43 · Wycheproof ML-DSA·HPKE |', '| 41, 43, 52 · Wycheproof ML-DSA·HPKE |'),
    ('| 44 · KMIP 3.0 | [OASIS KMIP Profiles v3.0 (CSD02)]', '| 44, 54 · KMIP 3.0 | [OASIS KMIP Profiles v3.0 (CSD02)]'),
]


def clip_excerpt(line: str, limit: int = 220) -> str:
    text = ' '.join(line.strip().split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, prefix: str, commit: str, file: str, needle: str, label: str) -> dict:
    hits = [(i, line) for i, line in enumerate(read_lines(file), 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'Expected 1 match for {needle!r} in {file} ({label}), found {len(hits)}')
    number, line = hits[0]
    return dict(
        file=file,
        line=number,
        url=f'{prefix}{commit}/{file}#L{number}',
        excerpt=clip_excerpt(line),
    )


def repin_plugin_citations(
    registry: dict,
    plugin: str,
    prefix: str,
    commit: str,
    read_lines,
    shifted_needles: list[tuple[str, str]] | None = None,
) -> tuple[dict[str, str], int, int]:
    remapped: dict[str, str] = {}
    total = 0
    moved = 0
    shifted = shifted_needles or []

    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != plugin:
                continue
            for row in use['evidence']:
                total += 1
                old_url = row['url']
                file = row['file']
                excerpt = row['excerpt']
                lines = read_lines(file)

                # 1. Exact substring match (normalized whitespace)
                norm_lines = [' '.join(line.strip().split()) for line in lines]
                needle = excerpt[:-1] if excerpt.endswith('…') else excerpt
                hits = [i + 1 for i, norm in enumerate(norm_lines) if needle in norm]

                # 2. Fallback for explicitly documented control-range expansions
                if len(hits) != 1 and shifted:
                    for old_prefix, new_prefix in shifted:
                        if excerpt.startswith(old_prefix):
                            hits = [i + 1 for i, norm in enumerate(norm_lines) if new_prefix in norm]
                            if len(hits) == 1:
                                row['excerpt'] = clip_excerpt(lines[hits[0] - 1])
                            break

                if len(hits) != 1:
                    raise ValueError(
                        f'Could not uniquely repin {source["id"]} ({plugin}) {file}:{row["line"]} '
                        f'hits={hits} excerpt={excerpt[:90]!r}'
                    )
                new_line = hits[0]
                if new_line != row['line']:
                    moved += 1
                row['line'] = new_line
                new_url = f'{prefix}{commit}/{file}#L{new_line}'
                row['url'] = new_url
                if len(row['excerpt']) > 220:
                    row['excerpt'] = clip_excerpt(lines[new_line - 1])
                remapped[old_url] = new_url

    return remapped, total, moved


NPD_EXISTING_UPDATES = [
    dict(
        id='url:https://openssl-library.org/news/vulnerabilities-3.5',
        plugin=NPD_PLUGIN,
        cites=[('docs/references.md', '30, 46 · OpenSSL DANE/TLSA 공지')],
        aliases_append=['CVE-2026-84786'],
        note_append=(
            'Node PG Defense v0.17.0 extends the OpenSSL advisory matrix with CVE-2026-84786 '
            '(SSL_dane_tlsa_add NULL dereference DoS from SecAdv 2026-12-01, fixed in 3.0.24/3.5.10/4.0.4/4.1.1).'
        ),
    ),
    dict(
        id='url:https://bioq.bio/docs',
        plugin=NPD_PLUGIN,
        cites=[('docs/references.md', '[BioQ API Docs (`/variant`·`/cooccur`·`/ot_stage_basis`)]')],
        note_append=(
            'Node PG Defense v0.17.0 adopts BioQ report-contract patterns without runtime calls or code reuse: '
            'explicit advisoryVintage/ADVISORY_NOT_ANSWERED offline baseline disclosure, '
            'buildReadinessGate() separating claimAllowed from descriptiveClaimAllowed, and AST 200k step-budget disclosure.'
        ),
    ),
    dict(
        id='url:https://astroq.ai3discovery.com/docs',
        plugin=NPD_PLUGIN,
        cites=[('docs/references.md', '[AstroQ API Docs (`openapi.json`)]')],
        note_append=(
            'Node PG Defense v0.17.0 adopts AstroQ freshness/not-answered disclosure semantics for offline '
            'advisory baselines (advisoryVintage and ADVISORY_NOT_ANSWERED) with zero runtime calls or copied code.'
        ),
    ),
]

SXC_EXISTING_UPDATES = [
    dict(
        id='url:https://bioq.bio/docs',
        plugin=SXC_PLUGIN,
        cites=[('docs/releases/v0.49.0.md', '**v0.49.0** draws strictly on distinct contracts')],
        note_append=(
            'Semantic Crosscheck v0.49.0 draws strictly on six BioQ contracts unused in v0.45.0: '
            '/overlay (shared-cohort collapsing), /structure (self_estimate vs measured refusal), '
            '/cooccur (claim_readiness separation), /cell_neighbour (+1 smoothed permutation null), '
            '/pubchem_preferred (supersession cycle and unmapped-terminal audit), and /variant '
            '(ordered_window truncation guard); zero runtime calls or copied code.'
        ),
    ),
    dict(
        id='url:https://astroq.ai3discovery.com/docs',
        plugin=SXC_PLUGIN,
        cites=[
            ('docs/releases/v0.47.0.md', 'This release is about the *items* side, taken from AstroQ'),
            ('docs/releases/v0.49.0.md', '**v0.49.0** draws strictly on distinct contracts'),
        ],
        note_append=(
            'Semantic Crosscheck v0.47.0 used AstroQ /object/anomalies and /known for three-stage '
            'disagreement_triage() with explicit checked traces. v0.49.0 draws separately on AstroQ '
            '/freshness (serving_freshness_audit() build-vs-serving generation parity and pre-flip '
            'positive-control guard_checks); zero runtime calls or copied code.'
        ),
    ),
]

NPD_NEW_SOURCES = [
    dict(
        url='https://nodejs.org/en/blog/vulnerability/december-2026-security-releases',
        other_urls=[],
        kind='article',
        title='Node.js December 9, 2026 Security Releases (CVE-2026-143942, 143943, 143948)',
        year=2026,
        aliases=['Node.js Dec 2026 Security Releases', 'CVE-2026-143942', 'CVE-2026-143943', 'CVE-2026-143948'],
        tags=['보안', 'Node.js', 'TLS'],
        note=(
            'OpenJS Node.js December 9, 2026 security releases establishing patch floors 22.24.0, 24.24.0, '
            'and 26.15.0. Node PG Defense v0.17.0 raises runtime and Dockerfile patch floors and adds '
            'static/runtime guards for CVE-2026-143942 (TLS 1.2 mTLS renegotiation auth bypass), '
            'CVE-2026-143943 (bracketed IPv6 literal hostname verification bypass), and '
            'CVE-2026-143948 (encrypted public PEM PEM_def_callback stdin hang DoS).'
        ),
        cites=[('docs/references.md', '[Node.js December 9, 2026 Security Releases]')],
    ),
    dict(
        url='https://eprint.iacr.org/2023/1933',
        other_urls=[],
        kind='paper',
        title='Keeping Up with the KEMs: Stronger Security Notions for KEMs and Automated Analysis of KEM-based Protocols',
        year=2024,
        aliases=['Cremers Dax Medinger 2024', 'MAL-BIND', 'LEAK-BIND', 'ePrint 2023/1933'],
        tags=['보안', 'PQC', '표준'],
        note=(
            'Cremers, Dax & Medinger (ACM CCS 2024, IACR ePrint 2023/1933). Formalizes MAL-BIND and '
            'LEAK-BIND binding security notions for KEMs. Node PG Defense v0.17.0 control 56 tests '
            'hybrid KEM combiners in scripts/verify-pqc.cjs for both public-key (pkBound) and '
            'ciphertext (ctBound) substitution rejection.'
        ),
        cites=[('docs/references.md', 'ePrint 2023/1933')],
    ),
    dict(
        url='https://eprint.iacr.org/2020/1525',
        other_urls=[],
        kind='paper',
        title='Beyond Unforgeability: Security Properties of Signature Schemes',
        year=2021,
        aliases=['BUFF', 'Cremers et al. 2021', 'ePrint 2020/1525'],
        tags=['보안', 'PQC', '표준'],
        note=(
            'Cremers, Düzlü, Fiedler, Fischlin & Janson (IEEE S&P 2021, IACR ePrint 2020/1525). '
            'Defines BUFF (Beyond UnForgeability Features: exclusive ownership, message-bound '
            'signatures, non-resignability). Node PG Defense v0.17.0 control 56 checks composite '
            'ML-DSA strict-AND verification and signer public-key context binding (verifyCompositeAndBuffBinding).'
        ),
        cites=[('docs/references.md', 'ePrint 2020/1525')],
    ),
    dict(
        url='https://www.rfc-editor.org/info/rfc10082',
        other_urls=[],
        kind='format',
        title='RFC 10082: Composite ML-DSA for Use in the Cryptographic Message Syntax (CMS)',
        year=2026,
        aliases=['Composite ML-DSA CMS', 'RFC 10082'],
        tags=['보안', 'PQC', '표준'],
        note=(
            'IETF RFC 10082 specifying composite ML-DSA signatures in CMS. Node PG Defense v0.17.0 '
            'control 56 bans logical-OR (||) verification of composite signatures, enforces strict-AND '
            'verification alongside RFC 10073, and records RFC 10082 in the CBOM IETF final baseline.'
        ),
        cites=[('docs/references.md', '[IETF RFC 10082 (Composite ML-DSA for Use in CMS)]')],
    ),
    dict(
        url='https://eprint.iacr.org/2026/2414',
        other_urls=[],
        kind='paper',
        title='Reverse-Bleichenbacher Attack on Legacy RSA PKCS#1 v1.5 Padding',
        year=2026,
        aliases=['Reverse-Bleichenbacher', 'ePrint 2026/2414'],
        tags=['보안', '표준'],
        note=(
            'IACR ePrint 2026/2414 demonstrating practical Reverse-Bleichenbacher padding-oracle '
            'recovery (~1,801 queries) against legacy RSA_PKCS1_PADDING. Node PG Defense v0.17.0 '
            'control 56 flags RSA_PKCS1_PADDING in static JS/TS analysis and directs callers to '
            'RSA_PKCS1_OAEP_PADDING or ML-KEM.'
        ),
        cites=[('docs/references.md', 'ePrint 2026/2414')],
    ),
    dict(
        url='https://www.rfc-editor.org/info/rfc9846',
        other_urls=[],
        kind='format',
        title='RFC 9846: TLS 1.3 and Deprecation of TLS 1.0/1.1',
        year=2026,
        aliases=['RFC 9846'],
        tags=['보안', 'TLS', '표준'],
        note=(
            'IETF RFC 9846 formalizing deprecation of TLS 1.0/1.1 in favor of TLS 1.3. Node PG '
            'Defense v0.17.0 control 56 flags explicit TLSv1/TLSv1.1 minVersion settings and '
            'records RFC 9846 in the CBOM IETF final baseline.'
        ),
        cites=[('docs/references.md', '[RFC 9846 (TLS 1.3)]')],
    ),
    dict(
        url='https://www.rfc-editor.org/info/rfc9909',
        other_urls=[],
        kind='format',
        title='RFC 9909: Internet X.509 Public Key Infrastructure — Algorithm Identifiers for SLH-DSA',
        year=2026,
        aliases=['RFC 9909', 'SLH-DSA X.509'],
        tags=['보안', 'PQC', '표준'],
        note=(
            'IETF RFC 9909 defining NIST CSOR OIDs for SLH-DSA in X.509 (.20–.31 slh-dsa, .32–.34 '
            'hash-ml-dsa). Node PG Defense v0.17.0 fixes the OID table bug in scripts/verify-pqc.cjs '
            'so .20–.31 classify as slh-dsa rather than ml-dsa and adds RFC 9909 to the CBOM baseline.'
        ),
        cites=[('docs/references.md', '[RFC 9909 (SLH-DSA X.509)]')],
    ),
    dict(
        url='https://www.rfc-editor.org/info/rfc9814',
        other_urls=[],
        kind='format',
        title='RFC 9814: Use of the SLH-DSA Signature Algorithm in the Cryptographic Message Syntax (CMS)',
        year=2026,
        aliases=['RFC 9814', 'SLH-DSA CMS'],
        tags=['보안', 'PQC', '표준'],
        note=(
            'IETF RFC 9814 specifying SLH-DSA in CMS. Node PG Defense v0.17.0 adds RFC 9814 to '
            'the CBOM IETF final standards baseline in lib/pqc-scan.cjs.'
        ),
        cites=[('docs/references.md', '[RFC 9814 (SLH-DSA CMS)]')],
    ),
    dict(
        url='https://www.rfc-editor.org/info/rfc9882',
        other_urls=[],
        kind='format',
        title='RFC 9882: Use of the ML-DSA Signature Algorithm in the Cryptographic Message Syntax (CMS)',
        year=2026,
        aliases=['RFC 9882', 'ML-DSA CMS'],
        tags=['보안', 'PQC', '표준'],
        note=(
            'IETF RFC 9882 specifying ML-DSA in CMS. Node PG Defense v0.17.0 adds RFC 9882 to '
            'the CBOM IETF final standards baseline in lib/pqc-scan.cjs.'
        ),
        cites=[('docs/references.md', '[RFC 9882 (ML-DSA CMS)]')],
    ),
    dict(
        url='https://www.nsa.gov/Cybersecurity/Quantum/',
        other_urls=[],
        kind='article',
        title='NSA Post-Quantum Resource Hub — CNSA 2.0 (PP-26-4956)',
        year=2026,
        aliases=['CNSA 2.0', 'NSA PP-26-4956'],
        tags=['보안', 'PQC'],
        note=(
            'NSA Commercial National Security Algorithm Suite 2.0 policy (PP-26-4956, mandating '
            'CNSA 2.0 for new NSS acquisitions from 2027-01-01). Node PG Defense v0.16.0 control 50 '
            'flags mid-tier PQC parameter sets at high-value boundaries where ML-KEM-1024 and '
            'ML-DSA-87 are required.'
        ),
        cites=[('docs/references.md', '[NSA Post-Quantum Resource Hub — CNSA 2.0 (PP-26-4956)]')],
    ),
    dict(
        url='https://www.rfc-editor.org/info/rfc10073',
        other_urls=[],
        kind='format',
        title='RFC 10073: Composite ML-DSA for Use in X.509 Public Key Infrastructure',
        year=2026,
        aliases=['RFC 10073', 'Composite ML-DSA X.509'],
        tags=['보안', 'PQC', '표준'],
        note=(
            'IETF RFC 10073 defining composite ML-DSA OIDs (under 1.3.6.1.5.5.7.6) for X.509 '
            'certificates. Node PG Defense v0.16.0 control 51 distinguishes composite OIDs from pure '
            'ML-DSA X.509 (RFC 9881), and v0.17.0 control 56 enforces strict-AND verification.'
        ),
        cites=[('docs/references.md', '[IETF RFC 10073 (Composite ML-DSA for Use in X.509)]')],
    ),
    dict(
        url='https://www.rfc-editor.org/info/rfc10042',
        other_urls=[],
        kind='format',
        title='RFC 10042: Post-Quantum Traditional (PQ/T) Hybrid Key Exchange for SSH',
        year=2026,
        aliases=['RFC 10042', 'PQ SSH KEX'],
        tags=['보안', 'PQC', '표준'],
        note=(
            'IETF RFC 10042 defining hybrid PQ/T SSH key exchange (mlkem768x25519-sha256, '
            'mlkem768nistp256-sha256, mlkem1024nistp384-sha384). Node PG Defense v0.16.0 control 53 '
            'audits sshd_config and SSH KEX lists separately from TLS RFC 10024.'
        ),
        cites=[('docs/references.md', '[IETF RFC 10042 (PQ/T Hybrid Key Exchange for SSH)]')],
    ),
]

SXC_NEW_SOURCES = [
    dict(
        url='https://arxiv.org/abs/1806.04649',
        other_urls=[],
        kind='paper',
        title='Concordance and Discordance in Cosmology',
        year=2019,
        aliases=['Raveri & Hu 2019', 'arXiv:1806.04649'],
        tags=['검증', '평가·테스트', '신뢰성'],
        note=(
            'Raveri & Hu (Phys. Rev. D 99, 043506, 2019; arXiv:1806.04649). Formulates correlated '
            'multi-probe tension decomposition when datasets share covariance. Semantic Crosscheck '
            'v0.49.0 adapts the GLS correlated-residual principle in disagreement.three_cornered_hat_correlated() '
            'with a pure-stdlib Cholesky SPD solver; methodology only, zero copied code or data.'
        ),
        cites=[('docs/releases/v0.49.0.md', '[arXiv:1806.04649]')],
    ),
    dict(
        url='https://arxiv.org/abs/1910.07820',
        other_urls=[],
        kind='paper',
        title='Assessing tension metrics with dark energy and CMB data',
        year=2021,
        aliases=['Lemos et al. 2021', 'arXiv:1910.07820'],
        tags=['검증', '평가·테스트', '신뢰성'],
        note=(
            'Lemos et al. (MNRAS 505, 6179, 2021; arXiv:1910.07820). Systematic comparison of '
            'Gaussian and correlated tension estimators across probes. Semantic Crosscheck v0.49.0 '
            'references it alongside Raveri & Hu for correlated multi-source tension accounting '
            'in disagreement.three_cornered_hat_correlated(); methodology only.'
        ),
        cites=[('docs/releases/v0.49.0.md', '[arXiv:1910.07820]')],
    ),
    dict(
        url='https://arxiv.org/abs/2610.03447',
        other_urls=[],
        kind='paper',
        title='DES Y6 Cross-Survey Correlated Tension Accounting',
        year=2026,
        aliases=['DES Y6', 'arXiv:2610.03447'],
        tags=['검증', '평가·테스트', '신뢰성'],
        note=(
            'DES Collaboration (DES Y6, arXiv:2610.03447, 2026). Cross-survey correlated tension '
            'accounting preventing positively correlated probes from overstating discordance. '
            'Referenced in Semantic Crosscheck v0.49.0 disagreement.three_cornered_hat_correlated(); '
            'methodology only, zero copied code or data.'
        ),
        cites=[('docs/releases/v0.49.0.md', '[arXiv:2610.03447]')],
    ),
    dict(
        url='https://arxiv.org/abs/2602.19363',
        other_urls=[],
        kind='paper',
        title='Distribution-Free Conformal Calibration Across Heterogeneous Strata',
        year=2026,
        aliases=['Mendes et al. 2026', 'arXiv:2602.19363'],
        tags=['검증', '평가·테스트', '신뢰성'],
        note=(
            'Mendes et al. (arXiv:2602.19363, 2026). Distribution-free Mondrian/split conformal '
            'calibration across heterogeneous strata. Semantic Crosscheck v0.49.0 implements '
            'disagreement.mondrian_conformal_check() computing finite-sample per-stratum quantiles '
            'k = ceil((n + 1)(1 - alpha)) and flagging underpowered strata; methodology only.'
        ),
        cites=[('docs/releases/v0.49.0.md', '[arXiv:2602.19363]')],
    ),
    dict(
        url='https://arxiv.org/abs/2412.10544',
        other_urls=[],
        kind='paper',
        title='Finite-Sample Conformal Interval Diagnostics Under Distribution Shift',
        year=2024,
        aliases=['Giertych et al. 2024', 'arXiv:2412.10544'],
        tags=['검증', '평가·테스트', '신뢰성'],
        note=(
            'Giertych et al. (arXiv:2412.10544, 2024). Finite-sample conformal interval diagnostics '
            'under distribution shift. Referenced in Semantic Crosscheck v0.49.0 '
            'disagreement.mondrian_conformal_check() for aggregate shortfall reporting without '
            'parametric Gaussianity assumptions; methodology only.'
        ),
        cites=[('docs/releases/v0.49.0.md', '[arXiv:2412.10544]')],
    ),
    dict(
        url='https://github.com/ontop/ontop',
        other_urls=[],
        kind='project',
        title='Ontop (SPARQL-to-SQL Virtual Knowledge Graph System)',
        year=2026,
        aliases=['Ontop', 'ontop/ontop'],
        tags=['검증', '온톨로지', 'PostgreSQL'],
        note=(
            'Ontop (Apache-2.0) virtual knowledge graph engine translating SPARQL queries via OBDA/R2RML '
            'mappings to SQL. Semantic Crosscheck v0.48.0 adds the opt-in `sxc.py ontop` diagnostic '
            'comparing Ontop SPARQL membership answers against direct SQL keys without bundling Ontop.'
        ),
        cites=[('docs/releases/v0.48.0.md', '- **Ontop** (https://github.com/ontop/ontop, Apache-2.0):')],
    ),
    dict(
        url='https://github.com/RDFLib/pySHACL',
        other_urls=[],
        kind='project',
        title='pySHACL (Python SHACL Validator)',
        year=2026,
        aliases=['pySHACL', 'RDFLib/pySHACL'],
        tags=['검증', 'SHACL'],
        note=(
            'pySHACL (Apache-2.0) reference SHACL validator. Semantic Crosscheck v0.48.0 promotes '
            'pySHACL with OWL-RL inference (`reason --shacl-gold`) as an opt-in gold comparison '
            'against the base SHACL run (`shacl:gold:<id>`).'
        ),
        cites=[('docs/releases/v0.48.0.md', '- **pySHACL** (https://github.com/RDFLib/pySHACL, Apache-2.0')],
    ),
    dict(
        url='https://github.com/liveontologies/elk-reasoner',
        other_urls=[],
        kind='project',
        title='ELK Reasoner (OWL 2 EL Ontology Reasoner)',
        year=2026,
        aliases=['ELK', 'elk-reasoner'],
        tags=['검증', '온톨로지'],
        note=(
            'ELK (Apache-2.0) polynomial-time OWL 2 EL reasoner. Semantic Crosscheck v0.48.0 adds '
            '`owl_profile.detect_profile` and opt-in `reason --elk` cross-checking EL ontologies '
            'alongside HermiT (`owl:elk`) via an external wrapper.'
        ),
        cites=[('docs/releases/v0.48.0.md', '- **ELK** (https://github.com/liveontologies/elk-reasoner, Apache-2.0):')],
    ),
    dict(
        url='https://doi.org/10.4018/ijswis.2014040102',
        other_urls=['https://github.com/oeg-upm/OOPS', 'https://oops.linkeddata.es'],
        kind='paper',
        title='OOPS! (OntOlogy Pitfall Scanner!): An On-line Tool for Ontology Evaluation',
        year=2014,
        aliases=['OOPS!', 'Poveda-Villalon et al. 2014'],
        tags=['검증', '온톨로지'],
        note=(
            'Poveda-Villalón, Gómez-Pérez & Suárez-Figueroa (IJSWIS 10(2), 2014; DOI 10.4018/ijswis.2014040102). '
            'Catalogues ontology modeling pitfalls exposed via the OOPS! REST API. Semantic Crosscheck '
            'v0.48.0 adds opt-in `reason --oops` fail-closed pitfall scanning (`oops:<code>`, `oops:scan`).'
        ),
        cites=[('docs/releases/v0.48.0.md', 'DOI 10.4018/ijswis.2014040102.')],
    ),
    dict(
        url='https://github.com/SDM-TIB/Trav-SHACL',
        other_urls=[],
        kind='project',
        title='Trav-SHACL (Efficient SHACL Validation via Shape Traversal Planning)',
        year=2021,
        aliases=['Trav-SHACL', 'SDM-TIB/Trav-SHACL'],
        tags=['검증', 'SHACL'],
        note=(
            'Trav-SHACL (WWW 2021, GPL-3.0) shape traversal ordering and query rewriting. Semantic '
            'Crosscheck v0.48.0 adopts only the cheapest-first value-group validation ordering concept; '
            'zero GPL-3.0 code is copied or integrated.'
        ),
        cites=[('docs/releases/v0.48.0.md', '- **Trav-SHACL** (https://github.com/SDM-TIB/Trav-SHACL, GPL-3.0')],
    ),
    dict(
        url='https://github.com/rdf-ext/shacl-engine',
        other_urls=[],
        kind='project',
        title='shacl-engine (Node.js SHACL Validation Engine)',
        year=2026,
        aliases=['shacl-engine', 'rdf-ext/shacl-engine'],
        tags=['검증', 'SHACL'],
        note=(
            'shacl-engine (MIT) fast Node.js SHACL engine. Semantic Crosscheck v0.48.0 defines an '
            'opt-in external engine comparison contract (`shacl_engine.py`) to cross-check pySHACL '
            'validation reports.'
        ),
        cites=[('docs/releases/v0.48.0.md', '- **shacl-engine** (https://github.com/rdf-ext/shacl-engine, MIT):')],
    ),
]


def apply_existing_updates(registry: dict, artwork: dict, updates: list[dict], prefix: str, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    asset_by_id = {a['sourceId']: a for a in artwork['assets']}
    updated = {}
    for spec in updates:
        sid = spec['id']
        plugin = spec['plugin']
        source = by_id[sid]
        use = next((u for u in source['uses'] if u['plugin'] == plugin), None)
        if use is None:
            use = dict(plugin=plugin, role='reference', evidence=[])
            source['uses'].append(use)
        existing_urls = {row['url'] for row in use['evidence']}
        added_rows = 0
        for file, needle in spec['cites']:
            row = find_single_line(read_lines, prefix, commit, file, needle, f'{sid}:{plugin}')
            if row['url'] not in existing_urls:
                use['evidence'].append(row)
                existing_urls.add(row['url'])
                added_rows += 1
        append = spec['note_append']
        if append not in source['note']:
            sep = '' if source['note'].endswith(' ') else ' '
            source['note'] = source['note'] + sep + append
        for alias in spec.get('aliases_append', []):
            if alias not in source.setdefault('aliases', []):
                source['aliases'].append(alias)
        if sid in asset_by_id:
            all_urls = [row['url'] for u in source['uses'] for row in u['evidence']]
            asset_by_id[sid]['evidenceUrls'] = list(all_urls)
            asset_by_id[sid]['currentEvidenceUrls'] = list(all_urls)
        updated[f'{sid}::{plugin}'] = added_rows
    return updated


def add_new_sources(registry: dict, plugin: str, prefix: str, commit: str, read_lines, specs: list[dict]) -> dict:
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s.get('keys', [s['id']])}
    added = {}
    for spec in specs:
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
        evidence = [find_single_line(read_lines, prefix, commit, f, n, sid) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid,
            kind=spec['kind'],
            title=spec['title'],
            url=spec['url'],
            year=spec['year'],
            keys=keys,
            aliases=spec['aliases'],
            tags=spec['tags'],
            note=spec['note'],
            uses=[dict(plugin=plugin, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, artwork: dict, npd_commit: str, npd_read_lines, sxc_commit: str, sxc_read_lines) -> dict:
    if registry['snapshots']['agentic-vault']['version'] != AV_VERSION:
        raise ValueError('Unexpected agentic-vault version')
    if registry['snapshots']['agentic-vault-prompt-router']['version'] != PR_VERSION:
        raise ValueError('Unexpected agentic-vault-prompt-router version')
    npd_snap = registry['snapshots'][NPD_PLUGIN]
    if (npd_snap['version'], npd_snap['commit']) != (NPD_PRIOR_VERSION, NPD_PRIOR_COMMIT):
        raise ValueError(f'Expected {NPD_PLUGIN} {NPD_PRIOR_VERSION} ({NPD_PRIOR_COMMIT}), got {npd_snap}')
    sxc_snap = registry['snapshots'][SXC_PLUGIN]
    if (sxc_snap['version'], sxc_snap['commit']) != (SXC_PRIOR_VERSION, SXC_PRIOR_COMMIT):
        raise ValueError(f'Expected {SXC_PLUGIN} {SXC_PRIOR_VERSION} ({SXC_PRIOR_COMMIT}), got {sxc_snap}')

    npd_map, npd_rebound, npd_moved = repin_plugin_citations(
        registry, NPD_PLUGIN, NPD_PREFIX, npd_commit, npd_read_lines, NPD_SHIFTED_NEEDLES
    )
    sxc_map, sxc_rebound, sxc_moved = repin_plugin_citations(
        registry, SXC_PLUGIN, SXC_PREFIX, sxc_commit, sxc_read_lines
    )

    for asset in artwork['assets']:
        for field in ('evidenceUrls', 'currentEvidenceUrls', 'generationEvidenceUrls'):
            if field not in asset:
                continue
            new_list = []
            for url in asset[field]:
                if url.startswith(NPD_PREFIX):
                    new_list.append(npd_map.get(url, url))
                elif url.startswith(SXC_PREFIX):
                    new_list.append(sxc_map.get(url, url))
                else:
                    new_list.append(url)
            asset[field] = new_list

    npd_updated = apply_existing_updates(registry, artwork, NPD_EXISTING_UPDATES, NPD_PREFIX, npd_commit, npd_read_lines)
    sxc_updated = apply_existing_updates(registry, artwork, SXC_EXISTING_UPDATES, SXC_PREFIX, sxc_commit, sxc_read_lines)
    npd_added = add_new_sources(registry, NPD_PLUGIN, NPD_PREFIX, npd_commit, npd_read_lines, NPD_NEW_SOURCES)
    sxc_added = add_new_sources(registry, SXC_PLUGIN, SXC_PREFIX, sxc_commit, sxc_read_lines, SXC_NEW_SOURCES)

    npd_snap.update(
        version=NPD_TAG,
        commit=npd_commit,
        url=f'https://github.com/Technoetic/{NPD_PLUGIN}/tree/{npd_commit}',
    )
    sxc_snap.update(
        version=SXC_TAG,
        commit=sxc_commit,
        url=f'https://github.com/Technoetic/{SXC_PLUGIN}/tree/{sxc_commit}',
    )
    now = datetime.now(timezone.utc).isoformat()
    registry['updatedAt'] = now
    artwork['updatedAt'] = now

    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(
        npd=dict(rebound=npd_rebound, moved=npd_moved, updated=npd_updated, added=npd_added),
        sxc=dict(rebound=sxc_rebound, moved=sxc_moved, updated=sxc_updated, added=sxc_added),
        total_merged=len(merged),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--npd-repo', type=Path, required=True)
    parser.add_argument('--npd-commit', required=True)
    parser.add_argument('--sxc-repo', type=Path, required=True)
    parser.add_argument('--sxc-commit', required=True)
    parser.add_argument('--public-ref-npd', default=f'refs/tags/{NPD_TAG}')
    parser.add_argument('--public-ref-sxc', default=f'refs/tags/{SXC_TAG}')
    parser.add_argument('--allow-untagged', action='store_true')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    for name, sha in (('npd', args.npd_commit), ('sxc', args.sxc_commit)):
        if not re.fullmatch(r'[a-f0-9]{40}', sha):
            parser.error(f'Expected full 40-char commit SHA for {name}')

    def git(repo: Path, *parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(repo), *parts]).decode('utf-8')

    if args.apply and not args.allow_untagged:
        for repo, ref, sha in (
            (args.npd_repo, args.public_ref_npd, args.npd_commit),
            (args.sxc_repo, args.public_ref_sxc, args.sxc_commit),
        ):
            resolved = git(repo, 'rev-parse', '--verify', '--end-of-options', f'{ref}^{{commit}}').strip()
            if resolved != sha:
                parser.error(f'{ref} in {repo} resolved to {resolved}, expected {sha}')

    @cache
    def npd_lines(file: str) -> list[str]:
        return git(args.npd_repo, 'show', f'{args.npd_commit}:{file}').split('\n')

    @cache
    def sxc_lines(file: str) -> list[str]:
        return git(args.sxc_repo, 'show', f'{args.sxc_commit}:{file}').split('\n')

    registry = json.loads((ROOT / REGISTRY).read_text(encoding='utf-8'))
    artwork = json.loads((ROOT / ARTWORK).read_text(encoding='utf-8'))
    report = prepare(registry, artwork, args.npd_commit, npd_lines, args.sxc_commit, sxc_lines)

    if args.apply:
        (ROOT / REGISTRY).write_text(
            json.dumps(registry, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
            newline='\n',
        )
        (ROOT / ARTWORK).write_text(
            json.dumps(artwork, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
            newline='\n',
        )
        build_catalog_files(ROOT)

    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
