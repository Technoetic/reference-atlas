"""Pin Decision Router v0.16.0 in Reference Atlas.

Repins every existing decision-router citation from v0.15.0 to the published
v0.16.0 commit, links the BizRouter /v1/decisions endpoint key and v0.16.0
evidence to the existing BizRouter Decisions documentation source, and
registers the Perplexity pplx-decider-v1.3 open-weight model card first cited
in v0.16.0 (docs/references.md and README.md).
Writes atomically via sync_releases.publish.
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

PLUGIN = 'decision-router'
REPO = 'decision-router'
PRIOR_VERSION = 'v0.15.0'
PRIOR_COMMIT = 'cce7c226b2d9577defff203fdc0fc1157034ab9e'
TAG = 'v0.16.0'

EXISTING_UPDATES = [
    {
        'id': 'url:https://bizrouter.ai/docs/decisions',
        'add_keys': ['url:https://api.bizrouter.ai/v1/decisions'],
        'cites': [
            ('docs/references.md', 'perplexity-ai/pplx-decider-v1.3'),
        ],
        'note_append': (
            ' Decision Router v0.16.0 adds perplexity/pplx-decider-v1.3 as its 6th model over the same '
            'POST https://api.bizrouter.ai/v1/decisions endpoint (choice, noul and score; locate is excluded '
            'because BizRouter returns HTTP 400), with opt-in decision_model, specialty_routing, 2-of-3 '
            'conflict_tiebreaker, 3-arm bandit.arms and 3-tier fallback.'
        ),
    },
]

NEW_SOURCES = [
    {
        'kind': 'project',
        'title': 'Perplexity: pplx-decider-v1.3',
        'url': 'https://huggingface.co/perplexity-ai/pplx-decider-v1.3',
        'year': 2026,
        'aliases': ['perplexity/pplx-decider-v1.3', 'pplx-decider-v1.3', 'Perplexity Decider v1.3'],
        'tags': ['판단 모델', '라우팅', '신뢰성'],
        'cites': [
            ('docs/references.md', 'perplexity-ai/pplx-decider-v1.3'),
            ('README.md', 'perplexity-ai/pplx-decider-v1.3'),
        ],
        'note': (
            'Apache-2.0 open-weight multimodal decision model (262K context window) published by Perplexity '
            'for single-pass probabilistic classification (choice), binary yes/no (noul) and rubric scoring '
            '(score) without free-form text decoding. Decision Router v0.16.0 integrates '
            'perplexity/pplx-decider-v1.3 over BizRouter /v1/decisions (excluding locate, which BizRouter '
            'rejects with HTTP 400) as an opt-in 1st-tier model (decision_model), specialty route for noul '
            'and 800-1,600-char selected excerpts (specialty_routing), 2-of-3 conflict tiebreaker '
            '(conflict_tiebreaker), optional 3rd bandit arm (bandit.arms) and 3rd fallback rung '
            '(FALLBACK_ORDER_6). No upstream benchmark scores are claimed for the plugin.'
        ),
    },
]


def excerpt(line: str, limit: int = 220) -> str:
    clean = ' '.join(line.strip().split())
    return clean if len(clean) <= limit else clean[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str) -> dict:
    lines = read_lines(file)
    hits = [i for i, line in enumerate(lines, 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'{file}: expected 1 line matching {needle!r}, got {hits}')
    no = hits[0]
    return dict(
        file=file,
        line=no,
        url=f'https://github.com/Technoetic/{repository(PLUGIN)}/blob/{commit}/{file}#L{no}',
        excerpt=excerpt(lines[no - 1]),
    )


def relocate_line(old_text: str, new_lines: list[str], file: str) -> int:
    hits = [i for i, line in enumerate(new_lines, 1) if line == old_text]
    if len(hits) == 1:
        return hits[0]
    norm_old = ' '.join(old_text.strip().split())
    hits = [i for i, line in enumerate(new_lines, 1) if ' '.join(line.strip().split()) == norm_old]
    if len(hits) == 1:
        return hits[0]
    urls = sorted(set(re.findall(r'https?://[^\s<>\x60"\'\]\[()]+', old_text)))
    if urls:
        hits = [i for i, line in enumerate(new_lines, 1) if all(u in line for u in urls)]
        if len(hits) == 1:
            return hits[0]
    if file == 'docs/references.md' and '`potency_model`' in old_text:
        hits = [i for i, line in enumerate(new_lines, 1) if '`potency_model`' in line]
        if len(hits) == 1:
            return hits[0]
    raise ValueError(f'{file}: could not uniquely relocate line {old_text[:90]!r}')


def repin(registry: dict, commit: str, old_lines, new_lines) -> dict:
    prefix = f'https://github.com/Technoetic/{repository(PLUGIN)}/blob/'
    moved = unchanged = text_updated = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for row in use['evidence']:
                if row.get('historical'):
                    continue
                file = row['file']
                old_no = row['line']
                old_text = old_lines(file)[old_no - 1]
                cur = new_lines(file)
                new_no = relocate_line(old_text, cur, file)
                if new_no == old_no:
                    unchanged += 1
                else:
                    moved += 1
                row['line'] = new_no
                if ' '.join(cur[new_no - 1].split()) != ' '.join(old_text.split()):
                    text_updated += 1
                    row['excerpt'] = excerpt(cur[new_no - 1], max(220, len(row['excerpt'])))
                row['url'] = f'{prefix}{commit}/{file}#L{new_no}'
    return dict(moved=moved, unchanged=unchanged, text_updated=text_updated)


def update_existing(registry: dict, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    updated = {}
    for spec in EXISTING_UPDATES:
        source = by_id[spec['id']]
        for key in spec.get('add_keys', []):
            if key not in source['keys']:
                source['keys'].append(key)
        use = next(u for u in source['uses'] if u['plugin'] == PLUGIN)
        existing_urls = {r['url'] for r in use['evidence']}
        added_rows = 0
        for file, needle in spec.get('cites', []):
            row = find_single_line(read_lines, commit, file, needle)
            if row['url'] not in existing_urls:
                use['evidence'].append(row)
                existing_urls.add(row['url'])
                added_rows += 1
        append_text = spec.get('note_append', '')
        if append_text and append_text.strip() not in source['note']:
            source['note'] = source['note'].rstrip() + append_text
        updated[spec['id']] = dict(added_rows=added_rows, keys=len(source['keys']))
    return updated


def add_new_sources(registry: dict, commit: str, read_lines) -> dict:
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s['keys']}
    added = {}
    for spec in NEW_SOURCES:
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
        evidence = [find_single_line(read_lines, commit, f, n) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            tags=spec['tags'], keys=keys, aliases=spec['aliases'], note=spec['note'],
            uses=[dict(plugin=PLUGIN, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, commit: str, old_lines, new_lines) -> dict:
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected {PLUGIN} {PRIOR_VERSION} ({PRIOR_COMMIT}), got {snap}')
    rep = repin(registry, commit, old_lines, new_lines)
    upd = update_existing(registry, commit, new_lines)
    new = add_new_sources(registry, commit, new_lines)
    snap.update(
        version=TAG,
        commit=commit,
        url=f'https://github.com/Technoetic/{REPO}/tree/{commit}',
    )
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    return dict(repin=rep, existing_updated=upd, new=new, total_merged=len(merged))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dr-repo', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.dr_repo), *parts]).decode('utf-8')

    commit = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{TAG}^{{commit}}').strip()
    if not re.fullmatch(r'[a-f0-9]{40}', commit):
        parser.error(f'{TAG} did not resolve to a commit')
    prior = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{PRIOR_VERSION}^{{commit}}').strip()
    if prior != PRIOR_COMMIT:
        parser.error(f'{PRIOR_VERSION} resolved to {prior}, expected {PRIOR_COMMIT}')

    @cache
    def lines_at(rev: str, file: str) -> list[str]:
        return git('show', f'{rev}:{file}').lstrip('\ufeff').split('\n')

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, commit, lambda f: lines_at(PRIOR_COMMIT, f), lambda f: lines_at(commit, f))
    if args.apply:
        sync_releases.publish(ROOT, registry, original)
    print(json.dumps(dict(**report, commit=commit, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
