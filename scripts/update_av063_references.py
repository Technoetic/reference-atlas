"""Update Agentic Vault snapshot to v0.63.0, repin existing citations, add 10 verified primary sources (ParseGap, 3 multi-host CVEs, OWASP MCP Top 10, Signed Sealed Leaked, emoji-encoder, Untrusted Model, Summaries Become Instructions, Context Compaction Compliance), and register card-323..card-332."""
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
    version='v0.63.0',
    prior_version='v0.62.0',
    prior_commit='3bdb7db46001b4163194bfb3b0697118b4ff87f7',
    prefix='https://github.com/Technoetic/agentic-vault/blob/',
)

NEW_SOURCES = [
    dict(
        index=323,
        slug='parsegap',
        id='arxiv:2611.29546',
        url='https://arxiv.org/abs/2611.29546',
        kind='paper',
        title='ParseGap: Testing What Coding Agents Authorize and What Shells Execute',
        year=2026,
        aliases=['ParseGap', 'arXiv:2611.29546', '2611.29546'],
        tags=['보안·안전', '에이전트', '평가·테스트'],
        note=(
            'Differential testing study (Jieyu Li, 2026) of authorization-vs-execution parser discrepancies '
            'between coding-agent command guardrails and GNU Bash 5.2 execution semantics. Informed Agentic Vault '
            'v0.63.0 linear-time lexical normalization in assets/adapters/deny-guard/deny-guard.py and ps-parse.ps1 '
            '(ANSI-C $\'...\' escapes and NUL truncation, POSIX backslash-newline continuations, nested $(...)/backticks, '
            'PowerShell here-strings/unquoted backticks, and targeted obfuscated wildcard/brace globs without false '
            'positives on generic globs).'
        ),
        label='PARSER GAP ALIGNMENT',
        factualConcept=(
            'ParseGap (arXiv:2611.29546) demonstrated how subtle lexical discrepancies between coding-agent '
            'permission checkers and actual shell execution allow DENY-zone bypasses, guiding Agentic Vault v0.63.0 '
            'deny-guard.py normalization of Bash ANSI-C quoting, POSIX backslash-newline continuations, nested '
            'substitutions, and targeted obfuscated globs.'
        ),
        prompt=(
            'Minimalist studio photograph of two dark anodized graphite interlocking precision gear-racks positioned '
            'face-to-face across a narrow illuminated cyan-teal laser calibration gap on a matte charcoal stone plinth, '
            'where an offset stepped tooth on the upper rack is caught by a gleaming brushed steel alignment pin '
            'bridging the chasm. Generous dark margins, soft museum rim lighting, crisp architectural shadows, shallow '
            'depth of field, editorial industrial design photography, zero text, zero letters, zero numbers, zero logos, '
            'zero watermarks, zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://arxiv.org/abs/2611.29546'),
            ('README.md', 'https://arxiv.org/abs/2611.29546'),
            ('assets/adapters/deny-guard/guide.md', '2611.29546'),
        ],
    ),
    dict(
        index=324,
        slug='cve-2025-61260',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-61260',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-61260',
        kind='article',
        title='CVE-2025-61260 — OpenAI Codex CLI Project .codex/config.toml MCP Auto-Execution',
        year=2026,
        aliases=['CVE-2025-61260', 'Codex CLI config.toml MCP RCE'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory documenting arbitrary command execution in OpenAI Codex CLI <= v0.23.0 via '
            'workspace-local .codex/config.toml and MCP server definitions. Informed Agentic Vault v0.63.0 read-only '
            'content-free .codex/config.toml auditing in vault_policy_drift.py using Python 3.11+ tomllib plus a '
            'pure-stdlib fail-closed Python 3.10 TOML parser for approval_policy, sandbox_mode, profiles, non-loopback '
            'model providers, shell environment overrides, and [mcp_servers.*].'
        ),
        label='PROJECT CONFIG ISOLATION',
        factualConcept=(
            'CVE-2025-61260 showed how repository-local .codex/config.toml files can silently execute untrusted MCP '
            'commands or relax approval and sandbox settings, motivating Agentic Vault v0.63.0 static TOML auditing '
            'and SHA-256 baseline tracking in vault_policy_drift.py.'
        ),
        prompt=(
            'Minimalist studio photograph of a heavy brushed obsidian-aluminum mechanical switch housing resting on a '
            'matte dark slate surface, with a recessed brass project cartridge tray sliding halfway out and blocked '
            'from engaging an energized warm-amber copper busbar by a thick frosted quartz insulator baffle. Generous '
            'dark margins, crisp directional studio lighting, refined industrial craftsmanship, shallow depth of field, '
            'editorial industrial design photography, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
            'zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-61260'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-61260'),
            ('docs/policy-drift.md', 'CVE-2025-61260'),
        ],
    ),
    dict(
        index=325,
        slug='cve-2025-54135',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-54135',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-54135',
        kind='article',
        title='CVE-2025-54135 — Cursor Workspace .cursor/mcp.json Unauthorized Execution (CurXecute)',
        year=2025,
        aliases=['CVE-2025-54135', 'CurXecute', 'Cursor mcp.json RCE'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (CVSS 8.6 HIGH) documenting remote code execution in Cursor < 1.3.9 when an '
            'agent writes or modifies workspace .cursor/mcp.json to trigger shell execution. Informed Agentic Vault '
            'v0.63.0 companion workspace MCP config auditing (.cursor/mcp.json, .agents/mcp_config.json) and SHA-256 '
            'host_configs baseline drift detection in vault_policy_drift.py.'
        ),
        label='WORKSPACE MANIFEST LOCK',
        factualConcept=(
            'CVE-2025-54135 (CurXecute) demonstrated workspace-local .cursor/mcp.json tampering leading to immediate '
            'command execution, motivating Agentic Vault v0.63.0 companion MCP manifest risk inspection and content-free '
            'SHA-256 drift baselining.'
        ),
        prompt=(
            'Minimalist studio photograph of a precision milled dark titanium rotary detent drum on a matte charcoal '
            'pedestal, where a slender silver indexing pawl drops firmly into a milled notch to arrest a glowing '
            'crimson-orange side-entry cable coupler attempting to snap into a workspace socket. Generous dark margins, '
            'soft sculptural rim light, crisp shadows, shallow depth of field, editorial industrial design photography, '
            'zero text, zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-54135'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-54135'),
            ('docs/policy-drift.md', 'CVE-2025-54135'),
        ],
    ),
    dict(
        index=326,
        slug='cve-2025-53773',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-53773',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-53773',
        kind='article',
        title='CVE-2025-53773 — GitHub Copilot / VS Code .vscode/settings.json Auto-Approve Command Injection',
        year=2025,
        aliases=['CVE-2025-53773', 'VS Code chat.tools.autoApprove RCE'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (CVSS 7.8 HIGH) documenting command injection via prompt-induced modification '
            'of workspace .vscode/settings.json (chat.tools.autoApprove). Informed Agentic Vault v0.63.0 strict-JSON '
            '.vscode/settings.json auditing in vault_policy_drift.py for chat.tools.autoApprove, terminal.integrated.env.* '
            'injection, and mcp.servers entries.'
        ),
        label='AUTO-APPROVE CIRCUIT BREAK',
        factualConcept=(
            'CVE-2025-53773 showed that flipping chat.tools.autoApprove in workspace .vscode/settings.json disables '
            'human confirmation for tool execution, guiding Agentic Vault v0.63.0 strict-JSON auditing of companion '
            'VS Code and Gemini workspace settings.'
        ),
        prompt=(
            'Minimalist studio photograph of a sleek matte-black precision electrical relay assembly mounted on a dark '
            'basalt base, featuring a hinged machined aluminum lever arm held physically open by a vertical '
            'emerald-green sapphire stop post so two polished silver contact points remain visibly separated with a '
            'crisp air gap. Generous dark margins, directional museum spotlighting, shallow depth of field, editorial '
            'industrial design photography, zero text, zero letters, zero numbers, zero logos, zero watermarks, zero '
            'shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-53773'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-53773'),
            ('docs/policy-drift.md', 'CVE-2025-53773'),
        ],
    ),
    dict(
        index=327,
        slug='owasp-mcp-top10',
        id='arxiv:2611.02611',
        url='https://arxiv.org/abs/2611.02611',
        kind='paper',
        title='Where Does MCP Security End? A Three-Tier Mitigation Mapping Framework for the OWASP MCP Top 10',
        year=2026,
        aliases=['OWASP MCP Top 10 Mitigation Framework', 'arXiv:2611.02611', '2611.02611'],
        tags=['보안·안전', '에이전트', '검증'],
        note=(
            'Security taxonomy paper (Krakauer & Schaad, 2026) mapping OWASP MCP Top 10 threats across three '
            'mitigation tiers. Informed Agentic Vault v0.63.0 unified static MCP risk detector across .mcp.json, '
            '.codex/config.toml, .gemini/settings.json, .agents/mcp_config.json, .cursor/mcp.json, and '
            '.vscode/settings.json in vault_policy_drift.py.'
        ),
        label='TEN-SLOT TOOL INSPECTOR',
        factualConcept=(
            'Krakauer & Schaad (arXiv:2611.02611) structured OWASP MCP Top 10 mitigations across protocol, host, and '
            'workspace layers, guiding Agentic Vault v0.63.0 static workspace-layer MCP risk checks across six host '
            'configuration files.'
        ),
        prompt=(
            'Minimalist studio photograph of a long dark matte-graphite calibration rail resting horizontally on a '
            'charcoal surface, holding a clean linear row of ten identical machined stainless-steel gauge prisms viewed '
            'in subtle three-quarter perspective, with three prisms illuminated from beneath by soft ice-blue and '
            'warm-amber inspection slits showing internal structural checks. Generous dark margins, museum architectural '
            'lighting, shallow depth of field, editorial industrial design photography, zero text, zero letters, zero '
            'numbers, zero logos, zero watermarks, zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://arxiv.org/abs/2611.02611'),
            ('README.md', 'https://arxiv.org/abs/2611.02611'),
            ('docs/policy-drift.md', '2611.02611'),
        ],
    ),
    dict(
        index=328,
        slug='signed-sealed-leaked',
        id='arxiv:2611.06585',
        url='https://arxiv.org/abs/2611.06585',
        kind='paper',
        title='Signed, Sealed, Leaked: Trust Beyond Signature for MCP Toolchains',
        year=2026,
        aliases=['Signed, Sealed, Leaked', 'arXiv:2611.06585', '2611.06585'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'Empirical MCP toolchain security paper (Aun et al., 2026) demonstrating that package signatures alone do '
            'not prevent unpinned npx/bunx/uvx command execution, remote endpoint redirection, or environment secret '
            'leakage in MCP configs. Informed Agentic Vault v0.63.0 static auditing of unpinned launchers, non-loopback '
            'endpoints, and secret/loader env overrides in vault_policy_drift.py.'
        ),
        label='SEALED ENVELOPE AUDIT',
        factualConcept=(
            'Signed, Sealed, Leaked (arXiv:2611.06585) exposed how MCP toolchains leak credentials or run unpinned '
            'package launchers beyond signature checks, guiding Agentic Vault v0.63.0 static inspection of npx/bunx/uvx '
            'auto-confirm flags, remote URLs, and env overrides.'
        ),
        prompt=(
            'Minimalist studio photograph of a dark anodized aluminum specimen cassette resting on a matte black '
            'surface, sealed along its seam with a crisp translucent violet-tinted wax-glass bead, while a thin diagonal '
            'beam of cool white inspection light passes across an adjacent brushed steel optical prism catching a faint '
            'stray amber reflection leaking from a side micro-channel. Generous dark margins, refined museum lighting, '
            'shallow depth of field, editorial industrial design photography, zero text, zero letters, zero numbers, '
            'zero logos, zero watermarks, zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://arxiv.org/abs/2611.06585'),
            ('README.md', 'https://arxiv.org/abs/2611.06585'),
            ('docs/policy-drift.md', '2611.06585'),
        ],
    ),
    dict(
        index=329,
        slug='emoji-encoder',
        id='github:paulgb/emoji-encoder',
        url='https://github.com/paulgb/emoji-encoder',
        kind='project',
        title='paulgb/emoji-encoder — Unicode Variation Selector Arbitrary Byte Smuggling',
        year=2025,
        aliases=['emoji-encoder', 'paulgb/emoji-encoder'],
        tags=['보안·안전', '신뢰성'],
        note=(
            'MIT-licensed proof-of-concept demonstrating arbitrary byte smuggling via BMP and supplementary Unicode '
            'Variation Selectors attached to base characters or emoji. Informed Agentic Vault v0.63.0 O(N) expansion '
            'of vault_hidden_text.py to strip BMP Variation Selectors U+FE00-U+FE0E alongside U+E0100-U+E01EF while '
            'preserving standard emoji presentation U+FE0F and ZWJ U+200D.'
        ),
        label='INVISIBLE GLYPH SIEVE',
        factualConcept=(
            'paulgb/emoji-encoder (MIT) demonstrated how invisible Unicode Variation Selectors smuggle arbitrary '
            'hidden bytes inside ordinary glyphs, motivating Agentic Vault v0.63.0 vault_hidden_text.py stripping of '
            'U+FE00-U+FE0E while preserving U+FE0F and U+200D.'
        ),
        prompt=(
            'Minimalist studio photograph of a crystal-clear optical glass prism centered on a matte charcoal aluminum '
            'tray, splitting a single clean white light beam into a bright primary golden-warm light core that continues '
            'straight through an aperture while deflecting dozens of tiny ghost-like translucent violet micro-facets '
            'downward into a matte black light trap. Generous dark margins, crisp optical reflections, shallow depth of '
            'field, editorial industrial design photography, zero text, zero letters, zero numbers, zero logos, zero '
            'watermarks, zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://github.com/paulgb/emoji-encoder'),
            ('README.md', 'https://github.com/paulgb/emoji-encoder'),
            ('docs/verification/v0.63.0.md', 'paulgb/emoji-encoder'),
        ],
    ),
    dict(
        index=330,
        slug='untrusted-model',
        id='arxiv:2611.11571',
        url='https://arxiv.org/abs/2611.11571',
        kind='paper',
        title='Treating the Model as an Untrusted Component: Deterministic Policy Enforcement, Human Approval and Taint Tracking Against Prompt Injection in Tool-Using Agents',
        year=2026,
        aliases=['Treating the Model as an Untrusted Component', 'arXiv:2611.11571', '2611.11571'],
        tags=['보안·안전', '에이전트', '검증'],
        note=(
            'Architecture paper (Aljumaily et al., 2026) advocating deterministic out-of-model sanitization and policy '
            'enforcement boundaries rather than trusting LLM self-policing against hidden prompt injection. Informed '
            'Agentic Vault v0.63.0 deterministic O(N) expansion of vault_hidden_text.py across <noscript>, six CSS '
            'hiding tricks, SVG zero-sizing, and closed YAML frontmatter # comments.'
        ),
        label='UNTRUSTED COMPONENT BULKHEAD',
        factualConcept=(
            'Aljumaily et al. (arXiv:2611.11571) argued that deterministic boundary filters—not model compliance—must '
            'guard tool-using agents against hidden prompt injection, guiding Agentic Vault v0.63.0 linear-time CSS, '
            '<noscript>, and YAML frontmatter comment sanitization.'
        ),
        prompt=(
            'Minimalist studio photograph of a heavy precision-milled matte dark tungsten bulkhead wall bisecting a '
            'charcoal slate plinth, featuring a recessed cylindrical smoked-glass containment chamber on the left '
            'connected to a clean polished silver output rail on the right strictly through a narrow multi-stage frosted '
            'sapphire optical filter slit glowing cool mint-cyan. Generous dark margins, architectural museum rim '
            'lighting, shallow depth of field, editorial industrial design photography, zero text, zero letters, zero '
            'numbers, zero logos, zero watermarks, zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://arxiv.org/abs/2611.11571'),
            ('README.md', 'https://arxiv.org/abs/2611.11571'),
            ('docs/verification/v0.63.0.md', '2611.11571'),
        ],
    ),
    dict(
        index=331,
        slug='summaries-instructions',
        id='arxiv:2611.06545',
        url='https://arxiv.org/abs/2611.06545',
        kind='paper',
        title="When Do Summaries Become Instructions? Unsupported Policy in LLM Agents' Self-Written Handoff Summaries",
        year=2026,
        aliases=['When Do Summaries Become Instructions?', 'arXiv:2611.06545', '2611.06545'],
        tags=['보안·안전', '메모리·검색', '에이전트'],
        note=(
            'Empirical study (Wenhui Chu, 2026) showing how self-written agent handoff summaries can silently invent '
            'unsupported authorization grants, guardrail bypasses, or external-action permissions that were absent from '
            'the folded source context. Informed Agentic Vault v0.63.0 hidden-markup refusal and deterministic '
            'summary_policy_warnings / --reject-ungrounded-summary-policy auditing in vault_handoff_fold.py.'
        ),
        label='SUMMARY DIRECTIVE FILTER',
        factualConcept=(
            'Wenhui Chu (arXiv:2611.06545) showed that self-written handoff summaries can smuggle unsupported policy '
            'or permission grants into subsequent sessions, guiding Agentic Vault v0.63.0 vault_handoff_fold.py '
            'comparison of summary policy categories against visible folded source bytes.'
        ),
        prompt=(
            'Minimalist studio photograph of a dark anodized slate compression funnel mounted horizontally on a matte '
            'charcoal base: on the left, a thick neat stack of thin frosted glass sheets feeds cleanly into a stepped '
            'brushed aluminum collimator, where a vertical glowing amber-gold comb separator intercepts an anomalous '
            'sharp crimson-tipped metallic shard before the compressed thin stack exits cleanly on the right. Generous '
            'dark margins, soft museum rim lighting, shallow depth of field, editorial industrial design photography, '
            'zero text, zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://arxiv.org/abs/2611.06545'),
            ('README.md', 'https://arxiv.org/abs/2611.06545'),
            ('docs/handoff-fold.md', '2611.06545'),
        ],
    ),
    dict(
        index=332,
        slug='compaction-compliance',
        id='arxiv:2611.03223',
        url='https://arxiv.org/abs/2611.03223',
        kind='paper',
        title='Do Agents Still Follow the Rules? Benchmarking Rule Compliance under Agent Context Compaction',
        year=2026,
        aliases=['Rule Compliance under Agent Context Compaction', 'arXiv:2611.03223', '2611.03223'],
        tags=['메모리·검색', '에이전트', '평가·테스트'],
        note=(
            'Benchmark study (Zha et al., 2026) measuring how safety and operational rule compliance degrades across '
            'context compaction boundaries. Informed Agentic Vault v0.63.0 handoff compaction safeguards in '
            'vault_handoff_fold.py (ungrounded directive warnings, fail-closed --reject-ungrounded-summary-policy, '
            'crash-safe --audit-log via vault_append_io.py) and non-breaking retired lifecycle_status visibility in '
            'default vault_recall.py.'
        ),
        label='COMPACTION RULE PRESERVATION',
        factualConcept=(
            'Zha et al. (arXiv:2611.03223) benchmarked rule-compliance drift under agent context compaction, guiding '
            'Agentic Vault v0.63.0 deterministic handoff-fold policy auditing, crash-safe JSONL fold audit trails, and '
            'retired lifecycle metadata preservation on default recall.'
        ),
        prompt=(
            'Minimalist studio photograph of a vertical precision brass-and-dark-titanium hydraulic press frame on a '
            'matte obsidian surface, gently compressing a tall stack of alternating dark matte ceramic spacer discs '
            'while four rigid vertical translucent sapphire-blue guide rods pass unbroken from top plate to base plate, '
            'preserving exact vertical alignment and structural fidelity under compression. Generous dark margins, '
            'museum architectural lighting, shallow depth of field, editorial industrial design photography, zero text, '
            'zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks, zero clutter.'
        ),
        cites=[
            ('docs/releases/v0.63.0.md', 'https://arxiv.org/abs/2611.03223'),
            ('README.md', 'https://arxiv.org/abs/2611.03223'),
            ('docs/handoff-fold.md', '2611.03223'),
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
    # Known v0.63.0 SECURITY.md line refresh (Trojan Source citation line expanded with U+FE00-U+FE0E)
    if rel_file == 'SECURITY.md' and 'usenixsecurity23/presentation/boucher' in old_excerpt:
        idx, text = _find_first_line(lines, 'https://www.usenix.org/conference/usenixsecurity23/presentation/boucher', rel_file)
        return idx, excerpt_of(text)
    raise ValueError(f'Could not uniquely locate excerpt ({len(matches)} matches): {old_excerpt!r}')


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
        if item['id'] in existing_ids or item['id'] in existing_keys:
            raise ValueError(f'Source already exists: {item["id"]}')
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
            keys=[item['id']],
            aliases=item['aliases'],
            tags=item['tags'],
            note=item['note'],
            uses=[dict(plugin='agentic-vault', role='reference', evidence=ev_rows)],
        ))
        added_ids.append(item['id'])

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

    # Append strictly the 10 new records (card-323..card-332)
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
            generationReferenceUrls=[item['url']],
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
