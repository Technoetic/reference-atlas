"""Update all three Technoetic plugin snapshots (agentic-vault v0.62.0, semantic-crosscheck v0.38.0, node-pg-defense v0.5.0), repin existing citations, add github:shirudo-dev/shirudo as the 8th tri-shared source, and register card-322-shirudo.webp."""
import argparse
from datetime import datetime, timezone
from functools import cache
import hashlib
import json
from pathlib import Path
import re
import subprocess

from build_catalog import build, merge_sources
from reference_identity import canonical_key, validate_catalog
from update_av048_references import excerpt_of
from update_av0521_references import ARTWORK, REGISTRY, encode


ROOT = Path(__file__).resolve().parents[1]

PLUGIN_SPECS = {
    'agentic-vault': dict(
        name='Agentic Vault',
        version='v0.62.0',
        prior_version='v0.61.0',
        prior_commit='6eb020c1fe5e09f0d3631d59b2fdb901b40d7f5f',
        prefix='https://github.com/Technoetic/agentic-vault/blob/',
        cites=[
            ('docs/releases/v0.62.0.md', 'https://github.com/shirudo-dev/shirudo'),
            ('README.md', 'https://github.com/shirudo-dev/shirudo'),
            ('docs/append-io.md', 'shirudo-dev/shirudo'),
            ('docs/security-audit-protocol.md', 'shirudo-dev/shirudo'),
        ],
    ),
    'semantic-crosscheck': dict(
        name='Semantic Crosscheck',
        version='v0.38.0',
        prior_version='v0.37.0',
        prior_commit='4b1c08e0f763d0e2405b1c701503f10701457454',
        prefix='https://github.com/Technoetic/semantic-crosscheck/blob/',
        cites=[
            ('docs/releases/v0.38.0.md', 'https://github.com/shirudo-dev/shirudo'),
            ('THIRD_PARTY.md', 'https://github.com/shirudo-dev/shirudo'),
            ('README.md', 'https://github.com/shirudo-dev/shirudo'),
            ('docs/security-audit-protocol.md', 'shirudo-dev/shirudo'),
        ],
    ),
    'node-pg-defense': dict(
        name='Node PG Defense',
        version='v0.5.0',
        prior_version='v0.4.0',
        prior_commit='70204fbf4b508aa1a9a8278fd24524afe1656fc3',
        prefix='https://github.com/Technoetic/node-pg-defense/blob/',
        cites=[
            ('docs/references.md', 'https://github.com/shirudo-dev/shirudo'),
            ('docs/security-audit-protocol.md', 'shirudo-dev/shirudo'),
        ],
    ),
}

SHIRUDO_SOURCE = dict(
    id='github:shirudo-dev/shirudo',
    url='https://github.com/shirudo-dev/shirudo',
    kind='project',
    title='Shirudo (shirudo-dev/shirudo) — Adversarial Security Audit, Crash-Safe Append I/O & Bidirectional Doc Parity',
    year=2026,
    aliases=['Shirudo', 'shirudo-dev/shirudo', 'shirudo'],
    tags=['보안·안전', '신뢰성', '검증'],
    note=(
        'Open-source Linux runtime security toolkit (BSD-2-Clause, commit dbdb125e, OpenAI & Cisco/Isovalent) '
        'whose repository also pairs three high-signal verification and crash-durability engineering patterns: '
        '(1) structured adversarial security audit methodology (.agents/skills/security-audit/ — five-element finding '
        'contract, Not-Findings rules, mandatory self-refutation, global sibling-path variant hunting, bidirectional '
        'claims checks, and three-state coverage matrix), (2) crash-safe append-only line tail recovery and rollback '
        '(util/io.c append_line()/last_line_end()), and (3) mechanical bidirectional doc-vs-code CLI parity gates '
        '(.github/scripts/check-docs.sh). Adapted clean-room across all three Technoetic plugins with zero copied code '
        'and zero new runtime dependencies: Agentic Vault v0.62.0 (vault_append_io.py, scripts/verify_doc_code_parity.py, '
        'docs/security-audit-protocol.md), Semantic Crosscheck v0.38.0 (result.py/cube_run.py crash-safe server.log '
        'durability & reset_append_log(), tools/check_doc_parity.py, docs/security-audit-protocol.md), and Node PG '
        'Defense v0.5.0 (lib/workspace.cjs crash-safe .node-pg-defense/events.jsonl, scripts/check-doc-parity.cjs, '
        'docs/security-audit-protocol.md); Shirudo eBPF/LSM/TPM kernel components and regex SQLi demo are not adopted.'
    ),
)

CARD_322 = dict(
    index=322,
    sourceId='github:shirudo-dev/shirudo',
    title=SHIRUDO_SOURCE['title'],
    kind='project',
    label='ADVERSARIAL AUDIT GATE',
    factualConcept=(
        'Shirudo (shirudo-dev/shirudo, BSD-2-Clause) inspired clean-room adoption of three shared verification '
        'and crash-durability patterns across Agentic Vault v0.62.0, Semantic Crosscheck v0.38.0, and Node PG '
        'Defense v0.5.0: crash-safe append-only log tail trimming with ftruncate rollback, mechanical bidirectional '
        'doc-vs-code parity gates, and structured five-element adversarial security audit reports with pairwise-disjoint '
        'three-state coverage matrices.'
    ),
    prompt=(
        'Minimalist studio photograph of a precision dark anodized aluminum verification plinth on a matte charcoal '
        'surface, centered with generous dark margins. Three distinct architectural elements sit seamlessly aligned '
        'on the plinth: on the left, stacked matte titanium horizontal log plates slide cleanly through a glowing '
        'mint-emerald trim gate that slices off an uneven jagged trailing edge; in the center, three translucent '
        'frosted glass calibration blades stand upright in parallel slots glowing subtly in three distinct accent '
        'colors (cool cyan-mint, soft lavender-violet, warm amber-orange) symbolizing three aligned verification '
        'tracks; on the right, a precision-machined brushed steel reflector plate with fine etched concentric rings '
        'mirrors the beam symmetry. Soft directional museum rim lighting, crisp shadows, shallow depth of field, '
        'editorial industrial design photography, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
        'zero shields, zero padlocks, zero clutter.'
    ),
    output='media/cards/card-322-shirudo.webp',
    sourceSha256='c11920c8e61c8ada657ff49e6c8f7b472ba7e45d9e9b4fa197792a8940614cdb',
    sourceDimensions=[1264, 848],
    refUrl='https://github.com/shirudo-dev/shirudo',
)


def _git(repo: Path, *parts: str) -> str:
    return subprocess.check_output(['git', '-C', str(repo), *parts]).decode('utf-8')


def _find_line_by_excerpt(lines: list[str], old_excerpt: str, old_line: int) -> int:
    # Prefer exact excerpt_of(line) match; if multiple, pick the nearest to old_line.
    matches = [idx for idx, text in enumerate(lines, 1) if excerpt_of(text) == old_excerpt]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        return min(matches, key=lambda idx: abs(idx - old_line))
    # Fallback: strip trailing version/punctuation differences via prefix check if exact line still matches
    if 1 <= old_line <= len(lines) and excerpt_of(lines[old_line - 1]) == old_excerpt:
        return old_line
    raise ValueError(f'Could not uniquely locate excerpt ({len(matches)} matches): {old_excerpt!r}')


def _find_first_line(lines: list[str], needle: str, file_path: str) -> tuple[int, str]:
    hits = [(idx, text) for idx, text in enumerate(lines, 1) if needle in text]
    if not hits:
        raise ValueError(f'Needle {needle!r} not found in {file_path}')
    return hits[0]


def apply_update(
    plugin_roots: dict[str, Path],
    commits: dict[str, str],
    apply: bool,
) -> dict:
    for plugin, commit in commits.items():
        if not re.fullmatch(r'[a-f0-9]{40}', commit):
            raise ValueError(f'Invalid commit SHA for {plugin}: {commit}')
        tag = PLUGIN_SPECS[plugin]['version']
        resolved = _git(plugin_roots[plugin], 'rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip()
        if resolved != commit:
            raise ValueError(f'{plugin} refs/tags/{tag} resolves to {resolved}, expected {commit}')

    reg_path = ROOT / REGISTRY
    art_path = ROOT / ARTWORK
    registry = json.loads(reg_path.read_text(encoding='utf-8'))
    artwork = json.loads(art_path.read_text(encoding='utf-8'))

    rebound_counts: dict[str, int] = {}
    moved_counts: dict[str, int] = {}

    for plugin, spec in PLUGIN_SPECS.items():
        repo = plugin_roots[plugin]
        new_commit = commits[plugin]
        old_commit = spec['prior_commit']
        prefix = spec['prefix']
        snap = registry['snapshots'][plugin]
        if snap['version'] != spec['prior_version'] or snap['commit'] != old_commit:
            raise ValueError(
                f'Unexpected prior snapshot for {plugin}: {snap["version"]}@{snap["commit"]} '
                f'(expected {spec["prior_version"]}@{old_commit})'
            )

        @cache
        def read_lines(rel_file: str, _repo=repo, _commit=new_commit) -> list[str]:
            return _git(_repo, 'show', f'{_commit}:{rel_file}').split('\n')

        rebound = 0
        moved = 0
        url_re = re.compile(re.escape(prefix) + r'([0-9a-f]{40})/(.+)#L(\d+)$')
        for src in registry['sources']:
            for use in src['uses']:
                if use['plugin'] != plugin:
                    continue
                for ev in use['evidence']:
                    m = url_re.match(ev['url'])
                    if not m:
                        raise ValueError(f'Unexpected evidence URL for {plugin}: {ev["url"]}')
                    ev_commit, rel_file, old_line_s = m.group(1), m.group(2), m.group(3)
                    if ev_commit != old_commit:
                        raise ValueError(f'Evidence commit mismatch for {plugin}: {ev_commit} != {old_commit}')
                    old_line = int(old_line_s)
                    lines = read_lines(rel_file)
                    new_line = _find_line_by_excerpt(lines, ev['excerpt'], old_line)
                    if new_line != old_line:
                        moved += 1
                    ev['line'] = new_line
                    ev['url'] = f'{prefix}{new_commit}/{rel_file}#L{new_line}'
                    rebound += 1

        rebound_counts[plugin] = rebound
        moved_counts[plugin] = moved
        snap.update(
            name=spec['name'],
            version=spec['version'],
            commit=new_commit,
            url=f'https://github.com/Technoetic/{plugin}/tree/{new_commit}',
        )

    # Verify github:shirudo-dev/shirudo does not already exist
    ident = canonical_key(SHIRUDO_SOURCE['url'])
    if ident is None or ident['key'] != SHIRUDO_SOURCE['id']:
        raise ValueError(f'Canonical key mismatch for Shirudo: {ident}')
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s.get('keys', [s['id']])}
    if SHIRUDO_SOURCE['id'] in existing_ids or SHIRUDO_SOURCE['id'] in existing_keys:
        raise ValueError(f'Source already exists: {SHIRUDO_SOURCE["id"]}')

    # Build tri-shared uses for github:shirudo-dev/shirudo across all 3 plugins
    tri_uses = []
    tri_ev_urls: list[str] = []
    for plugin in ('agentic-vault', 'semantic-crosscheck', 'node-pg-defense'):
        spec = PLUGIN_SPECS[plugin]
        repo = plugin_roots[plugin]
        new_commit = commits[plugin]
        prefix = spec['prefix']
        ev_rows = []
        for rel_file, needle in spec['cites']:
            lines = _git(repo, 'show', f'{new_commit}:{rel_file}').split('\n')
            lineno, line_text = _find_first_line(lines, needle, f'{plugin}:{rel_file}')
            url = f'{prefix}{new_commit}/{rel_file}#L{lineno}'
            ev_rows.append(dict(file=rel_file, line=lineno, excerpt=excerpt_of(line_text), url=url))
            tri_ev_urls.append(url)
        tri_uses.append(dict(plugin=plugin, role='reference', evidence=ev_rows))

    registry['sources'].append(dict(
        id=SHIRUDO_SOURCE['id'],
        kind=SHIRUDO_SOURCE['kind'],
        title=SHIRUDO_SOURCE['title'],
        url=SHIRUDO_SOURCE['url'],
        year=SHIRUDO_SOURCE['year'],
        keys=[SHIRUDO_SOURCE['id']],
        aliases=SHIRUDO_SOURCE['aliases'],
        tags=SHIRUDO_SOURCE['tags'],
        note=SHIRUDO_SOURCE['note'],
        uses=tri_uses,
    ))
    registry['updatedAt'] = datetime.now(timezone.utc).isoformat()

    audited = merge_sources(registry['sources'])
    validate_catalog({'schemaVersion': 1, 'snapshots': registry['snapshots'], 'sources': audited})
    audited_by_id = {s['id']: s for s in audited}

    # Sync evidenceUrls & currentEvidenceUrls on all prior artwork records (leaving generationEvidenceUrls untouched)
    for asset in artwork['assets']:
        src = audited_by_id.get(asset['sourceId'])
        if src:
            urls = [row['url'] for use in src['uses'] for row in use['evidence']]
            asset['evidenceUrls'] = urls
            asset['currentEvidenceUrls'] = urls

    # Register card-322-shirudo.webp
    card_path = ROOT / CARD_322['output']
    if not card_path.is_file():
        raise ValueError(f'Missing rendered card image: {card_path}')
    card_bytes = card_path.read_bytes()
    card_sha = hashlib.sha256(card_bytes).hexdigest()
    artwork['assets'].append(dict(
        index=CARD_322['index'],
        sourceId=CARD_322['sourceId'],
        title=CARD_322['title'],
        kind=CARD_322['kind'],
        label=CARD_322['label'],
        factualConcept=CARD_322['factualConcept'],
        prompt=CARD_322['prompt'],
        output=CARD_322['output'],
        sha256=card_sha,
        bytes=len(card_bytes),
        dimensions=[960, 640],
        evidenceUrls=list(tri_ev_urls),
        generationEvidenceUrls=list(tri_ev_urls),
        currentEvidenceUrls=list(tri_ev_urls),
        delivery=dict(
            sourceSha256=CARD_322['sourceSha256'],
            sourceDimensions=list(CARD_322['sourceDimensions']),
            operation='Full-frame Lanczos resize and WebP encoding only; no crop, compositing or semantic edit',
            tool='Pillow 12.3.0 (Python WebP encoder)',
            quality=90,
            compressionLevel=6,
            commandTemplate=(
                "python -c \"from PIL import Image; Image.open('INPUT').convert('RGB')"
                ".resize((960, 640), Image.Resampling.LANCZOS)"
                ".save('OUTPUT.webp', format='WEBP', quality=90, method=6)\""
            ),
        ),
        generationReferenceUrls=[CARD_322['refUrl']],
    ))
    artwork['count'] = len(artwork['assets'])

    summary = dict(
        apply=apply,
        rebound=rebound_counts,
        moved=moved_counts,
        added=SHIRUDO_SOURCE['id'],
        tri_evidence_count=len(tri_ev_urls),
        card_322_sha256=card_sha,
        card_322_bytes=len(card_bytes),
        artwork_count=artwork['count'],
    )
    if apply:
        reg_path.write_bytes(encode(registry))
        art_path.write_bytes(encode(artwork))
        catalog = build(ROOT)
        summary['counts'] = catalog['counts']
        summary['countsByPlugin'] = catalog['countsByPlugin']
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--av-root', type=Path, required=True)
    parser.add_argument('--av-commit', required=True)
    parser.add_argument('--sxc-root', type=Path, required=True)
    parser.add_argument('--sxc-commit', required=True)
    parser.add_argument('--npd-root', type=Path, required=True)
    parser.add_argument('--npd-commit', required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    result = apply_update(
        plugin_roots={
            'agentic-vault': args.av_root,
            'semantic-crosscheck': args.sxc_root,
            'node-pg-defense': args.npd_root,
        },
        commits={
            'agentic-vault': args.av_commit,
            'semantic-crosscheck': args.sxc_commit,
            'node-pg-defense': args.npd_commit,
        },
        apply=args.apply,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
