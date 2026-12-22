"""Reproduce the v0.21.0 to v0.22.0 Decision Router update from its two public tags."""

import argparse
from functools import cache
import json
from pathlib import Path
import subprocess

from build_catalog import merge_sources
from reference_identity import validate_catalog
from sync_releases import publish
from update_dr0181_references import repin


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'decision-router'
BEFORE = ('v0.21.0', '8a87fe38b6fec64220faca23984c5f2c9465dddf')
AFTER = ('v0.22.0', '478a600ec16af1cc2cf3994b9384cd22c35446d8')  # The release cites no new source and no new line.


def prepare(registry, lines_at):
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != BEFORE:
        raise ValueError('Expected the published v0.21.0 Decision Router snapshot')
    tag, sha = AFTER
    counts = repin(PLUGIN, registry, sha, lines_at(BEFORE[1]), lines_at(sha))
    snap.update(version=tag, commit=sha, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{sha}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return {'repinned': counts, 'audited': len(merged)}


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
