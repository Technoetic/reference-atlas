"""Pin semantic-crosscheck v0.55.0 in Reference Atlas.

Repins every existing semantic-crosscheck citation from v0.52.0 to the published
v0.55.0 commit, links 1 cross-axis source (PostgreSQL 18 CREATE TABLE), appends
v0.53.0..v0.55.0 evidence rows to 8 existing semantic-crosscheck sources, and
registers all 18 newly cited primary sources across v0.53.0, v0.54.0, and
v0.55.0. Writes atomically via sync_releases.publish.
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

PLUGIN = 'semantic-crosscheck'
PREFIX = f'https://github.com/Technoetic/{PLUGIN}/blob/'
PRIOR_VERSION = 'v0.52.0'
PRIOR_COMMIT = '39452e6974a2fd014e7154ccda34c353fc45f8ff'
TAG = 'v0.55.0'

# When a pre-existing citation row had its pinned commit bumped in place between
# v0.52.0 and v0.55.0, remap it unambiguously by substring needle.
REPIN_FALLBACKS = {
    ('github:w3c/data-shapes', 'THIRD_PARTY.md', 199): (
        '| [W3C SHACL test suite](https://github.com/w3c/data-shapes) (`data-shapes-test-suite/tests/core`)'
    ),
}

ALIAS_KEYS: dict[str, list[str]] = {}

EXISTING_UPDATES = [
    # --- 1 cross-axis source gaining a semantic-crosscheck use ---
    {
        'id': 'url:https://www.postgresql.org/docs/18/sql-createtable.html',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '[`CREATE TABLE` / `WITHOUT OVERLAPS`](https://www.postgresql.org/docs/18/sql-createtable.html)'),
            ('docs/releases/v0.55.0.md', '**PostgreSQL 17/18 snapshot drift & temporal `WITHOUT OVERLAPS` diagnostics'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.55.0 adds version-gated PostgreSQL 18+ (>= 180000) '
            'pg_constraint.conperiod temporal WITHOUT OVERLAPS catalog diagnostics in doctor.py '
            '(returning 0 on PostgreSQL 17).'
        ),
    },
    # --- 8 existing semantic-crosscheck sources gaining v0.53.0..v0.55.0 rows ---
    {
        'id': 'github:liveontologies/elk-reasoner',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '**ELK** (liveontologies/elk-reasoner'),
            ('docs/releases/v0.53.0.md', '**ELK real CLI (`elk.py`, `reason --elk`).**'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.53.0 replaces the v0.48.0 stub wrapper with real ELK 0.6.0 '
            'CLI classification over generated OWL functional syntax, provisioned SHA-256-verified '
            'in CI integration tests.'
        ),
    },
    {
        'id': 'github:ontop/ontop',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '**Ontop** (ontop/ontop'),
            ('docs/releases/v0.53.0.md', '**Ontop real JDBC path (`ontop.py`, stage `ontop`).**'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.53.0 fixes four real Ontop 5.5.0 parser/exit-code behaviors '
            'and verifies live PostgreSQL JDBC membership queries (with pgjdbc 42.7.15) in CI.'
        ),
    },
    {
        'id': 'github:rdf-ext/shacl-engine',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '**shacl-engine** (rdf-ext/shacl-engine'),
            ('docs/releases/v0.53.0.md', '**shacl-engine shipped runner (`adapters/shacl-engine/`).**'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.53.0 ships adapters/shacl-engine/runner.mjs pinning '
            'shacl-engine 1.1.6 with npm ci --ignore-scripts and documents its Warning-only '
            'conforms=false divergence.'
        ),
    },
    {
        'id': 'github:w3c/data-shapes',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '`w3c/data-shapes` 체크아웃을 다이제스트 고정해'),
            ('THIRD_PARTY.md', '[W3C SHACL 1.2 test suite](https://github.com/w3c/data-shapes)'),
            ('docs/releases/v0.54.0.md', '**Official SHACL 1.2 suite lane (`shacl-corpus --shacl12-suite`).**'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.54.0 advances the w3c/data-shapes pin to 6c5ff04 and adds '
            'the official shacl12-test-suite/tests/core lane read in place without redistribution.'
        ),
    },
    {
        'id': 'url:https://jena.apache.org/',
        'role': 'reference',
        'cites': [
            ('docs/releases/v0.54.0.md', '**Jena 6.3.0 and the SERVICE guard.**'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.54.0 upgrades CI to Apache Jena 6.3.0 (SHA-512 verified) '
            'and blocks shapes graphs mentioning SPARQL SERVICE (sparql_service_blocked) before '
            'invoking Jena (CVE-2026-86155 SSRF mitigation).'
        ),
    },
    {
        'id': 'github:ontodev/robot',
        'role': 'reference',
        'cites': [
            ('docs/releases/v0.54.0.md', '**ROBOT extract and report (`robot:extract`, `robot:report`).**'),
            ('docs/releases/v0.55.0.md', '**ROBOT extract entailment preservation (`robot.extract_and_verify`'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.54.0 adds SLME extract (BOT|TOP|STAR) and OBO QC report '
            'checks, and v0.55.0 adds extract_and_verify (--verify-extract, robot:extract_entailments) '
            'verifying zero lost seed-signature entailments and zero spurious axioms against live ROBOT.'
        ),
    },
    {
        'id': 'url:https://bioq.bio/docs',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '**BioQ & AstroQ 오프라인 계약** ([BioQ Docs](https://bioq.bio/docs)'),
            ('docs/releases/v0.55.0.md', '**Offline BioQ & AstroQ epistemic/triage contracts (`epistemic_audit.py`'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.55.0 absorbs three non-redundant offline stdlib contracts '
            'with zero network calls: asymmetric verdict_transferability and evidence_basis_breakdown '
            '(own_basis vs via_basis) under opt-in report --epistemic-audit, plus '
            'disagreement.validate_stratum_labels unknown stratum-label refusal.'
        ),
    },
    {
        'id': 'url:https://astroq.ai3discovery.com/docs',
        'role': 'reference',
        'cites': [
            ('docs/references.md', '[AstroQ Docs](https://astroq.ai3discovery.com/docs))'),
            ('docs/releases/v0.55.0.md', '**Offline BioQ & AstroQ epistemic/triage contracts (`epistemic_audit.py`'),
        ],
        'note_append': (
            ' Semantic Crosscheck v0.55.0 absorbs two non-redundant offline stdlib contracts '
            'with zero network calls: fail-closed disagreement.clustered_null_guard for clustered or '
            'autocorrelated observations, and generational disagreement.revisit_diff wired into '
            'self-audit --revisit-before/--revisit-after (self_audit:revisit_diff).'
        ),
    },
]

NEW_SOURCES = [
    # --- v0.53.0 (1 new source) ---
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'Oxigraph / pyoxigraph',
        'url': 'https://github.com/oxigraph/oxigraph',
        'other_urls': ['https://pypi.org/project/pyoxigraph/'],
        'year': 2026,
        'aliases': ['Oxigraph', 'pyoxigraph', 'oxigraph/oxigraph', 'https://pypi.org/project/pyoxigraph/'],
        'tags': ['지식·온톨로지', '지식 그래프', '데이터 계약', '검증'],
        'cites': [
            ('docs/references.md', '**Oxigraph / pyoxigraph** (oxigraph/oxigraph'),
            ('docs/releases/v0.53.0.md', '**Oxigraph oracle and contracts graph digest'),
        ],
        'note': (
            'Embedded Rust SPARQL store and RDFC-1.0 canonicalizer (MIT OR Apache-2.0). '
            'Semantic Crosscheck v0.53.0 integrates optional pyoxigraph==0.5.14 in oxigraph_oracle.py '
            'for embedded SPARQL cross-checks, RDFC-1.0 contracts:graph_digest sealing, and '
            'v0.54.0 RDF 1.2 SHACL suite manifest parsing.'
        ),
    },
    # --- v0.54.0 (5 new sources) ---
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'SemOps Rust SHACL (pwin/SemopsSystem)',
        'url': 'https://github.com/pwin/SemopsSystem',
        'other_urls': ['https://pypi.org/project/shacl/'],
        'year': 2026,
        'aliases': ['SemOps SHACL', 'SemopsSystem', 'shacl 0.34.2', 'PyPI shacl', 'https://pypi.org/project/shacl/'],
        'tags': ['지식·온톨로지', 'SHACL', '지식 그래프', '평가·테스트'],
        'cites': [
            ('docs/references.md', '**SemOps Rust SHACL (`shacl` 0.34.2)**'),
            ('docs/releases/v0.54.0.md', '**SemOps oracle (`semops_shacl.py`).**'),
        ],
        'note': (
            'Rust SHACL 1.2 validation wheel published on PyPI as shacl (MIT OR Apache-2.0). '
            'Semantic Crosscheck v0.54.0 lazily imports optional shacl==0.34.2 in semops_shacl.py '
            'as the positive control for SHACL 1.2 Working Draft cases and the official Core suite lane.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'W3C SHACL 1.2 Core (Working Draft)',
        'url': 'https://www.w3.org/TR/shacl12-core/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['SHACL 1.2 Core', 'shacl12-core'],
        'tags': ['지식·온톨로지', 'SHACL', '표준', '형식'],
        'cites': [
            ('docs/references.md', '([SHACL 1.2 Core](https://www.w3.org/TR/shacl12-core/)'),
            ('docs/releases/v0.53.0.md', '**SHACL 1.2 draft corpus (`shacl-corpus --shacl12`,'),
        ],
        'note': (
            'W3C Data Shapes Working Group draft specification for SHACL 1.2 Core. '
            'Semantic Crosscheck v0.53.0 and v0.54.0 track per-engine support over draft cases '
            'and the official Core suite lane without claiming full draft semantics.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'W3C SHACL 1.2 Node Expressions (Working Draft)',
        'url': 'https://www.w3.org/TR/shacl12-node-expr/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['SHACL 1.2 Node Expressions', 'shacl12-node-expr'],
        'tags': ['지식·온톨로지', 'SHACL', '표준', '형식'],
        'cites': [
            ('docs/references.md', '[Node Expressions](https://www.w3.org/TR/shacl12-node-expr/)'),
        ],
        'note': (
            'W3C SHACL 1.2 Node Expressions Working Draft defining sh:values and path-based '
            'derived property expressions. Semantic Crosscheck v0.53.0 and v0.54.0 track '
            'derived_values support across SHACL engines in shacl12_corpus.py.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'W3C SHACL 1.2 Inference Rules (Working Draft)',
        'url': 'https://www.w3.org/TR/shacl12-inference-rules/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['SHACL 1.2 Inference Rules', 'shacl12-inference-rules'],
        'tags': ['지식·온톨로지', 'SHACL', '표준', '형식'],
        'cites': [
            ('docs/references.md', '[Inference Rules](https://www.w3.org/TR/shacl12-inference-rules/)'),
        ],
        'note': (
            'W3C SHACL 1.2 Inference Rules Working Draft specifying sh:rule and SPARQL rule '
            'evaluation. Semantic Crosscheck v0.53.0 and v0.54.0 record per-engine support on '
            'the sparql_rule draft probe in shacl12_corpus.py.'
        ),
    },
    {
        'kind': 'format',
        'role': 'reference',
        'title': 'W3C SHACL 1.2 SPARQL-Related Features (Working Draft)',
        'url': 'https://www.w3.org/TR/shacl12-sparql/',
        'other_urls': [],
        'year': 2026,
        'aliases': ['SHACL 1.2 SPARQL Extensions', 'SHACL 1.2 SPARQL-Related Features', 'shacl12-sparql'],
        'tags': ['지식·온톨로지', 'SHACL', '표준', '형식'],
        'cites': [
            ('docs/references.md', '[SPARQL Extensions](https://www.w3.org/TR/shacl12-sparql/))'),
        ],
        'note': (
            'W3C SHACL 1.2 SPARQL-Related Features Working Draft covering SPARQL-based '
            'constraints and targets referenced alongside the SHACL 1.2 test suite in '
            'Semantic Crosscheck v0.54.0.'
        ),
    },
    # --- v0.55.0 (12 new sources) ---
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'ValScope: Value-Semantics-Aware Metamorphic Testing for Detecting Logical Bugs in DBMSs',
        'url': 'https://www.usenix.org/conference/osdi26/presentation/lin-li',
        'other_urls': [],
        'year': 2026,
        'aliases': ['ValScope', 'OSDI 2026 ValScope'],
        'tags': ['SQL·데이터 검증', 'SQL', '평가·테스트', '검증'],
        'cites': [
            ('docs/references.md', "[OSDI '26](https://www.usenix.org/conference/osdi26/presentation/lin-li)"),
            ('docs/releases/v0.55.0.md', '**ValScope value-semantics SQL oracle (`valscope.py`'),
        ],
        'note': (
            'USENIX OSDI 2026 Best Paper introducing value-semantics-aware metamorphic SQL testing. '
            'Semantic Crosscheck v0.55.0 independently implements the pure-stdlib value-semantics '
            'oracle in valscope.py (tlp --oracle valscope) with exact Decimal/NULL arithmetic and '
            '3VL predicate lifting, copying zero external code.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'ValScope (linli1724647576/ValScope)',
        'url': 'https://github.com/linli1724647576/ValScope',
        'other_urls': [],
        'year': 2026,
        'aliases': ['linli1724647576/ValScope', 'ValScope repository'],
        'tags': ['SQL·데이터 검증', 'SQL', '평가·테스트'],
        'cites': [
            ('docs/references.md', '[ValScope](https://github.com/linli1724647576/ValScope)'),
        ],
        'note': (
            'Public Apache-2.0 reference artifact accompanying the ValScope OSDI 2026 paper. '
            'Semantic Crosscheck v0.55.0 cites it strictly for provenance of the value-semantics '
            'metamorphic oracle principle and copies or bundles zero upstream code.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'EPSC: Testing Database Management Systems via Equivalent Prepared Statement Construction',
        'url': 'https://doi.org/10.1145/3802053',
        'other_urls': [],
        'year': 2026,
        'aliases': ['EPSC', 'doi:10.1145/3802053'],
        'tags': ['SQL·데이터 검증', 'SQL', '데이터베이스', '평가·테스트'],
        'cites': [
            ('docs/references.md', '[doi:10.1145/3802053](https://doi.org/10.1145/3802053))'),
            ('docs/releases/v0.55.0.md', '**EPSC prepared-cache & Radar raw-metadata plan checks'),
        ],
        'note': (
            'ACM SIGMOD 2026 paper on testing DBMS prepared-statement plan caches via equivalent '
            'prepared-statement construction. Semantic Crosscheck v0.55.0 implements opt-in '
            'plan-compare --prepared-cache comparing force_generic_plan vs force_custom_plan over '
            'protocol-level prepared execution and EXPLAIN (GENERIC_PLAN, FORMAT JSON).'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Detecting Metadata-Related Logic Bugs in Database Systems via Raw Database Construction',
        'url': 'https://doi.org/10.14778/3659437.3659445',
        'other_urls': [],
        'year': 2024,
        'aliases': ['Radar', 'PVLDB 2024 Radar', 'doi:10.14778/3659437.3659445'],
        'tags': ['SQL·데이터 검증', 'SQL', '데이터베이스', '평가·테스트'],
        'cites': [
            ('docs/references.md', '[doi:10.14778/3659437.3659445](https://doi.org/10.14778/3659437.3659445))'),
            ('docs/releases/v0.55.0.md', '**EPSC prepared-cache & Radar raw-metadata plan checks'),
        ],
        'note': (
            'PVLDB 2024 paper (Radar) detecting optimizer metadata bugs by comparing queries against '
            'raw tables stripped of indexes and statistics. Semantic Crosscheck v0.55.0 implements '
            'opt-in plan-compare --raw-metadata in plan_compare.py using an unindexed, un-analyzed '
            'raw copy without copying upstream code.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Logos: Certified Order-Sensitive SQL Rewrites with Mechanized Semantics and LLM Guidance',
        'url': 'https://arxiv.org/abs/2608.15709',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Logos', 'arXiv:2608.15709'],
        'tags': ['SQL·데이터 검증', 'SQL', '검증'],
        'cites': [
            ('docs/references.md', '**Logos** ([arXiv:2608.15709](https://arxiv.org/abs/2608.15709))'),
            ('docs/releases/v0.55.0.md', '**Logos tie-sensitive ORDER BY/LIMIT guard'),
        ],
        'note': (
            'Order-sensitive SQL equivalence paper formalizing tie-sensitive ORDER BY/LIMIT semantics. '
            'Semantic Crosscheck v0.55.0 adapts the tie-sensitivity boundary check in '
            'population_scope.tie_sensitive_order_scope using pure stdlib without mechanized solvers.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'SHACL2FOL: An FOL Toolkit for SHACL Decision Problems',
        'url': 'https://arxiv.org/abs/2406.08018',
        'other_urls': [],
        'year': 2024,
        'aliases': ['SHACL2FOL', 'arXiv:2406.08018'],
        'tags': ['지식·온톨로지', 'SHACL', '검증'],
        'cites': [
            ('docs/references.md', '([arXiv:2406.08018](https://arxiv.org/abs/2406.08018),'),
            ('docs/releases/v0.55.0.md', '**Offline SHACL static preflight & update impact'),
        ],
        'note': (
            'Paper formulating static SHACL shape satisfiability and containment decision problems '
            'via first-order logic. Semantic Crosscheck v0.55.0 implements a zero-dependency '
            'offline numeric-bound and pair_form cycle preflight in shacl_preflight.py '
            '(self-audit --shacl-preflight) without requiring external theorem provers.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'paolo7/SHACL2FOL',
        'url': 'https://github.com/paolo7/SHACL2FOL',
        'other_urls': [],
        'year': 2024,
        'aliases': ['SHACL2FOL repository', 'paolo7/SHACL2FOL'],
        'tags': ['지식·온톨로지', 'SHACL', '검증'],
        'cites': [
            ('docs/references.md', '[SHACL2FOL](https://github.com/paolo7/SHACL2FOL)'),
        ],
        'note': (
            'Apache-2.0 toolkit accompanying arXiv:2406.08018. Semantic Crosscheck v0.55.0 '
            'references its satisfiability and subsumption framing while implementing its '
            'bounded numeric/pair preflight purely in Python stdlib.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'SHACL Validation under Graph Updates (Extended Paper)',
        'url': 'https://arxiv.org/abs/2508.00137',
        'other_urls': [],
        'year': 2025,
        'aliases': ['SHACL Validation under Graph Updates', 'arXiv:2508.00137'],
        'tags': ['지식·온톨로지', 'SHACL', '지식 그래프', '검증'],
        'cites': [
            ('docs/references.md', '[arXiv:2508.00137](https://arxiv.org/abs/2508.00137))'),
            ('docs/releases/v0.55.0.md', '**Offline SHACL static preflight & update impact'),
        ],
        'note': (
            'Paper analyzing incremental SHACL validation scoping under graph updates. '
            'Semantic Crosscheck v0.55.0 adapts the update-impact dependency principle in '
            'shacl_preflight.affected_shapes_for_update() to scope re-validation.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'Evee (de-tu-dresden-inf-lat/evee)',
        'url': 'https://github.com/de-tu-dresden-inf-lat/evee',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Evee', 'de-tu-dresden-inf-lat/evee'],
        'tags': ['지식·온톨로지', '온톨로지', '검증'],
        'cites': [
            ('docs/references.md', '**Evee** ([de-tu-dresden-inf-lat/evee](https://github.com/de-tu-dresden-inf-lat/evee)'),
        ],
        'note': (
            'MIT-licensed Description Logic explanation and conservativity verification toolkit. '
            'Semantic Crosscheck v0.55.0 adapts seed-signature entailment preservation verification '
            'in robot.extract_and_verify (robot --verify-extract, robot:extract_entailments) '
            'without bundling Java dependencies.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'rudof (rudof-project/rudof)',
        'url': 'https://github.com/rudof-project/rudof',
        'other_urls': [],
        'year': 2026,
        'aliases': ['rudof', 'rudof-project/rudof'],
        'tags': ['지식·온톨로지', 'SHACL', '지식 그래프', '평가·테스트'],
        'cites': [
            ('docs/references.md', '**rudof** ([rudof-project/rudof](https://github.com/rudof-project/rudof)'),
            ('docs/releases/v0.55.0.md', '**Optional `rudof` fifth SHACL oracle'),
        ],
        'note': (
            'Apache-2.0 OR MIT Rust Semantic Web validator supporting ShEx and SHACL. '
            'Semantic Crosscheck v0.55.0 integrates it as an optional fifth SHACL oracle in '
            'rudof_shacl.py (shacl-corpus --shacl12 --include-rudof, not_run when absent) '
            'to diversify Rust SHACL coverage beyond SemOps.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'PostgreSQL 18 Documentation — 9.28. System Administration Functions',
        'url': 'https://www.postgresql.org/docs/18/functions-admin.html',
        'other_urls': [],
        'year': 2025,
        'aliases': ['pg_export_snapshot', 'PostgreSQL 18 System Administration Functions'],
        'tags': ['PostgreSQL', 'SQL', '신뢰성', '문서'],
        'cites': [
            ('docs/references.md', '([`pg_export_snapshot` / 행정 함수](https://www.postgresql.org/docs/18/functions-admin.html)'),
        ],
        'note': (
            'PostgreSQL 18 official reference for pg_export_snapshot and transaction snapshot '
            'administration functions. Semantic Crosscheck v0.55.0 documents snapshot-sharing '
            'boundaries and adds read-only cross-stage snapshot watermark drift detection in '
            'runtime_provenance.py.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'PostgreSQL 18 Documentation — SET TRANSACTION',
        'url': 'https://www.postgresql.org/docs/18/sql-set-transaction.html',
        'other_urls': [],
        'year': 2025,
        'aliases': ['SET TRANSACTION SNAPSHOT', 'PostgreSQL 18 SET TRANSACTION'],
        'tags': ['PostgreSQL', 'SQL', '신뢰성', '문서'],
        'cites': [
            ('docs/references.md', '[`SET TRANSACTION SNAPSHOT`](https://www.postgresql.org/docs/18/sql-set-transaction.html)'),
        ],
        'note': (
            'PostgreSQL 18 official reference for SET TRANSACTION SNAPSHOT isolation across '
            'concurrent connections. Semantic Crosscheck v0.55.0 pairs this isolation boundary '
            'with lock-free snapshot watermark comparison across stages in runtime_provenance.py.'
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
                    fb = REPIN_FALLBACKS.get((source['id'], file, old_no))
                    if fb:
                        hits = [i for i, line in enumerate(cur, 1) if fb in line]
                if len(hits) != 1:
                    raise ValueError(f'{source["id"]}: {file}#L{old_no} matched {hits} lines')
                new_no = hits[0]
                if new_no == old_no:
                    unchanged += 1
                else:
                    moved += 1
                row['line'] = new_no
                if cur[new_no - 1] != old_text:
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
    parser.add_argument('--sxc-repo', type=Path, required=True)
    parser.add_argument('--sxc-commit', required=True)
    parser.add_argument('--public-ref', default=f'refs/tags/{TAG}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{40}', args.sxc_commit):
        parser.error('Expected full 40-char commit SHA')

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.sxc_repo), *parts]).decode('utf-8')

    resolved = git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip()
    if resolved != args.sxc_commit:
        parser.error(f'{args.public_ref} resolved to {resolved}, expected {args.sxc_commit}')
    prior = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{PRIOR_VERSION}^{{commit}}').strip()
    if prior != PRIOR_COMMIT:
        parser.error(f'{PRIOR_VERSION} resolved to {prior}, expected {PRIOR_COMMIT}')

    @cache
    def lines_at(commit: str, file: str) -> list[str]:
        return git('show', f'{commit}:{file}').lstrip('\ufeff').split('\n')

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, args.sxc_commit,
                     lambda f: lines_at(PRIOR_COMMIT, f), lambda f: lines_at(args.sxc_commit, f))
    if args.apply:
        sync_releases.publish(ROOT, registry, original)
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
