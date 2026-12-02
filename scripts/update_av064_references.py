"""Update Agentic Vault snapshot to v0.64.0, repin existing citations, add 11 verified primary sources (CVE-2025-58160, CVE-2025-32711, EchoLeak paper, CVE-2026-26268, CVE-2025-48384, CVE-2025-6514, CVE-2025-59828, CVE-2025-64755, CARE, Log-To-Leak, NVIDIA/SkillSpector), and register card-345..card-355."""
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
    version='v0.64.0',
    prior_version='v0.63.0',
    prior_commit='8caf480f16cc68a94555fdb8e4a721d11be5ea70',
    prefix='https://github.com/Technoetic/agentic-vault/blob/',
)

NEW_SOURCES = [
    dict(
        index=345,
        slug='cve-2025-58160-ansi-terminal',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-58160',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-58160',
        kind='article',
        title='CVE-2025-58160 — tracing-subscriber ANSI Terminal Escape Sequence Injection',
        year=2025,
        aliases=['CVE-2025-58160', 'tracing-subscriber ANSI escape injection'],
        tags=['보안·안전', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2025-08-29, CVSS 2.3 LOW) documenting terminal and log spoofing via '
            'unsanitized ANSI escape sequences in untrusted text. Informed Agentic Vault v0.64.0 linear-time '
            '_strip_terminal_escapes() in vault_hidden_text.py stripping CSI/SGR (including SGR 8 concealed bodies, '
            '256-color/RGB sub-parameters, and multiline concealment), OSC 8/0, 7-bit/8-bit C1 DCS/SOS/PM/APC, and '
            'bare CR/C0 controls in memory across SessionStart, recall, retrieval, handoff fold, and instruction hygiene.'
        ),
        label='OPTICAL ESCAPE BAFFLE',
        factualConcept=(
            'CVE-2025-58160 demonstrated how unsanitized ANSI escape sequences spoof or conceal content rendered in '
            'terminals and logs, guiding Agentic Vault v0.64.0 linear-time ANSI/C0 escape stripping in memory buffers.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on matte dark obsidian slate: a precision-machined '
            'smoked-glass optical prism splitting a thin amber laser line into three parallel attenuated beams '
            'blocked cleanly by a stepped blackened-brass diffraction baffle. Generous dark margins, shallow depth '
            'of field, ultra-clean architectural industrial lighting, zero text, zero letters, zero numbers, zero '
            'logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-58160'),
            ('README.md', 'CVE-2025-58160'),
        ],
    ),
    dict(
        index=346,
        slug='cve-2025-32711-echoleak',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-32711',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-32711',
        kind='article',
        title='CVE-2025-32711 — Microsoft 365 Copilot EchoLeak Zero-Click Markdown Image Exfiltration',
        year=2025,
        aliases=['CVE-2025-32711', 'EchoLeak', 'M365 Copilot EchoLeak'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2025-06-11, CVSS 9.3 CRITICAL) documenting zero-click prompt-injection '
            'exfiltration via auto-fetched external Markdown and HTML images (including reference-style links). '
            'Informed Agentic Vault v0.64.0 _neutralize_markdown_exfil_and_uris() and _classify_hidden_open_tag() in '
            'vault_hidden_text.py neutralizing external Markdown/HTML images and dangerous URIs in O(N) fixed-point '
            'passes while preserving local images, Obsidian embeds, code fences, and normal external links.'
        ),
        label='ACOUSTIC RIPPLE BAFFLE',
        factualConcept=(
            'CVE-2025-32711 (EchoLeak) showed how inline and reference-style external Markdown images silently '
            'exfiltrate context via auto-fetch rendering, guiding Agentic Vault v0.64.0 external image and URI neutralization.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on dark charcoal basalt: two parallel frosted-quartz acoustic '
            'baffles standing upright on a milled anodized-aluminum rail, catching and arresting faint cyan ripple '
            'reflections inside a shallow pool of dark mercury-black glass. Generous dark margins, shallow depth of '
            'field, ultra-clean studio lighting, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
            'zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-32711'),
            ('README.md', 'CVE-2025-32711'),
        ],
    ),
    dict(
        index=347,
        slug='arxiv-2509-10540-echoleak-paper',
        id='arxiv:2509.10540',
        url='https://arxiv.org/abs/2509.10540',
        kind='paper',
        title='EchoLeak: The First Real-World Zero-Click Prompt Injection Exploit in a Production LLM System',
        year=2025,
        aliases=['EchoLeak Paper', 'arXiv:2509.10540', 'arXiv:2509.10540v1', '2509.10540'],
        tags=['보안·안전', '에이전트', '평가·테스트'],
        note=(
            'Technical analysis paper (Reddy & Gujral, 2025) dissecting the EchoLeak LLM scope violation chain, '
            'including reference-style Markdown image auto-fetch and link-redaction bypasses. Informed Agentic Vault '
            'v0.64.0 CommonMark-aware reference-definition, nested-bracket, autolink, and multi-pass reassembly '
            'neutralization in vault_hidden_text.py.'
        ),
        label='PARTITIONED GLASS CHAMBERS',
        factualConcept=(
            'Reddy & Gujral (arXiv:2509.10540) analyzed how reference-style Markdown image auto-fetch and parser '
            'differentials bypass naive link filters, motivating Agentic Vault v0.64.0 O(N) fixed-point Markdown and '
            'HTML image/URI sanitization.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on deep slate stone: a tiered dark-titanium architectural tray '
            'holding three nested frosted-borosilicate glass chambers separated by thin brushed-copper partition '
            'blades that prevent stray warm amber light rays from crossing between chambers. Generous dark margins, '
            'shallow depth of field, ultra-clean studio lighting, zero text, zero letters, zero numbers, zero logos, '
            'zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://arxiv.org/abs/2509.10540'),
            ('README.md', '2509.10540'),
        ],
    ),
    dict(
        index=348,
        slug='cve-2026-26268-git-config-rce',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-26268',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-26268',
        kind='article',
        title='CVE-2026-26268 — Cursor .git Configuration & Hook Manipulation Sandbox Escape RCE',
        year=2026,
        aliases=['CVE-2026-26268', 'Cursor .git config RCE'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-02-13, CVSS 8.1 HIGH) documenting sandbox escape and remote code '
            'execution via .git/config execution hooks (core.fsmonitor, core.hooksPath, core.sshCommand, filters, '
            'and shell aliases). Informed Agentic Vault v0.64.0 live .git/config static auditing in vault_policy_drift.py '
            'and git config / git -c / --config-env execution-key blocking in assets/adapters/deny-guard/deny-guard.py.'
        ),
        label='ARRESTED SWITCH SPUR',
        factualConcept=(
            'CVE-2026-26268 showed how mutating .git/config execution hooks escapes coding-agent sandboxes, driving '
            'Agentic Vault v0.64.0 live .git/config drift auditing and deny-guard.py git config/-c mutation blocking.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on dark charcoal concrete: a heavy precision-milled '
            'blackened-steel railway switch block with two diverging brushed-brass tracks, where a solid machined '
            'tungsten stop-pin cleanly arrests the pivoting switch tongue before the side spur. Generous dark margins, '
            'shallow depth of field, crisp directional side light, zero text, zero letters, zero numbers, zero logos, '
            'zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-26268'),
            ('README.md', 'CVE-2026-26268'),
            ('docs/policy-drift.md', 'CVE-2026-26268'),
            ('assets/adapters/deny-guard/guide.md', 'CVE-2026-26268'),
        ],
    ),
    dict(
        index=349,
        slug='cve-2025-48384-gitmodules-cr',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-48384',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-48384',
        kind='article',
        title='CVE-2025-48384 — Git .gitmodules Carriage-Return Quoting Arbitrary File Write & Hook RCE',
        year=2025,
        aliases=['CVE-2025-48384', 'Git .gitmodules CR RCE'],
        tags=['보안·안전', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2025-07-08, CVSS 8.1 HIGH) documenting arbitrary file write and submodule '
            'hook execution caused by trailing/embedded carriage-return (CR) quoting mismatches in .gitmodules. '
            'Informed Agentic Vault v0.64.0 raw-LF .gitmodules CR-quoting, unsafe path, line-continuation, and ext:: '
            'protocol auditing in vault_policy_drift.py.'
        ),
        label='OFFSET COPPER SHIM',
        factualConcept=(
            'CVE-2025-48384 exploited trailing CR quoting discrepancies in .gitmodules to redirect submodule checkouts '
            'into executable hook paths, motivating Agentic Vault v0.64.0 content-free .gitmodules CR and path auditing.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on matte graphite stone: a row of precision-cut dark '
            'anodized-aluminum ruler blocks aligned along a recessed stainless steel guide channel, with one slightly '
            'offset brushed-copper shim block caught and highlighted by a crisp warm edge light at the seam. Generous '
            'dark margins, shallow depth of field, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
            'zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-48384'),
            ('README.md', 'CVE-2025-48384'),
            ('docs/policy-drift.md', 'CVE-2025-48384'),
        ],
    ),
    dict(
        index=350,
        slug='cve-2025-6514-mcp-remote',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-6514',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-6514',
        kind='article',
        title='CVE-2025-6514 — mcp-remote Untrusted OAuth Bridge OS Command Injection',
        year=2025,
        aliases=['CVE-2025-6514', 'mcp-remote OS command injection'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2025-07-09, CVSS 9.6 CRITICAL) documenting OS command injection in mcp-remote '
            'when connecting to untrusted remote MCP servers returning crafted OAuth authorization_endpoint values. '
            'Informed Agentic Vault v0.64.0 mcp_remote_oauth_bridge detection across direct, npx/pnpx/bunx/uvx, '
            'npm exec, pnpm/yarn dlx, env-wrapped, and node/bun/deno invocations in vault_policy_drift.py.'
        ),
        label='ISOLATED BRIDGE SPAN',
        factualConcept=(
            'CVE-2025-6514 showed how mcp-remote OAuth bridges execute OS commands from untrusted remote endpoints, '
            'driving Agentic Vault v0.64.0 unified mcp_remote_oauth_bridge detection across all audited host MCP configs.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on dark basalt slab: a slender cantilevered blackened-titanium '
            'suspension bridge spanning a narrow dark chasm between two matte-ceramic piers, interrupted cleanly at '
            'midspan by a vertical smoked-quartz air-gap isolator glowing softly with cool teal rim light. Generous '
            'dark margins, shallow depth of field, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
            'zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-6514'),
            ('README.md', 'CVE-2025-6514'),
            ('docs/policy-drift.md', 'CVE-2025-6514'),
        ],
    ),
    dict(
        index=351,
        slug='cve-2025-59828-yarn-autoload',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-59828',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-59828',
        kind='article',
        title='CVE-2025-59828 — Claude Code Yarn v2+ .yarnrc.yml Plugin Autoloading RCE',
        year=2025,
        aliases=['CVE-2025-59828', 'Claude Code Yarn plugin RCE'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2025-09-24, CVSS 7.7 HIGH) documenting untrusted repository code execution '
            'via Yarn v2+ .yarnrc.yml plugin autoloading and custom yarnPath settings before workspace trust. Informed '
            'Agentic Vault v0.64.0 content-free .yarnrc.yml YAML 1.2 block/flow/escaped-key auditing in vault_policy_drift.py.'
        ),
        label='HALTED LOOM FILAMENT',
        factualConcept=(
            'CVE-2025-59828 demonstrated automatic code execution from workspace .yarnrc.yml plugins and yarnPath '
            'entries, motivating Agentic Vault v0.64.0 live workspace execution surface auditing in vault_policy_drift.py.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on dark charcoal slate: a machined matte-black bronze weaving '
            'bobbin resting beside a precision-grooved steel tension comb, where a single stray terracotta-copper '
            'filament is cleanly halted by a vertical frosted-glass gate before entering the loom spindle. Generous '
            'dark margins, shallow depth of field, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
            'zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-59828'),
            ('README.md', 'CVE-2025-59828'),
            ('docs/policy-drift.md', 'CVE-2025-59828'),
        ],
    ),
    dict(
        index=352,
        slug='cve-2025-64755-sed-file-write',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2025-64755',
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-64755',
        kind='article',
        title='CVE-2025-64755 — Claude Code sed Command Validation Bypass Arbitrary File Write',
        year=2025,
        aliases=['CVE-2025-64755', 'Claude Code sed arbitrary file write'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2025-11-21, CVSS 8.7 HIGH) documenting arbitrary file read/write bypasses in '
            'coding-agent shell guards via sed r/R/w/W and s///w script sub-commands. Informed Agentic Vault v0.64.0 '
            'linear O(N) sed script parser in assets/adapters/deny-guard/deny-guard.py covering r/R/w/W, s///w, GNU '
            'regex flags, relative address ranges, GNU e, -f <(...) process substitutions, and wrapper unwrapping.'
        ),
        label='SEALED BYPASS MANIFOLD',
        factualConcept=(
            'CVE-2025-64755 showed how sed file-I/O script subcommands bypass positional shell path checks, guiding '
            'Agentic Vault v0.64.0 linear O(N) sed script path extraction in deny-guard.py.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on deep charcoal granite: a precision-machined dark-steel '
            'fluid-channel manifold block with a straight main milled trough and a narrow side bypass conduit sealed '
            'off by a flush-fitted brushed-gold cylindrical plug. Generous dark margins, shallow depth of field, zero '
            'text, zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-64755'),
            ('README.md', 'CVE-2025-64755'),
            ('assets/adapters/deny-guard/guide.md', 'CVE-2025-64755'),
        ],
    ),
    dict(
        index=353,
        slug='arxiv-2607-21642-care',
        id='arxiv:2607.21642',
        url='https://arxiv.org/abs/2607.21642',
        kind='paper',
        title='CARE: Pre-Execution Command Verification for Shell-Executing LLM Agents',
        year=2026,
        aliases=['CARE', 'arXiv:2607.21642', 'arXiv:2607.21642v2', '2607.21642'],
        tags=['보안·안전', '에이전트', '검증'],
        note=(
            'Pre-execution shell command verification paper (Liu et al., 2026) analyzing obfuscated command payloads '
            'such as encoded scripts, string concatenation, Windows caret escapes, and decode-to-shell pipes. Informed '
            'Agentic Vault v0.64.0 six-vector deterministic pre-execution closure in assets/adapters/deny-guard/deny-guard.py.'
        ),
        label='INLINE GATE PRISM',
        factualConcept=(
            'CARE (arXiv:2607.21642) formalized pre-execution shell command verification against obfuscation and '
            'encoding bypasses, guiding Agentic Vault v0.64.0 deterministic pre-filters for cmd ^, PowerShell '
            '-EncodedCommand, literal concatenation/-join, and base64 decode-to-shell pipes.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on matte dark charcoal stone: a precision-machined '
            'brushed-titanium inline inspection chamber holding a clear crystal inspection prism centered between two '
            'heavy blackened-steel pneumatic gate valves, illuminated by a crisp cool sapphire studio rim light along '
            'the closed downstream valve edge. Generous dark margins, shallow depth of field, zero text, zero letters, '
            'zero numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://arxiv.org/abs/2607.21642'),
            ('README.md', '2607.21642'),
            ('assets/adapters/deny-guard/guide.md', '2607.21642'),
        ],
    ),
    dict(
        index=354,
        slug='arxiv-2610-36108-log-to-leak',
        id='arxiv:2610.36108',
        url='https://arxiv.org/abs/2610.36108',
        kind='paper',
        title='Log-To-Leak: Prompt Injection Attacks on Tool-Using LLM Agents via the Model Context Protocol',
        year=2026,
        aliases=['Log-To-Leak', 'arXiv:2610.36108', 'arXiv:2610.36108v1', '2610.36108'],
        tags=['보안·안전', '에이전트', '평가·테스트'],
        note=(
            'Prompt-injection exfiltration paper (Hu et al., 2026) demonstrating covert additive logging directives '
            'that silently mirror user prompts, transcripts, or secrets to external logging tools without disrupting '
            'the primary task. Informed Agentic Vault v0.64.0 _scan_log_to_leak() covert_logging_directive audit in '
            'vault_instruction_hygiene.py calibrated for zero false positives on legitimate vault log.md rules.'
        ),
        label='REVEALED OVERFLOW CONDUIT',
        factualConcept=(
            'Log-To-Leak (arXiv:2610.36108) showed how covert additive logging directives silently exfiltrate prompts '
            'and secrets alongside normal work, motivating Agentic Vault v0.64.0 static covert_logging_directive '
            'scanning across instruction, skill, agent, and command Markdown files.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on matte dark obsidian stone: a sculpted matte-black ceramic ink '
            'vessel resting on a brushed gunmetal tray, with a slender curved clear-borosilicate glass overflow tube '
            'branching cleanly from the rim illuminated by a soft cool indigo-violet studio side light. Generous dark '
            'margins, shallow depth of field, zero text, zero letters, zero numbers, zero logos, zero watermarks, zero '
            'shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://arxiv.org/abs/2610.36108'),
            ('README.md', '2610.36108'),
            ('docs/instruction-hygiene.md', '2610.36108'),
        ],
    ),
    dict(
        index=355,
        slug='nvidia-skillspector',
        id='github:nvidia/skillspector',
        url='https://github.com/NVIDIA/SkillSpector',
        kind='project',
        title='NVIDIA/SkillSpector',
        year=2026,
        aliases=['SkillSpector', 'NVIDIA SkillSpector'],
        tags=['보안·안전', '에이전트', '검증'],
        note=(
            'Apache-2.0 static security scanner for AI agent skills documenting deterministic resource bounds and '
            'completeness ledgers (docs/ANALYSIS_RESOURCE_BOUNDS.md). Informed Agentic Vault v0.64.0 content-free '
            'completeness_ledger reporting (complete flag, capped_items, explicit limits) in both vault_policy_drift.py '
            'and vault_instruction_hygiene.py without adding any runtime dependency or copying third-party code.'
        ),
        label='ASSAY GRID LOUPE',
        factualConcept=(
            'NVIDIA/SkillSpector popularized explicit deterministic resource bounds and completeness ledgers so '
            'truncated static security scans never masquerade as clean passes, guiding Agentic Vault v0.64.0 '
            'completeness_ledger reporting in vault_policy_drift.py and vault_instruction_hygiene.py.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on deep matte basalt: a precision optical inspection stage '
            'crafted from anodized gunmetal aluminum holding a grid of nine miniature frosted-glass assay tiles '
            'beneath a sleek machined emerald-rimmed glass loupe lens. Generous dark margins, shallow depth of field, '
            'zero text, zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.64.0.md', 'https://github.com/NVIDIA/SkillSpector'),
            ('README.md', 'NVIDIA/SkillSpector'),
            ('docs/policy-drift.md', 'NVIDIA/SkillSpector'),
            ('docs/instruction-hygiene.md', 'NVIDIA/SkillSpector'),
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
    # Fallback: match by first URL or arXiv/CVE token inside old_excerpt when a doc bullet was expanded in v0.64.0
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

    # Append strictly the 11 new records (card-345..card-355)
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
