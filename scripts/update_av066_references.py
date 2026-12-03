"""Update Agentic Vault snapshot to v0.66.0, repin existing citations, add verified Sakana AI methodology sources (plastic-rnns bbd20a0c and arXiv:2610.07907 / continuous-memory-machines 2bdb6a4d), and register cards 368-369."""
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

AV_SPEC = dict(
    name='Agentic Vault',
    version='v0.66.0',
    prior_version='v0.65.0',
    prior_commit='3ec43c9eb3ae5e9097a60c6426cd296b78491226',
    prefix='https://github.com/Technoetic/agentic-vault/blob/',
)

NEW_SOURCES = [
    dict(
        index=368,
        slug='sakana-plastic-rnns',
        id='github:sakanaai/plastic-rnns',
        url='https://github.com/SakanaAI/plastic-rnns',
        extra_keys=[],
        kind='project',
        title='SakanaAI/plastic-rnns (Differentiable Plastic RNNs: A Systematic Evaluation)',
        year=2026,
        aliases=[
            'SakanaAI/plastic-rnns',
            'plastic-rnns',
            'Differentiable Plastic Recurrent Neural Networks: A Systematic Evaluation',
        ],
        tags=['평가·테스트', '기억·맥락', '신뢰성'],
        note=(
            'TMLR systematic evaluation repository (commit bbd20a0c; no OSI license declared — zero upstream code '
            'copied) whose published evaluation methodology inspired two clean-room Python 3.10+ stdlib-only controls '
            'in Agentic Vault v0.66.0: (1) paired ablation attribution and "Illusion of Memory Use" auditing in '
            'scripts/eval_activation.py (audit_paired_ablation_attribution, agentic-vault/ablation-attribution/v1) '
            'and opt-in scripts/evaluate_lesson_cue_effects.py (--ablation-audit, strictly stratified by provenance), '
            'enforcing post-intervention zero assertions (active == False, calls == 0, residual_nonzero == 0 -> exit 70) '
            'and distinguishing genuine attribution from high-baseline illusion_of_memory_use and negative_contribution; '
            'and (2) cross-process sequential Task A -> Task B transfer (BWT/FWT) with byte-cloned anchor-state probe '
            'isolation (_clone_vault_anchor, _rmtree_no_links rejecting symlinks, NTFS directory junctions, and hardlinks) '
            'in opt-in scripts/evaluate_memory_lifecycle.py (--transfer-audit, bounded/wipe-all/budget-crowd controls).'
        ),
        label='PAIRED ABLATION STAGE',
        factualConcept=(
            'SakanaAI/plastic-rnns (TMLR, bbd20a0c) exposed the "Illusion of Plasticity" via paired ablation audits and '
            'isolated anchor-state continual-transfer evaluation (BWT/FWT), independently adapted into clean-room '
            'stdlib evaluation controls in Agentic Vault v0.66.0 with zero upstream code copied.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: two side-by-side '
            'precision machined brass-and-dark-anodized-aluminum optical interferometer chambers separated by a fine '
            'smoked-glass calibration vane; the left active chamber holds a softly glowing warm amber-gold glass prism '
            'transmitting a crisp focused beam through aligned lenses while the right ablated chamber holds an '
            'identically shaped opaque matte-obsidian zero-stop block cutting the path to verifiable zero, flanked '
            'symmetrically by tiny matched precision steel calibration weights on the dark plinth. Generous dark '
            'margins, crisp macro focus, shallow depth of field, centered balanced composition filling the central '
            '75 percent of the frame. Absolutely zero text, zero letters, zero numbers, zero engravings, zero logos, '
            'zero watermarks, zero screens, zero UI, zero people.'
        ),
        cites=[
            ('docs/releases/v0.66.0.md', 'https://github.com/SakanaAI/plastic-rnns'),
            ('README.md', 'https://github.com/SakanaAI/plastic-rnns'),
            ('docs/evaluation-integrity.md', 'https://github.com/SakanaAI/plastic-rnns'),
            ('docs/verification/v0.66.0.md', 'https://github.com/SakanaAI/plastic-rnns'),
        ],
        ref_urls=['https://github.com/SakanaAI/plastic-rnns'],
    ),
    dict(
        index=369,
        slug='sakana-continuous-memory-machines',
        id='arxiv:2610.07907',
        url='https://arxiv.org/abs/2610.07907',
        extra_keys=['github:sakanaai/continuous-memory-machines'],
        kind='paper',
        title='Continuous Memory Machines (arXiv:2610.07907 / SakanaAI/continuous-memory-machines)',
        year=2026,
        aliases=[
            'Continuous Memory Machines',
            'arXiv:2610.07907',
            'SakanaAI/continuous-memory-machines',
            'continuous-memory-machines',
        ],
        tags=['평가·테스트', '기억·맥락', '신뢰성'],
        note=(
            'NeurIPS 2026 Workshop paper and companion repository SakanaAI/continuous-memory-machines (commit 2bdb6a4d; '
            'no OSI license declared — zero upstream code copied) whose evaluation-reporting discipline and scale-extrapolation '
            'methodology inspired clean-room Python 3.10+ stdlib-only scripts/eval_integrity.py (15th core CLI script in '
            'verify_doc_code_parity.py) in Agentic Vault v0.66.0: (1) strict multi-run aggregation integrity '
            '(agentic-vault/eval-aggregation-integrity/v1: fail-closed duplicate_seed, cherry_picked_endpoint rejection of '
            'peak/best/ema, full_precision precedence over rounded_continuation, sample_std=null and uncertainty_valid=false '
            'when n_valid < 2, and zero surrogate metric inference); and (2) offline bilingual synthetic vault scale-extrapolation '
            'probing (agentic-vault/eval-scale-extrapolation/v1) verifying retrieval rank/context stability and SHA-256 vault '
            'immutability across increasing synthetic scales (1..256 notes, max 6 tiers).'
        ),
        label='ANCHORED SCALE BENCH',
        factualConcept=(
            'Continuous Memory Machines (arXiv:2610.07907 / SakanaAI/continuous-memory-machines, 2bdb6a4d) emphasized '
            'strict multi-seed evaluation reporting integrity (no cherry-picked peaks, no single-seed zero variance, no '
            'surrogate metric inference) and scale-extrapolation probing, independently implemented in clean-room stdlib '
            'scripts/eval_integrity.py in Agentic Vault v0.66.0 with zero upstream code copied.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: an architectural stepped '
            'sequence of four progressively larger precision concentric smoked-glass-and-brushed-titanium acoustic '
            'resonance rings rising gently from foreground-left to background-right on a machined dark basalt-and-brass '
            'twin-track rail, with luminous turquoise-teal faceted crystal index beads aligned at the first slot of '
            'every ring scale and an untouched transparent quartz replica ring resting on a parallel dark anodized '
            'calibration cradle beside the main rail. Generous dark margins, crisp macro focus, shallow depth of field, '
            'centered balanced composition filling the central 75 percent of the frame. Absolutely zero text, zero '
            'letters, zero numbers, zero engravings, zero logos, zero watermarks, zero screens, zero UI, zero people.'
        ),
        cites=[
            ('docs/releases/v0.66.0.md', 'https://arxiv.org/abs/2610.07907'),
            ('README.md', 'https://arxiv.org/abs/2610.07907'),
            ('docs/evaluation-integrity.md', 'https://arxiv.org/abs/2610.07907'),
            ('docs/verification/v0.66.0.md', 'https://arxiv.org/abs/2610.07907'),
        ],
        ref_urls=[
            'https://arxiv.org/abs/2610.07907',
            'https://github.com/SakanaAI/continuous-memory-machines',
        ],
    ),
]


def _git(repo: Path, *parts: str) -> str:
    return subprocess.check_output(['git', '-C', str(repo), *parts]).decode('utf-8')


def _find_line_by_excerpt(lines: list[str], old_excerpt: str, old_line: int, rel_file: str) -> tuple[int, str]:
    matches = [idx for idx, text in enumerate(lines, 1) if excerpt_of(text) == old_excerpt]
    if len(matches) == 1:
        idx = matches[0]
        return idx, excerpt_of(lines[idx - 1])
    if len(matches) > 1:
        idx = min(matches, key=lambda i: abs(i - old_line))
        return idx, excerpt_of(lines[idx - 1])
    url_m = re.search(r'https?://[^\s)\]]+|(?:CVE-\d{4}-\d{4,7})|(?:arXiv:\d{4}\.\d{4,5})', old_excerpt)
    if url_m is not None:
        token = url_m.group(0)
        tok_matches = [idx for idx, text in enumerate(lines, 1) if token in text]
        if tok_matches:
            idx = min(tok_matches, key=lambda i: abs(i - old_line))
            return idx, excerpt_of(lines[idx - 1])
    raise ValueError(f'Could not uniquely locate excerpt ({len(matches)} matches) in {rel_file}: {old_excerpt!r}')


def _find_first_line(lines: list[str], needle: str, file_path: str) -> tuple[int, str]:
    hits = [(idx, text) for idx, text in enumerate(lines, 1) if needle in text]
    if not hits:
        raise ValueError(f'Needle {needle!r} not found in {file_path}')
    return hits[0]


def apply_update(av_root: Path, av_commit: str, cards_meta_path: Path, apply: bool) -> dict:
    if not re.fullmatch(r'[a-f0-9]{40}', av_commit):
        raise ValueError(f'Invalid commit SHA: {av_commit}')
    tag = AV_SPEC['version']
    resolved = _git(av_root, 'rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip()
    if resolved != av_commit:
        raise ValueError(f'agentic-vault refs/tags/{tag} resolves to {resolved}, expected {av_commit}')

    reg_path = ROOT / REGISTRY
    art_path = ROOT / ARTWORK
    registry = json.loads(reg_path.read_text(encoding='utf-8'))
    artwork = json.loads(art_path.read_text(encoding='utf-8'))
    cards_meta = json.loads(cards_meta_path.read_text(encoding='utf-8'))
    cards_by_index = {c['index']: c for c in cards_meta['cards']}
    pillow_ver = cards_meta['pillow_version']

    snap = registry['snapshots']['agentic-vault']
    if snap['version'] != AV_SPEC['prior_version'] or snap['commit'] != AV_SPEC['prior_commit']:
        raise ValueError(
            f'Unexpected prior snapshot: {snap["version"]}@{snap["commit"]} '
            f'(expected {AV_SPEC["prior_version"]}@{AV_SPEC["prior_commit"]})'
        )

    @cache
    def read_lines(rel_file: str) -> list[str]:
        return _git(av_root, 'show', f'{av_commit}:{rel_file}').split('\n')

    rebound = 0
    moved = 0
    prefix = AV_SPEC['prefix']
    old_commit = AV_SPEC['prior_commit']
    url_re = re.compile(re.escape(prefix) + r'([0-9a-f]{40})/(.+)#L(\d+)$')

    for src in registry['sources']:
        for use in src['uses']:
            if use['plugin'] != 'agentic-vault':
                continue
            for ev in use['evidence']:
                m = url_re.match(ev['url'])
                if not m:
                    raise ValueError(f'Unexpected evidence URL: {ev["url"]}')
                ev_commit, rel_file, old_line_s = m.group(1), m.group(2), m.group(3)
                if ev_commit != old_commit:
                    raise ValueError(f'Evidence commit mismatch: {ev_commit} != {old_commit}')
                old_line = int(old_line_s)
                lines = read_lines(rel_file)
                new_line, new_excerpt = _find_line_by_excerpt(lines, ev['excerpt'], old_line, rel_file)
                if new_line != old_line:
                    moved += 1
                ev['line'] = new_line
                ev['excerpt'] = new_excerpt
                ev['url'] = f'{prefix}{av_commit}/{rel_file}#L{new_line}'
                rebound += 1

    snap.update(
        name=AV_SPEC['name'],
        version=AV_SPEC['version'],
        commit=av_commit,
        url=f'https://github.com/Technoetic/agentic-vault/tree/{av_commit}',
    )

    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s.get('keys', [s['id']])}
    existing_labels = {a['label'] for a in artwork['assets']}

    added_ids = []
    added_evidence_count = 0
    new_ev_by_id: dict[str, list[str]] = {}

    for item in NEW_SOURCES:
        ident = canonical_key(item['url'])
        if ident is None or ident['key'] != item['id']:
            raise ValueError(f'Canonical key mismatch for {item["id"]}: {ident}')
        keys = [item['id'], *item.get('extra_keys', [])]
        for k in keys:
            if k in existing_ids or k in existing_keys:
                raise ValueError(f'Source or key already exists: {k}')
        if item['label'] in existing_labels:
            raise ValueError(f'Duplicate artwork label: {item["label"]}')
        existing_labels.add(item['label'])

        ev_rows = []
        ev_urls = []
        for rel_file, needle in item['cites']:
            lines = read_lines(rel_file)
            lineno, line_text = _find_first_line(lines, needle, f'agentic-vault:{rel_file}')
            url = f'{prefix}{av_commit}/{rel_file}#L{lineno}'
            ev_rows.append(dict(file=rel_file, line=lineno, excerpt=excerpt_of(line_text), url=url))
            ev_urls.append(url)
            added_evidence_count += 1
        new_ev_by_id[item['id']] = ev_urls

        registry['sources'].append(dict(
            id=item['id'],
            kind=item['kind'],
            title=item['title'],
            url=item['url'],
            year=item['year'],
            keys=keys,
            aliases=item['aliases'],
            tags=item['tags'],
            note=item['note'],
            uses=[dict(plugin='agentic-vault', role='reference', evidence=ev_rows)],
        ))
        added_ids.append(item['id'])
        existing_ids.add(item['id'])
        existing_keys.update(keys)

    registry['updatedAt'] = datetime.now(timezone.utc).isoformat()
    audited = merge_sources(registry['sources'])
    validate_catalog({'schemaVersion': 1, 'snapshots': registry['snapshots'], 'sources': audited})
    audited_by_id = {s['id']: s for s in audited}

    # Sync evidenceUrls & currentEvidenceUrls on all prior artwork records (generationEvidenceUrls stays immutable)
    for asset in artwork['assets']:
        src = audited_by_id.get(asset['sourceId'])
        if src:
            urls = [row['url'] for use in src['uses'] for row in use['evidence']]
            asset['evidenceUrls'] = urls
            asset['currentEvidenceUrls'] = urls

    # Append strictly the 2 new records (cards 368-369)
    for item in NEW_SOURCES:
        meta = cards_by_index[item['index']]
        output_rel = f"media/cards/card-{item['index']}-{item['slug']}.webp"
        card_path = ROOT / output_rel
        if not card_path.is_file():
            raise ValueError(f'Missing rendered card image: {card_path}')
        card_bytes = card_path.read_bytes()
        card_sha = hashlib.sha256(card_bytes).hexdigest()
        assert card_sha == meta['sha256'], f'Card SHA mismatch for {output_rel}'
        ev_urls = new_ev_by_id[item['id']]
        artwork['assets'].append(dict(
            index=item['index'],
            sourceId=item['id'],
            title=item['title'],
            kind=item['kind'],
            label=item['label'],
            factualConcept=item['factualConcept'],
            prompt=item['prompt'],
            output=output_rel,
            sha256=card_sha,
            bytes=len(card_bytes),
            dimensions=[960, 640],
            evidenceUrls=list(ev_urls),
            generationEvidenceUrls=list(ev_urls),
            currentEvidenceUrls=list(ev_urls),
            delivery=dict(
                sourceSha256=meta['sourceSha256'],
                sourceDimensions=list(meta['sourceDimensions']),
                operation='Full-frame Lanczos resize and WebP encoding only; no crop, compositing or semantic edit',
                tool=f'Pillow {pillow_ver} (Python WebP encoder)',
                quality=90,
                compressionLevel=6,
                commandTemplate=(
                    "python -c \"from PIL import Image; Image.open('INPUT').convert('RGB')"
                    ".resize((960, 640), Image.Resampling.LANCZOS)"
                    ".save('OUTPUT.webp', format='WEBP', quality=90, method=6)\""
                ),
            ),
            generationReferenceUrls=list(item['ref_urls']),
        ))
    artwork['count'] = len(artwork['assets'])

    summary = dict(
        apply=apply,
        rebound=rebound,
        moved=moved,
        added_count=len(added_ids),
        added_ids=added_ids,
        added_evidence_count=added_evidence_count,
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
    parser.add_argument('--cards-meta', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    result = apply_update(args.av_root, args.av_commit, args.cards_meta, args.apply)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
