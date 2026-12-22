"""Reproduce the v0.19.0 to v0.20.0 Decision Router update from its two public tags."""

import argparse
from functools import cache
import json
from pathlib import Path
import subprocess

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from sync_releases import publish
from update_dr0181_references import find_single_line, repin


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'decision-router'
BEFORE = ('v0.19.0', '6b79fe7ab6df6e408271f808f5a1a5d14ae1a1aa')
AFTER = ('v0.20.0', '4add79beb27befcc4c8695181bec4671c9433f01')
ADDITION = {
    'title': 'pytorch/executorch',
    'url': 'https://github.com/pytorch/executorch',
    'kind': 'project', 'year': None, 'role': 'reference',
    'aliases': ['ExecuTorch', 'ExecuTorch LLM server'],
    'tags': ['신뢰성', '검증', '에이전트'],
    'citations': [
        ('docs/references.md', 'pytorch/executorch'),
        ('docs/deviations.md', '### [ExecuTorch LLM server'),
        ('decision_router/doctor.py', 'def _unknown_settings('),
        ('decision_router/router.py', 'SETTINGS_KEYS = frozenset('),
    ],
    'note': ("The example LLM server in ExecuTorch (BSD-3-Clause) rejects request parameters it does not honour "
             "instead of ignoring them. Decision Router v0.20.0 applies that idea to its own settings file: the "
             "offline doctor reports top-level keys the router never reads. It reports and does not reject, and "
             "routing is unchanged. No code is copied. The file read is pinned at commit 3c0b0e2."),
}


def prepare(registry, lines_at):
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != BEFORE:
        raise ValueError('Expected the published v0.19.0 Decision Router snapshot')
    tag, sha = AFTER
    updated = lines_at(sha)
    counts = repin(PLUGIN, registry, sha, lines_at(BEFORE[1]), updated)
    key = canonical_key(ADDITION['url'])['key']
    if key.startswith('name:') or any(key in source['keys'] for source in registry['sources']):
        raise ValueError(f'Invalid or duplicate canonical identity: {key}')
    evidence = [find_single_line(updated, sha, path, anchor, PLUGIN) for path, anchor in ADDITION['citations']]
    registry['sources'].append({
        **{field: ADDITION[field] for field in ('url', 'kind', 'title', 'aliases', 'note', 'tags', 'year')},
        'id': key, 'keys': [key],
        'uses': [{'plugin': PLUGIN, 'role': ADDITION['role'], 'evidence': evidence}],
    })
    snap.update(version=tag, commit=sha, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{sha}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return {'repinned': counts, 'added': [key], 'audited': len(merged)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dr-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.dr_repo), *parts]).decode('utf-8-sig')

    for tag, commit in (BEFORE, AFTER):
        if git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip() != commit:
            parser.error(f'Unexpected public release commit for {tag}')

    @cache
    def lines(sha, path):
        return git('show', f'{sha}:{path}').splitlines()

    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, lambda sha: lambda path: lines(sha, path))
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps({**report, 'applied': args.apply}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
