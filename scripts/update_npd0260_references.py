"""Pin the v0.26.0 release of Node PG Defense and the via-align testing reference."""
from __future__ import annotations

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
PREVIOUS = ('v0.25.0', 'eb7a7111cd84b5fbe1c354ea6876c62000c9d0db')
CURRENT = ('v0.26.0', '69d0e858a4cd9dc6f7b60bc6284da9fc139b8c21')
SOURCE = 'https://github.com/anthropics/via-align'
UPSTREAM = '429759f549cd9c59c501ae5212abb82da886b916'
CITES = ('docs/references.md', 'docs/releases/v0.26.0.md')


def prepare(registry, lines_at):
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != PREVIOUS:
        raise ValueError('Expected the pinned Node PG Defense v0.25.0 snapshot')
    key = canonical_key(SOURCE)['key']
    if any(key == row['id'] or key in row['keys'] for row in registry['sources']):
        raise ValueError(f'Already registered: {key}')
    version, commit = CURRENT
    lines = lines_at(commit)
    evidence = [find_single_line(lines, commit, file, f'{SOURCE}/blob/{UPSTREAM}/test/run.sh', PLUGIN)
                for file in CITES]
    counts = repin(PLUGIN, registry, commit, lines_at(PREVIOUS[1]), lines)
    registry['sources'].append(dict(
        id=key, kind='project', title='via-align', url=SOURCE, year=2026,
        tags=['신뢰성', '보안·안전'], keys=[key], aliases=['anthropics/via-align', 'via-align'],
        note=(
            'Node PG Defense v0.26.0 cites the via-align regression tests for explicit handling '
            'of skipped inputs and consistency across runs. The plugin implements its own coverage '
            'fingerprint, comparison rules and opt-in CI exit status. No upstream code or data is bundled.'
        ),
        uses=[dict(plugin=PLUGIN, role='reference', evidence=evidence)],
    ))
    snap.update(version=version, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(version=version, commit=commit, repinned=counts, added={key: len(evidence)}, merged=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--npd-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.npd_repo), *parts]).decode('utf-8-sig')

    for tag, expected in (PREVIOUS, CURRENT):
        actual = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip()
        if actual != expected:
            parser.error(f'{tag} resolved to {actual}, expected {expected}')

    def lines_at(commit):
        @cache
        def lines(file):
            return git('show', f'{commit}:{file}').split('\n')
        return lines

    original = (ROOT / 'data/registry.source.json').read_bytes()
    registry = json.loads(original)
    report = prepare(registry, lines_at)
    if args.apply:
        publish(ROOT, registry, original)
    print(json.dumps({**report, 'applied': args.apply}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
