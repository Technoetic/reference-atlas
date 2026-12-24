"""Reproduce the v0.84.0 to v0.85.0 Agentic Vault update from its two public tags.

Repins every existing agentic-vault citation from v0.84.0 to the published
v0.85.0 commit (covering the v0.84.1 patch and v0.85.0 release), registers
Anthropic's Contextual Retrieval article first cited in v0.84.1, and adds
agentic-vault evidence to the already-registered bsafdi/axionMultiPhysics
project cited in v0.85.0. Writes atomically via sync_releases.publish.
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
BEFORE = ('v0.84.0', 'cdea6f9c360784c89c5965b76d9485d911fa37fe')
AFTER = ('v0.85.0', '2b60dcd095863eca3fa042d74f87b17ebee97dbd')

SHARED_EXPECTED_PRIOR = {
    'github:bsafdi/axionmultiphysics': ['epcis', 'semantic-crosscheck'],
}

ADDITIONS = [
    {
        'title': 'Contextual Retrieval',
        'url': 'https://www.anthropic.com/research/contextual-retrieval',
        'kind': 'article',
        'year': 2024,
        'role': 'reference',
        'aliases': ['Anthropic Contextual Retrieval'],
        'tags': ['메모리·검색', '에이전트'],
        'citations': [
            ('docs/releases/v0.84.1.md',
             '[Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval)'),
            ('docs/verification/v0.84.1.md',
             '[Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval)'),
        ],
        'note': (
            'Anthropic (2024): Contextual Retrieval prepends chunk-level context before indexing '
            'so retrieved passages retain enclosing document semantics. Agentic Vault v0.84.1 '
            'borrows only the local heading-context idea for cited-line selection in '
            'skills/agentic-vault/scripts/vault_query_expansion.py (rank_expanded counts query '
            'terms in enclosing Markdown section headings without adding headings to snippets or '
            'changing note scores); no model calls, embeddings or external code are used.'
        ),
    },
    {
        'url': 'https://github.com/bsafdi/axionMultiPhysics',
        'kind': 'project',
        'role': 'reference',
        'aliases': ['bsafdi/axionMultiPhysics'],
        'tags': ['검증', '평가·테스트', '재현성'],
        'citations': [
            ('docs/releases/v0.85.0.md',
             '[`bsafdi/axionMultiPhysics`](https://github.com/bsafdi/axionMultiPhysics)(BSD-3-Clause)'),
            ('docs/verification/v0.85.0.md',
             '[`bsafdi/axionMultiPhysics`](https://github.com/bsafdi/axionMultiPhysics) (BSD-3-Clause:'),
            ('skills/agentic-vault/scripts/vault_doctor.py',
             'bsafdi/axionMultiPhysics (BSD-3-Clause), reimplemented independently.'),
            ('scripts/verify_doc_code_parity.py',
             '``bsafdi/axionMultiPhysics`` (``scripts/docs/check_readme.py``, BSD-3-Clause),'),
            ('scripts/run_unittest_parallel.py',
             '``bsafdi/axionMultiPhysics`` (``scripts/premerge_tests.py``, BSD-3-Clause).'),
        ],
        'note': (
            'Agentic Vault v0.85.0 independently reimplements four repository-hygiene patterns in '
            'pure Python stdlib without adopting physics code or dependencies: content-free '
            '[written]/[default]/[implicit] effective-config provenance (vault_doctor.py '
            '--explain-config), offline relative doc-link and GitHub heading-anchor parity plus '
            'AST-generated diagnostic-code catalog checks (scripts/verify_doc_code_parity.py '
            '--check-doc-links, --check-code-catalog), and test-module coverage manifest '
            'validation with silent-skip failure enforcement (scripts/run_unittest_parallel.py '
            '--manifest, --fail-on-skip, ci/test-manifest.json).'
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
    existing = {s['id']: s for s in registry['sources']}
    added, shared = [], []

    for spec in ADDITIONS:
        spec_keys = []
        for address in [spec['url'], *spec.get('other_urls', [])]:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'Invalid canonical identity: {address}')
            if ident['key'] not in spec_keys:
                spec_keys.append(ident['key'])
        key = spec_keys[0]
        evidence = [find_single_line(updated, sha, path, anchor, PLUGIN)
                    for path, anchor in spec['citations']]
        use = {'plugin': PLUGIN, 'role': spec['role'], 'evidence': evidence}

        if key in SHARED_EXPECTED_PRIOR:
            source = existing.get(key)
            if (source is None or source['kind'] != spec['kind']
                    or [entry['plugin'] for entry in source['uses']] != SHARED_EXPECTED_PRIOR[key]):
                raise ValueError(f'Unexpected prior uses for {key}')
            for extra_key in spec_keys[1:]:
                if extra_key in keys and extra_key not in source['keys']:
                    raise ValueError(f'Extra key collides with another source: {extra_key}')
                if extra_key not in source['keys']:
                    source['keys'].append(extra_key)
                    keys.add(extra_key)
            source['uses'].append(use)
            source['note'] += ' ' + spec['note']
            for field in ('tags', 'aliases'):
                source[field] = list(dict.fromkeys(source[field] + spec[field]))
            shared.append(key)
            continue

        if any(k in keys for k in spec_keys):
            raise ValueError(f'Duplicate canonical identity: {spec_keys}')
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
    return {'repinned': counts, 'added': added, 'shared': shared, 'audited': len(merged)}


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
