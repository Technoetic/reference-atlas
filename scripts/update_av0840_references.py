"""Reproduce the v0.83.0 to v0.84.0 Agentic Vault update from its two public tags.

Repins every existing agentic-vault citation from v0.83.0 to the published
v0.84.0 commit, and registers Andrew Sutherland's MIT independent Lean
verification protocol (math.mit.edu/~drew/openai-bsd/) and
meta-models/muse-inference (Apache-2.0) with exact line-pinned citations.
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
from reference_identity import canonical_key, repository, validate_catalog  # noqa: E402
from sync_releases import publish  # noqa: E402
from update_av0820_references import find_single_line, repin  # noqa: E402

PLUGIN = 'agentic-vault'
BEFORE = ('v0.83.0', '0f04fa3aa92ed5a81daf3720f8ad4aab998dd4f2')
AFTER = ('v0.84.0', 'cdea6f9c360784c89c5965b76d9485d911fa37fe')

ADDITIONS = [
    {
        'title': "Lean exports of OpenAI's proofs of weak BSD and related results",
        'url': 'https://math.mit.edu/~drew/openai-bsd/',
        'kind': 'article',
        'year': 2026,
        'role': 'reference',
        'aliases': ['Andrew Sutherland MIT OpenAI BSD verification', 'openai-bsd', 'explorer_tests.py', 'mutation_check.py'],
        'tags': ['검증', '평가·테스트', '재현성'],
        'citations': [
            ('docs/releases/v0.84.0.md',
             '[`math.mit.edu/~drew/openai-bsd/`](https://math.mit.edu/~drew/openai-bsd/)'),
            ('docs/verification/v0.84.0.md',
             '[`math.mit.edu/~drew/openai-bsd/`](https://math.mit.edu/~drew/openai-bsd/): `explorer_tests.py`, `mutation_check.py`, `check-vm.sh`'),
            ('skills/agentic-vault/scripts/vault_derived_audit.py',
             'SCHEMA = "agentic-vault/derived-view-audit/v1"'),
            ('scripts/evaluate_verifier_mutations.py',
             'SCHEMA = "agentic-vault/verifier-mutation-eval/v1"'),
        ],
        'note': (
            "Andrew Sutherland (MIT, 2026): independent formal-proof verification protocol "
            "(explorer_tests.py, mutation_check.py, check-vm.sh) treating derived explorers as "
            "untrusted reading aids audited across T1-T4 with explicit failures/exceptions/info "
            "buckets, verifier mutation-kill checks and offline git hardening. Agentic Vault "
            "v0.84.0 independently reimplements these patterns in pure Python stdlib as "
            "scripts/evaluate_verifier_mutations.py (16 planted verifier defects + always_pass "
            "negative control), skills/agentic-vault/scripts/vault_derived_audit.py (T1-T4 "
            "untrusted reading-aid cross-auditor with strict 0/1/2 exit codes), and "
            "GIT_NO_LAZY_FETCH=1 / GIT_TERMINAL_PROMPT=0 / GIT_CONFIG_* override stripping "
            "across release_rebuild.py, verify_contract_compat.py and build_antigravity_package.py; "
            "no external code is copied and no Lean or network calls are added."
        ),
    },
    {
        'title': 'meta-models/muse-inference',
        'url': 'https://github.com/meta-models/muse-inference',
        'kind': 'project',
        'year': 2026,
        'role': 'reference',
        'aliases': ['muse-inference', 'Meta Muse Inference'],
        'tags': ['검증', '보안·안전', '재현성'],
        'citations': [
            ('docs/releases/v0.84.0.md',
             '[`meta-models/muse-inference`](https://github.com/meta-models/muse-inference)(Apache-2.0)'),
            ('docs/verification/v0.84.0.md',
             '[`meta-models/muse-inference`](https://github.com/meta-models/muse-inference) (Apache-2.0:'),
            ('docs/integrity-interop.md',
             '`meta-models/muse-inference`.'),
            ('skills/agentic-vault/scripts/vault_install_state.py',
             'Inspired by cross-artifact recorded-source provenance binding in meta-models/muse-inference:'),
        ],
        'note': (
            'meta-models/muse-inference (Apache-2.0, 2026): standalone local inference engine '
            'featuring cross-artifact recorded-source consistency, pre-swap staging validation, '
            'read-only preflight/readback checks and scoped config diagnostics. Agentic Vault '
            'v0.84.0 independently reimplements these operational disciplines in pure Python stdlib '
            'as pre-swap staging tree readback in scripts/build_antigravity_package.py, opt-in '
            'two-way public release readback comparison in scripts/verify_release_offline.py '
            '(--readback-dir), opt-in cross-surface version provenance checks in '
            'vault_install_state.py status (--check-surface-consistency --plugin-root), and '
            'misplaced_key / cli_only_key diagnostics in vault_doctor.py; no model runtime, '
            'weights or external code is copied.'
        ),
    },
]


def prepare(registry: dict, lines_at) -> dict:
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != BEFORE:
        raise ValueError(f'Expected the published {BEFORE[0]} Agentic Vault snapshot, got {snap}')
    tag, sha = AFTER
    updated = lines_at(sha)
    counts = repin(PLUGIN, registry, sha, lines_at(BEFORE[1]), updated)
    keys = {key for source in registry['sources'] for key in source['keys']}
    added = []

    for spec in ADDITIONS:
        spec_keys = []
        for address in [spec['url'], *spec.get('other_urls', [])]:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'Invalid canonical identity: {address}')
            if ident['key'] not in spec_keys:
                spec_keys.append(ident['key'])
        key = spec_keys[0]
        if any(k in keys for k in spec_keys):
            raise ValueError(f'Duplicate canonical identity: {spec_keys}')
        evidence = [find_single_line(updated, sha, path, anchor, PLUGIN)
                    for path, anchor in spec['citations']]
        use = {'plugin': PLUGIN, 'role': spec['role'], 'evidence': evidence}
        public = {field: spec[field] for field in ('url', 'kind', 'title', 'aliases', 'note', 'tags', 'year')}
        registry['sources'].append({
            **public, 'id': key, 'keys': spec_keys,
            'uses': [use],
        })
        added.append(key)
        keys.update(spec_keys)

    snap.update(
        version=tag,
        commit=sha,
        url=f'https://github.com/Technoetic/{repository(PLUGIN)}/tree/{sha}',
    )
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return {'repinned': counts, 'added': added, 'audited': len(merged)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--av-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.av_repo), *parts]).decode('utf-8-sig')

    for tag, commit in (BEFORE, AFTER):
        resolved = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip()
        if resolved != commit:
            parser.error(f'Unexpected public release commit for {tag}: {resolved} != {commit}')

    @cache
    def lines(sha: str, path: str) -> list[str]:
        return git('show', f'{sha}:{path}').splitlines()

    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, lambda sha: lambda path: lines(sha, path))
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps({**report, 'applied': args.apply}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
