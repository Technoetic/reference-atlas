"""Reproduce the Node PG Defense v0.27.0 to v0.30.0 public evidence update."""

import argparse
from functools import cache
import json
from pathlib import Path
import subprocess

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from sync_releases import publish
from update_npd0250_references import find_single_line, repin

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'node-pg-defense'
BEFORE = ('v0.27.0', '9a9826c72fe29bef9d21c40db973c98dd20ab013')
AFTER = ('v0.30.0', '7bbb17b50ec08d6c8cf1fda53f72e74cd0b3c77a')
REFS = 'docs/references.md'
FILES = 'docs/evidence-file-verification.md'
COMPARE = 'docs/report-comparison.md'

# Pinned evidence for sources already in the Atlas, including the v0.28 and
# v0.29 releases between the two snapshots.
EXISTING = {
    'github:astra-project/astra-spec': (COMPARE, '[ASTRA]',
        'Node PG Defense v0.28.0 links claims to artifacts in comparison reports.'),
    'url:https://www.anthropic.com/research/progress-on-flashprove': (COMPARE, '[FlashProve]',
        'Node PG Defense v0.28.0 separates an execution check from a judgment about its effect.'),
    'arxiv:2612.17605': (COMPARE, '[Physics First Exam]',
        'Node PG Defense v0.28.0 uses independent result checks to design synthetic controls.'),
    'url:https://math.mit.edu/~drew/openai-bsd': (FILES, '[MIT Lean',
        'Node PG Defense v0.29.0 separates reviewer-supplied expectations from submitted files.'),
    'url:https://csrc.nist.gov/publications/detail/fips/204/final': (REFS, '| 서명과 발행 키 |',
        'Node PG Defense v0.30.0 verifies ML-DSA-65 signatures over typed evidence envelopes.'),
    'url:https://www.rfc-editor.org/info/rfc9881': (REFS, '| 서명과 발행 키 |',
        'Node PG Defense v0.30.0 pins the complete DER SubjectPublicKeyInfo before receipt verification.'),
    'url:https://knvd.krcert.or.kr/info/cve': (REFS, '| 공개키 입력 방식 |',
        'Node PG Defense v0.30.0 references KNVD for public key input restrictions.'),
    'url:https://nodejs.org/en/blog/vulnerability/december-2026-security-releases':
        (REFS, '| 공개키 입력 방식 |', 'Node PG Defense v0.30.0 requires a patched native provider.'),
}

# Canonical aliases include the moved DSSE repository (GitHub ID 291965740).
ALIASES = {
    'url:https://csrc.nist.gov/publications/detail/fips/204/final': ['https://csrc.nist.gov/pubs/fips/204/final'],
    "url:https://nodejs.org/api/crypto.html": ["https://nodejs.org/docs/latest-v24.x/api/crypto.html"],
    "github:dsse-lf/dsse": ["https://github.com/secure-systems-lab/dsse"],
    "url:https://pages.nist.gov/800-63-4/sp800-63b.html": ["https://csrc.nist.gov/pubs/sp/800/63/b/4/final","https://doi.org/10.6028/NIST.SP.800-63B-4"],
    "url:https://theupdateframework.github.io/papers/survivable-key-compromise-ccs2010.pdf": ["https://doi.org/10.1145/1866307.1866315"],
}

# URL, kind, year, title, use, alias, unambiguous citation anchor, themes.
SOURCES = [
    ("https://nodejs.org/api/crypto.html", "article", None,
     "Node.js Crypto — ML-DSA keys and signatures",
     "Earlier controls cite the native key-export and crypto interfaces. In v0.30.0 the reviewer verifies the DSSE pre-authentication bytes using a DER public key and Node’s built-in ML-DSA-65 provider.",
     "Node.js Crypto", "[Node.js Crypto]", ["검증","보안·안전","공급망"]),
    ("https://github.com/dsse-lf/dsse", "project", None,
     "Dead Simple Signing Envelope (DSSE)",
     "The signed evidence envelope binds a media type and byte length to a payload using DSSE v1 pre-authentication encoding.",
     "DSSE", "[DSSE v1]", ["검증","보안·안전","공급망"]),
    ("https://github.com/secure-systems-lab/go-securesystemslib", "project", None,
     "secure-systems-lab/go-securesystemslib",
     "The Go DSSE envelope implementation was consulted for length framing. Node PG Defense uses its own narrow single-signer profile.",
     "go-securesystemslib", "[go-securesystemslib]", ["검증","보안·안전","공급망"]),
    ("https://github.com/sigstore/sigstore-js", "project", None,
     "Sigstore JS",
     "The JavaScript verifier illustrates the difference between a digest of the payload and the framed bytes used for verification. This integration does not use a transparency service.",
     "sigstore-js", "[Sigstore JS]", ["검증","보안·안전","공급망"]),
    ("https://www.usenix.org/conference/usenixsecurity19/presentation/torres-arias", "paper", 2019,
     "in-toto: Providing farm-to-table guarantees for bits and bytes",
     "The verifier compares separately trusted artifact subjects with the exact submitted claims and run context.",
     "in-toto (USENIX Security 2019)", "[in-toto 논문]", ["검증","보안·안전","공급망"]),
    ("https://github.com/in-toto/attestation", "project", None,
     "in-toto Attestation Framework — Statement v1",
     "The statement subject and digest informed the evidence format. The plugin accepts its own schema and does not validate arbitrary in-toto statements.",
     "in-toto Statement v1", "[Statement v1]", ["검증","보안·안전","공급망"]),
    ("https://pages.nist.gov/800-63-4/sp800-63b.html#replay", "format", 2025,
     "NIST SP 800-63B-4 — Replay Resistance",
     "The verifier issues a fresh challenge. An issuer signs the challenge and policy digest and a reviewer consumes the challenge once. This is an application of the principle to evidence submissions.",
     "NIST SP 800-63B-4", "[NIST SP 800-63B-4", ["검증","보안·안전","키 관리"]),
    ("https://theupdateframework.github.io/papers/survivable-key-compromise-ccs2010.pdf", "paper", 2010,
     "Survivable Key Compromise in Software Update Systems",
     "The distinction between enrolling a replacement and retiring a prior issuer informed the local key history. The reviewer controls a single issuer at a time.",
     "TUF paper (CCS 2010)", "[Survivable Key Compromise", ["검증","보안·안전","키 관리"]),
    ("https://theupdateframework.io/docs/security/", "article", None,
     "The Update Framework — Security properties of TUF repositories",
     "The threat model informed expiry and revocation handling. A local reviewer ledger cannot detect a maliciously restored backup and does not implement TUF metadata.",
     "TUF security model", "[The Update Framework 보안 모델]", ["검증","보안·안전","키 관리"]),
    ("https://nodejs.org/api/sqlite.html", "article", None,
     "Node.js SQLite — DatabaseSync",
     "The built-in synchronous interface stores requests, issuer state and approval history in one reviewer-controlled local file.",
     "node:sqlite", "[Node.js SQLite]", ["검증","데이터베이스","동시성"]),
    ("https://www.sqlite.org/lang_transaction.html", "article", None,
     "SQLite — Transactions",
     "The single-use check repeats under BEGIN IMMEDIATE after signature and file verification. Successful admission requires exactly one updated row.",
     "SQLite transaction control", "[SQLite 트랜잭션]", ["검증","데이터베이스","동시성"]),
    ("https://www.sqlite.org/atomiccommit.html", "article", None,
     "Atomic Commit in SQLite",
     "The approval command reports success after the transaction commits. The status command recovers a prior result after a lost response.",
     "SQLite atomic commit", "[원자적 커밋]", ["검증","데이터베이스","동시성"]),
    ("https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/nikitin", "paper", 2017,
     "CHAINIAC: Proactive Software-Update Transparency via Collectively Signed Skipchains and Verified Builds",
     "Background comparison only. A single-host admission ledger does not establish collective signing, public transparency or independent builds.",
     "CHAINIAC (USENIX Security 2017)", "[CHAINIAC]", ["검증","재현성","공급망"]),
]
BACKGROUND = {
    'url:https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/nikitin',
    'url:https://www.anthropic.com/research/progress-on-flashprove',
}
ALSO_FILES = {
    'url:https://csrc.nist.gov/publications/detail/fips/204/final': '[FIPS 204]',
    'url:https://www.rfc-editor.org/info/rfc9881': '[RFC 9881]',
    'github:dsse-lf/dsse': '[DSSE 프로토콜]',
    'github:in-toto/attestation': '[in-toto의 대상 지문]',
}


def prepare(registry, lines_at):
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != BEFORE:
        raise ValueError('Expected Node PG Defense v0.27.0')
    version, commit = AFTER
    lines = lines_at(commit)
    moved = repin(PLUGIN, registry, commit, lines_at(BEFORE[1]), lines)
    sources = {s['id']: s for s in registry['sources']}
    used = {key for source in sources.values() for key in source['keys']}
    added, appended = [], 0

    def cite(source, file, needle, role):
        nonlocal appended
        sid = source['id']
        for url in ALIASES.get(sid, []):
            key = canonical_key(url)['key']
            if key in source['keys']:
                continue
            if key in used:
                raise ValueError('Alias belongs to another source: ' + key)
            used.add(key)
            source['keys'].append(key)
        usage = next((u for u in source['uses'] if u['plugin'] == PLUGIN), None)
        if usage is None:
            usage = dict(plugin=PLUGIN, role=role, evidence=[])
            source['uses'].append(usage)
        anchors = [(file, needle)]
        if sid == 'url:https://nodejs.org/api/crypto.html':
            anchors.extend([(REFS, '[Node.js crypto — KeyObject export]'), (REFS, '[Node.js Crypto API]')])
        if sid in ALSO_FILES:
            anchors.append((FILES, ALSO_FILES[sid]))
        for name, text in anchors:
            row = find_single_line(lines, commit, name, text, PLUGIN)
            # Keep the relevant link in view for long, multi-source table rows.
            if text not in row['excerpt']:
                line = ' '.join(lines(name)[row['line'] - 1].split())
                tail = line[line.index(text):]
                row['excerpt'] = '…' + (tail if len(tail) <= 219 else tail[:218].rstrip() + '…')
            if any((r['file'], r['line']) == (name, row['line']) for r in usage['evidence']):
                raise ValueError('Duplicate citation for ' + sid)
            usage['evidence'].append(row)
            appended += 1

    for sid, (file, needle, note) in EXISTING.items():
        source = sources[sid]
        source['note'] = source['note'].rstrip() + ' ' + note
        cite(source, file, needle, 'background' if sid in BACKGROUND else 'reference')
    for url, kind, year, title, note, alias, needle, tags in SOURCES:
        sid = canonical_key(url)['key']
        if sid in used or sid in sources:
            raise ValueError('Source already registered: ' + sid)
        used.add(sid)
        source = dict(id=sid, kind=kind, title=title, url=url, year=year, tags=tags, keys=[sid],
                      aliases=[alias], note=note, uses=[])
        cite(source, REFS, needle, 'background' if sid in BACKGROUND else 'reference')
        added.append(sid)
        registry['sources'].append(source)
    snap.update(version=version, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(repinned=moved, existing=len(EXISTING), added=added, citations=appended)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--npd-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.npd_repo), *parts]).decode('utf-8-sig')

    for tag, sha in (BEFORE, AFTER):
        if git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip() != sha:
            parser.error(f'Unexpected release commit for {tag}')

    @cache
    def lines(sha, filename):
        return git('show', f'{sha}:{filename}').splitlines()

    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, lambda sha: lambda filename: lines(sha, filename))
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps({**report, 'applied': args.apply}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
