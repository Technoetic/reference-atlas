"""Pin node-pg-defense v0.25.0 in Reference Atlas.

Repins every existing node-pg-defense citation from v0.24.0 to the published
v0.25.0 commit, appends the v0.25.0 evidence rows to the BioQ and AstroQ
sources (adding the astroq.us freshness URL key), and registers the newly
cited primary sources from docs/references.md: the MCP read-only protection
study, CT-KAT, the combined blinding/fault paper, noble-post-quantum 0.8.0,
the ACVP reproducibility paper and artifact, the four PostgreSQL 18.6/18.7
CVEs and the 18.6/18.7 release announcements. Writes atomically via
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
from reference_identity import canonical_key, repository, validate_catalog  # noqa: E402
import sync_releases  # noqa: E402

REGISTRY = Path('data/registry.source.json')

UPDATES = {
    'node-pg-defense': {
        'repo': 'node-pg-defense',
        'prior_version': 'v0.24.0',
        'prior_commit': 'a9bdc74f40838250956d362ebade17007d2452b5',
        'tag': 'v0.25.0',
    },
}

EXISTING_UPDATES = {
    'node-pg-defense': [
        {
            'id': 'url:https://bioq.bio/docs',
            'role': 'reference',
            'cites': [('docs/references.md', '`/pathway`·`/ot_target`')],
            'note_append': (
                ' Node PG Defense v0.25.0 absorbs only output formats from the BioQ API '
                'documentation (/pathway, /ot_target, /gdsc, /tox_measured, /eggnog, /hprc) '
                'into four new offline report contracts (specificFirstPathway, '
                'unitConsensusEnvelope, driverCoverageCluster, freshnessRevisitLadder) in '
                'lib/contracts.cjs and scripts/pg-defense.cjs with zero runtime calls.'
            ),
        },
        {
            'id': 'url:https://astroq.ai3discovery.com/docs',
            'role': 'reference',
            'cites': [('docs/references.md', 'astroq.us/api/v1/freshness')],
            'add_keys': ['url:https://astroq.us/api/v1/freshness'],
            'add_aliases': ['https://astroq.us/api/v1/freshness'],
            'note_append': (
                ' Node PG Defense v0.25.0 absorbs only output formats from the AstroQ API '
                'documentation (/freshness, /revisit/ladder at astroq.us) into the same four '
                'new offline report contracts (specificFirstPathway, unitConsensusEnvelope, '
                'driverCoverageCluster, freshnessRevisitLadder) in lib/contracts.cjs and '
                'scripts/pg-defense.cjs with zero runtime calls.'
            ),
        },
    ],
}

NEW_SOURCES = {
    'node-pg-defense': [
        {
            'kind': 'paper',
            'title': 'Read-Only Protection in MCP Database Servers: Classifier Blind Spots and Defense-in-Depth (v1.3)',
            'url': 'https://doi.org/10.5281/zenodo.23927631',
            'other_urls': ['https://doi.org/10.5281/zenodo.23963055'],
            'year': 2026,
            'aliases': [
                'Read-Only Protection in MCP Database Servers',
                'MCP read-only protection',
                'sqlguard-bench',
                'Zenodo 23927631',
            ],
            'tags': ['보안', 'SQL', '에이전트'],
            'cites': [('docs/references.md', '10.5281/zenodo.23927631')],
            'note': (
                'Read-only protection study by Chen, Shiqiang (v1.3, 2026-11-04, CC BY 4.0; '
                'concept DOI 10.5281/zenodo.23927631, latest version 10.5281/zenodo.23963055) '
                'defining a three-layer model for MCP database servers (L1 statement '
                'classification, L2 role-based authorization, L3 execution-level read-only '
                'enforcement) and documenting classifier blind spots such as SELECT ... INTO, '
                'CREATE TABLE AS SELECT, REFRESH MATERIALIZED VIEW, quoted/schema-qualified/'
                'Unicode-escaped pg_read_file calls and bypasses, with a 38-payload '
                'sqlguard-bench corpus. Node PG Defense v0.25.0 (controls 09 and 31, '
                'lib/sql-scan.cjs, lib/js-scan.cjs, lib/config-scan.cjs) classifies '
                'write-capable SELECT/WITH statements as writes, normalizes identifiers and '
                'enforces a default-deny read-only pg_catalog function allowlist, and adapts '
                'the sqlguard-bench vectors as regression fixtures in '
                'test/fixtures/sqlguard-bench with CC BY 4.0 attribution; no code is copied '
                'and no runtime calls are made.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'CT-KAT: A Multilayer Analysis Platform for Automated Screening of Constant-Time Risks in PQC C Implementations',
            'url': 'https://eprint.iacr.org/2026/1418',
            'year': 2026,
            'aliases': ['ePrint 2026/1418', 'CT-KAT'],
            'tags': ['보안', 'PQC', '검증'],
            'cites': [('docs/references.md', 'eprint.iacr.org/2026/1418')],
            'note': (
                'IACR ePrint 2026/1418 by Lee, Kim, Jeong and Seo (Hansung University, '
                '2026-07-16, CC0) presenting CT-KAT, a configurable multilayer screening '
                'platform for constant-time risks in PQC C implementations that aggregates '
                'structural, ct-matrix, asm-scan and dudect results into a nine-class '
                'taxonomy and applies default-deny because a PASS result is not proof of '
                'constant-time behavior. Node PG Defense v0.25.0 (control 73, '
                'lib/pqc-scan.cjs, lib/contracts.cjs) adopts the nine grades (robust, '
                'accepted-variable-time, varlat-secret-risk, build-sensitive, needs-analysis, '
                'unavailable, inconclusive, tool-error, static-only), reports missing or bare '
                'dudect/ct-verif markers as needs-analysis, accepts only robust as measured '
                'pass, and marks grade changes across Node versions and --jitless/--no-opt as '
                'build-sensitive.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'Combined blinding Side-Channel and Fault countermeasures for Lattice-Based schemes',
            'url': 'https://eprint.iacr.org/2025/181',
            'year': 2025,
            'aliases': ['ePrint 2025/181', 'Combined blinding side-channel and fault countermeasures'],
            'tags': ['보안', 'PQC'],
            'cites': [('docs/references.md', 'eprint.iacr.org/2025/181')],
            'note': (
                'IACR ePrint 2025/181 by Taha, Cam, Duparc, Pelletier and Villegas '
                '(2025-02-07, last revised 2026-09-17, CC BY) combining NTT blinding and CRT '
                'blinding with a streamlined fault-detection mechanism for lattice-based '
                'schemes, demonstrated on Kyber/ML-KEM. Node PG Defense v0.25.0 (controls 41 '
                'and 67, lib/pqc-scan.cjs, lib/contracts.cjs, scripts/verify-pqc.cjs) records '
                'ntt-blinding, crt-blinding and fault-detection as three CBOM '
                'countermeasures, reports non-native KEM paths without evidence as '
                'needs-analysis by default, and limits verify-pqc --runtime to functional '
                'blinding/fault regression without claiming a side-channel verdict.'
            ),
        },
        {
            'kind': 'project',
            'title': 'noble-post-quantum 0.8.0 (paulmillr/noble-post-quantum)',
            'url': 'https://github.com/paulmillr/noble-post-quantum',
            'other_urls': ['https://github.com/paulmillr/noble-post-quantum/releases/tag/0.8.0'],
            'year': 2026,
            'aliases': [
                'noble-post-quantum',
                'paulmillr/noble-post-quantum',
                '@noble/post-quantum',
                'noble-post-quantum 0.8.0',
            ],
            'tags': ['보안', 'PQC', '검증'],
            'cites': [('docs/references.md', 'paulmillr/noble-post-quantum/releases/tag/0.8.0')],
            'note': (
                'paulmillr/noble-post-quantum 0.8.0 (2026-12-08, GPG-signed transparent '
                'release) is a pure-JavaScript post-quantum library whose 0.8.0 release fixes '
                'an XOF blockLen: 0 rejection-sampler infinite loop, ML-KEM prepared-key use '
                'after clean(), ML-DSA verify() signature ownership copy, hybrid keygen seed '
                'aliasing and Falcon NTRU equation verification; its only audit is a 0.6.1 '
                'self-audit, no independent audit exists, and its README disclaims '
                'constant-time execution for pure JS (JIT/GC/bigint). Node PG Defense v0.25.0 '
                '(control 30, lib/advisories.cjs) adds an NPM_RULES review signal for '
                '@noble/post-quantum versions below 0.8.0 outside the reviewed baseline, never '
                'as constant-time evidence; the ACVP reproducibility study '
                '(arXiv:2608.13784 / Zenodo 21910571) is correctness evidence only.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'A Reproducibility Protocol for Cross-Implementation Evaluation of Post-Quantum ACVP Test Vectors',
            'url': 'https://arxiv.org/abs/2608.13784',
            'year': 2026,
            'aliases': ['arXiv:2608.13784', 'ACVP reproducibility protocol', 'Post-Quantum ACVP Test Vectors'],
            'tags': ['보안', 'PQC', '평가·테스트'],
            'cites': [('docs/references.md', 'arXiv:2608.13784')],
            'note': (
                'arXiv:2608.13784 by Christopher M. Frost (HEOSSI, 2026-08-13) defining a '
                'frozen, product-neutral reproducibility protocol comparing '
                '@noble/post-quantum 0.7.0, liboqs 0.16.0 and Go 1.26.4 ML-KEM '
                'implementations against a pinned NIST ACVP corpus (2,160 base records) and '
                'separating bytes, validation verdicts, unsupported operations and adapter '
                'errors. Node PG Defense v0.25.0 (controls 30 and 73) cites it as a '
                'reproducibility study for noble-post-quantum 0.8.0 that is correctness '
                'evidence only and is rejected as not_constant_time_evidence, never a '
                'side-channel or constant-time proof; no code is copied.'
            ),
        },
        {
            'kind': 'paper',
            'title': 'A Reproducibility Protocol for Cross-Implementation Evaluation of Post-Quantum ACVP Test Vectors — research artifact v0.2.0',
            'url': 'https://doi.org/10.5281/zenodo.21910571',
            'year': 2026,
            'aliases': ['Zenodo 21910571', 'ACVP reproducibility artifact'],
            'tags': ['PQC', '평가·테스트', '검증'],
            'cites': [('docs/references.md', '10.5281/zenodo.21910571')],
            'note': (
                'Zenodo software artifact v0.2.0 (2026-08-13, MIT) accompanying '
                'arXiv:2608.13784: public-source pins, adapters, normalized records, controls, '
                'manifests and author-run results for the cross-implementation ML-KEM ACVP '
                'reproducibility protocol. Node PG Defense v0.25.0 (controls 30 and 73) cites '
                'it alongside arXiv:2608.13784 as correctness reproducers for '
                'noble-post-quantum 0.8.0, not an audit and not constant-time evidence; no '
                'runtime calls are made.'
            ),
        },
        {
            'kind': 'article',
            'title': 'PostgreSQL Security Information — CVE-2026-14666 (row security caching disregards role modifications)',
            'url': 'https://www.postgresql.org/support/security/CVE-2026-14666/',
            'year': 2026,
            'aliases': ['CVE-2026-14666', 'PostgreSQL CVE-2026-14666'],
            'tags': ['SQL', '보안·안전', '신뢰성'],
            'cites': [('docs/references.md', 'CVE-2026-14666')],
            'note': (
                'PostgreSQL security advisory CVE-2026-14666 (CVSS 4.2): row security policy '
                'caching disregards changes to role membership, role attributes and database '
                'ownership via plan reuse, fixed in 18.6, 17.11, 16.15, 15.19 and 14.24 '
                '(2026-08-13). Node PG Defense v0.25.0 (controls 19 and 30, lib/js-scan.cjs, '
                'lib/sql-scan.cjs) flags dynamic SET ROLE plus pool release paths without '
                'RESET ROLE, adds an application-side equivalent check and names the fix in '
                'the control 30 container message; the PostgreSQL minor floor '
                '18.7/17.12/16.16/15.20 already covers it.'
            ),
        },
        {
            'kind': 'article',
            'title': 'PostgreSQL 18.6, 17.11, 16.15, 15.19, 14.24 and 19 Beta 3 Released! (2026-08-13)',
            'url': 'https://www.postgresql.org/about/news/postgresql-186-1711-1615-1519-1424-and-19-beta-3-released-3365/',
            'year': 2026,
            'aliases': ['PostgreSQL 18.6 release', 'PostgreSQL 18.6/17.11/16.15/15.19/14.24 release'],
            'tags': ['SQL', '보안·안전', '신뢰성'],
            'cites': [('docs/references.md', 'postgresql-186-1711')],
            'note': (
                'PostgreSQL Global Development Group release announcement for 18.6, 17.11, '
                '16.15, 15.19, 14.24 and 19 Beta 3 (2026-08-13) fixing 28 security '
                'vulnerabilities including CVE-2026-14666 and noting the PostgreSQL 14 '
                'end-of-life date. Node PG Defense v0.25.0 (controls 19 and 30) cites the '
                'release as the fixed-version source for CVE-2026-14666.'
            ),
        },
        {
            'kind': 'article',
            'title': 'PostgreSQL Security Information — CVE-2026-116311 (DROP OWNED removes restrictive row security policies from non-owned tables)',
            'url': 'https://www.postgresql.org/support/security/CVE-2026-116311/',
            'year': 2026,
            'aliases': ['CVE-2026-116311', 'PostgreSQL CVE-2026-116311'],
            'tags': ['SQL', '보안·안전', '신뢰성'],
            'cites': [('docs/references.md', 'CVE-2026-116311')],
            'note': (
                'PostgreSQL security advisory CVE-2026-116311 (CVSS 5.4): DROP OWNED can '
                'remove restrictive row-level security policies from non-owned tables, fixed '
                'in 18.7, 17.12, 16.16, 15.20 and 14.25 (2026-11-12). Node PG Defense v0.25.0 '
                '(controls 19 and 30, lib/js-scan.cjs, lib/sql-scan.cjs) reports DROP OWNED '
                'BY and REASSIGN OWNED BY and recommends explicit object removal and ALTER '
                'POLICY management.'
            ),
        },
        {
            'kind': 'article',
            'title': 'PostgreSQL Security Information — CVE-2026-16237 (INSERT ... ON CONFLICT bypasses auto-updatable view WHERE)',
            'url': 'https://www.postgresql.org/support/security/CVE-2026-16237/',
            'year': 2026,
            'aliases': ['CVE-2026-16237', 'PostgreSQL CVE-2026-16237'],
            'tags': ['SQL', '보안·안전', '신뢰성'],
            'cites': [('docs/references.md', 'CVE-2026-16237')],
            'note': (
                'PostgreSQL security advisory CVE-2026-16237 (CVSS 5.4): INSERT ... ON '
                'CONFLICT on auto-updatable views can read or modify rows despite the view '
                'WHERE condition, fixed in 18.7, 17.12, 16.16, 15.20 and 14.25 (2026-11-12). '
                'Node PG Defense v0.25.0 (controls 19 and 30, lib/sql-scan.cjs) compares '
                'INSERT ... ON CONFLICT targets against CREATE VIEW definitions and reports '
                'view targets as findings alongside CVE-2026-120154.'
            ),
        },
        {
            'kind': 'article',
            'title': 'PostgreSQL Security Information — CVE-2026-116330 (pg_dump tar restore.sql psql command injection)',
            'url': 'https://www.postgresql.org/support/security/CVE-2026-116330/',
            'year': 2026,
            'aliases': ['CVE-2026-116330', 'PostgreSQL CVE-2026-116330'],
            'tags': ['SQL', '보안·안전', '신뢰성'],
            'cites': [('docs/references.md', 'CVE-2026-116330')],
            'note': (
                'PostgreSQL security advisory CVE-2026-116330 (CVSS 8.8): pg_dump tar-format '
                'restore.sql fails to block psql command injection through a predictable '
                'restriction key, a gap in the CVE-2025-8714 fix, fixed in 18.7, 17.12, '
                '16.16, 15.20 and 14.25 (2026-11-12). Node PG Defense v0.25.0 (controls 30 '
                'and 38, lib/js-scan.cjs, lib/sql-scan.cjs) detects short or predictable '
                '\\restrict keys, psql -f restore.sql execution paths and committed '
                'restore.sql files, and recommends pg_restore --clean --if-exists direct '
                'restore.'
            ),
        },
        {
            'kind': 'article',
            'title': 'PostgreSQL 18.7, 17.12, 16.16, 15.20, 14.25, and 19 RC 2 Released! (2026-11-12)',
            'url': 'https://www.postgresql.org/about/news/postgresql-187-1712-1616-1520-1425-and-19-rc-2-released-3442/',
            'year': 2026,
            'aliases': ['PostgreSQL 18.7 release', 'PostgreSQL 18.7/17.12/16.16/15.20/14.25 release'],
            'tags': ['SQL', '보안·안전', '신뢰성'],
            'cites': [
                ('docs/references.md', '18.7/17.12/16.16/15.20/14.25 릴리스'),
                ('docs/references.md', 'PostgreSQL 18.7, 17.12, 16.16, 15.20, 14.25, and 19 RC 2 Released!'),
            ],
            'note': (
                'PostgreSQL Global Development Group release announcement for 18.7, 17.12, '
                '16.16, 15.20, 14.25 and 19 RC 2 (2026-11-12) fixing 52 security '
                'vulnerabilities including CVE-2026-116311, CVE-2026-16237 and '
                'CVE-2026-116330, and marking PostgreSQL 14 end-of-life. Node PG Defense '
                'v0.25.0 (controls 30 and 38) cites the release as the fixed-version source '
                'for the three CVEs.'
            ),
        },
    ],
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
    line = lines[no - 1]
    return dict(
        file=file,
        line=no,
        url=f'https://github.com/Technoetic/{repository(plugin)}/blob/{commit}/{file}#L{no}',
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
                if ' '.join(cur[new_no - 1].split()) != ' '.join(old_text.split()):
                    row['excerpt'] = excerpt(cur[new_no - 1], max(220, len(row['excerpt'])))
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


def functools_partial(fn, *args):
    def call(file):
        return fn(*args, file)
    return call


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--npd-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    repos = {'node-pg-defense': args.npd_repo}

    def git(repo: Path, *parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(repo), *parts]).decode('utf-8')

    commits = {}
    for plugin, spec in UPDATES.items():
        expected_repo = repos[plugin]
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


if __name__ == '__main__':
    main()
