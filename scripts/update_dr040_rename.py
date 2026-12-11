"""Migrate Reference Atlas 4th axis from agentic-vault-prompt-router v0.3.0 to agentic-vault-decision-router v0.4.0.

Renames the 4th plugin axis snapshot and all 38 sources / 43 citation rows,
repins every citation line and excerpt directly against the published v0.4.0
commit, updates artwork current evidence pointers (preserving immutable
generationEvidenceUrls), and rebuilds data/catalog.json and data/catalog.csv.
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
from reference_identity import validate_catalog

REGISTRY = Path('data/registry.source.json')
ARTWORK = Path('docs/card-artwork-unique-prompts.json')

OLD_PLUGIN = 'agentic-vault-prompt-router'
NEW_PLUGIN = 'agentic-vault-decision-router'
OLD_PREFIX = f'https://github.com/Technoetic/{OLD_PLUGIN}/blob/'
NEW_PREFIX = f'https://github.com/Technoetic/{NEW_PLUGIN}/blob/'
PRIOR_VERSION = 'v0.3.0'
PRIOR_COMMIT = '885cf987590d9672e7738dc0a5b92d3e84f822f3'
NEW_TAG = 'v0.4.0'


def clip_excerpt(line: str, limit: int = 220) -> str:
    text = ' '.join(line.strip().split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + '…'


def migrate_note(text: str) -> str:
    if not text:
        return text
    out = text.replace('Agentic Vault Prompt Router', 'Agentic Vault Decision Router')
    out = out.replace('Prompt Router v0.3.0', 'Decision Router v0.3.0/v0.4.0')
    out = out.replace('prompt_router/', 'decision_router/')
    return out


def prepare(registry: dict, artwork: dict, dr_commit: str, dr_read_lines) -> dict:
    if OLD_PLUGIN not in registry['snapshots']:
        raise ValueError(f'Expected snapshot {OLD_PLUGIN}, found {list(registry["snapshots"])}')
    old_snap = registry['snapshots'][OLD_PLUGIN]
    if (old_snap['version'], old_snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected {OLD_PLUGIN} {PRIOR_VERSION} ({PRIOR_COMMIT}), got {old_snap}')

    remapped: dict[str, str] = {}
    rebound = 0
    moved = 0
    notes_updated = 0

    for source in registry['sources']:
        has_axis = False
        for use in source['uses']:
            if use['plugin'] != OLD_PLUGIN:
                continue
            has_axis = True
            use['plugin'] = NEW_PLUGIN
            for row in use['evidence']:
                rebound += 1
                old_url = row['url']
                file = row['file']
                excerpt = row['excerpt']
                lines = dr_read_lines(file)
                norm_lines = [' '.join(line.strip().split()) for line in lines]
                needle = excerpt[:-1] if excerpt.endswith('…') else excerpt
                alt_needle = needle.replace('prompt_router/', 'decision_router/')
                hits = [i + 1 for i, norm in enumerate(norm_lines) if needle in norm]
                if len(hits) != 1 and alt_needle != needle:
                    hits = [i + 1 for i, norm in enumerate(norm_lines) if alt_needle in norm]
                if len(hits) != 1 and file == 'docs/references.md' and needle.count('|') >= 3:
                    prefix = '|'.join(needle.split('|')[:3]).rstrip()
                    if len(prefix) >= 32:
                        hits = [i + 1 for i, norm in enumerate(norm_lines) if prefix in norm]
                if len(hits) != 1:
                    raise ValueError(f'Could not uniquely repin {source["id"]} {file}:{row["line"]} hits={hits}')
                new_line = hits[0]
                if new_line != row['line']:
                    moved += 1
                row['line'] = new_line
                row['excerpt'] = clip_excerpt(lines[new_line - 1])
                new_url = f'{NEW_PREFIX}{dr_commit}/{file}#L{new_line}'
                row['url'] = new_url
                remapped[old_url] = new_url
        if has_axis and source.get('note'):
            updated_note = migrate_note(source['note'])
            if updated_note != source['note']:
                source['note'] = updated_note
                notes_updated += 1

    # Update current evidence URLs ONLY; never rewrite immutable generationEvidenceUrls.
    artwork_updated = 0
    for asset in artwork['assets']:
        changed = False
        for field in ('evidenceUrls', 'currentEvidenceUrls'):
            if field in asset:
                new_list = [remapped.get(url, url) if url.startswith(OLD_PREFIX) else url for url in asset[field]]
                if new_list != asset[field]:
                    asset[field] = new_list
                    changed = True
        if changed:
            artwork_updated += 1

    # Preserve snapshot ordering while replacing OLD_PLUGIN key with NEW_PLUGIN.
    new_snapshots = {}
    for key, val in registry['snapshots'].items():
        if key == OLD_PLUGIN:
            new_snapshots[NEW_PLUGIN] = dict(
                name='Agentic Vault Decision Router',
                version=NEW_TAG,
                commit=dr_commit,
                url=f'https://github.com/Technoetic/{NEW_PLUGIN}/tree/{dr_commit}',
            )
        else:
            new_snapshots[key] = val
    registry['snapshots'] = new_snapshots

    now = datetime.now(timezone.utc).isoformat()
    registry['updatedAt'] = now
    artwork['updatedAt'] = now

    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(
        rebound=rebound,
        moved=moved,
        notes_updated=notes_updated,
        artwork_updated=artwork_updated,
        total_merged=len(merged),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dr-repo', type=Path, required=True)
    parser.add_argument('--dr-commit', required=True)
    parser.add_argument('--public-ref', default=f'refs/tags/{NEW_TAG}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    if not re.fullmatch(r'[a-f0-9]{40}', args.dr_commit):
        parser.error('Expected full 40-char commit SHA')

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.dr_repo), *parts]).decode('utf-8')

    resolved = git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip()
    if resolved != args.dr_commit:
        parser.error(f'{args.public_ref} resolved to {resolved}, expected {args.dr_commit}')

    @cache
    def dr_lines(file: str) -> list[str]:
        return git('show', f'{args.dr_commit}:{file}').split('\n')

    registry = json.loads((ROOT / REGISTRY).read_text(encoding='utf-8'))
    artwork = json.loads((ROOT / ARTWORK).read_text(encoding='utf-8'))
    report = prepare(registry, artwork, args.dr_commit, dr_lines)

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
