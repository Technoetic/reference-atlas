"""Reproduce the v0.20.0 to v0.21.0 Decision Router update from its two public tags."""

import argparse
from functools import cache
import json
from pathlib import Path
import subprocess

from build_catalog import merge_sources
from reference_identity import validate_catalog
from sync_releases import publish
from update_dr0181_references import find_single_line, repin


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'decision-router'
BEFORE = ('v0.20.0', '4add79beb27befcc4c8695181bec4671c9433f01')
AFTER = ('v0.21.0', '8a87fe38b6fec64220faca23984c5f2c9465dddf')
# No new source. v0.21.0 carries the rule taken from this one further, in two functions.
SOURCE = 'github:pytorch/executorch'
CITATIONS = [
    ('decision_router/doctor.py', 'def _unknown_models('),
    ('decision_router/doctor.py', 'def _config_file('),
]
NOTE = (' Decision Router v0.21.0 extends the report to entries for unknown model names under calibration, '
        'which are counted and not printed, and to a settings path that names no file.')


def prepare(registry, lines_at):
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != BEFORE:
        raise ValueError('Expected the published v0.20.0 Decision Router snapshot')
    tag, sha = AFTER
    updated = lines_at(sha)
    counts = repin(PLUGIN, registry, sha, lines_at(BEFORE[1]), updated)
    source, = [s for s in registry['sources'] if s['id'] == SOURCE]
    use, = [u for u in source['uses'] if u['plugin'] == PLUGIN]
    use['evidence'] += [find_single_line(updated, sha, path, anchor, PLUGIN) for path, anchor in CITATIONS]
    source['note'] += NOTE
    snap.update(version=tag, commit=sha, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{sha}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return {'repinned': counts, 'extended': {SOURCE: len(CITATIONS)}, 'audited': len(merged)}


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
