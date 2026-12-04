"""Update Agentic Vault snapshot to v0.67.0, repin existing citations, add 12 verified v0.67.0 security/context-rot sources (10 coding-agent CVEs + 2 Context Rot papers), and register dedicated artwork cards."""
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
    version='v0.67.0',
    prior_version='v0.66.0',
    prior_commit='cce68661ded9fa15ae7b258820ce88db974d00a3',
    prefix='https://github.com/Technoetic/agentic-vault/blob/',
)

NEW_SOURCES = [
    dict(
        slug='cve-2026-22708-env-allowlist',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-22708',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-22708',
        extra_keys=[],
        kind='article',
        title='CVE-2026-22708 — Cursor Terminal Tool Allowlist Bypass via Environment Variables',
        year=2026,
        aliases=[
            'CVE-2026-22708',
            'Cursor terminal allowlist bypass via environment variables',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-01-14, CVSS 7.2 HIGH) documenting terminal allowlist bypass in '
            'Cursor (<2.3) via shell builtins and execution-sensitive environment variable manipulation. Informed '
            'Agentic Vault v0.67.0 pure-ASCII assets/adapters/deny-guard/deny-guard.py (engine=0.67.0) blocking '
            'execution-hijack env vars (BASH_ENV, LD_PRELOAD, NODE_OPTIONS, GIT_SSH_COMMAND, CWD PATH, etc.) across '
            'Bash inline prefixes, export/declare/typeset/local/readonly, env/env -S, cmd set, and PowerShell '
            '$env:/Set-Item Env:/[Environment]::SetEnvironmentVariable.'
        ),
        label='SEALED ENVIRONMENT VALVE',
        factualConcept=(
            'CVE-2026-22708 showed how setting execution-sensitive environment variables bypasses coding-agent '
            'terminal allowlists, driving Agentic Vault v0.67.0 deny-guard.py cross-shell env-poisoning gating.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: a precision-machined '
            'blackened-steel and brushed-brass fluid control manifold with a straight central glass conduit passing '
            'cleanly left to right, while an auxiliary angled side injector port is tightly sealed by a heavy chamfered '
            'matte-tungsten blind plug surrounded by a faint warm amber optical glow ring at the closed interlock collar. '
            'Generous dark margins, crisp macro focus, shallow depth of field, centered balanced composition filling '
            'the central 75 percent of the frame. Absolutely zero text, zero letters, zero numbers, zero engravings, '
            'zero logos, zero watermarks, zero screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-22708'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-22708'),
            ('assets/adapters/deny-guard/guide.md', 'CVE-2026-22708'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-22708'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-22708'],
    ),
    dict(
        slug='cve-2026-55607-worktree-escape',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-55607',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-55607',
        extra_keys=[],
        kind='article',
        title='CVE-2026-55607 — Claude Code Sandbox Escape via Git Worktree Path Confusion',
        year=2026,
        aliases=[
            'CVE-2026-55607',
            'Claude Code Git worktree path confusion sandbox escape',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-06-29, CVSS 7.7 HIGH) documenting sandbox escape and unsandboxed '
            'code execution in Claude Code (2.1.38..2.1.163) via git worktree named ".git" and worktrees outside '
            'the sandbox boundary. Informed Agentic Vault v0.67.0 deny-guard.py (engine=0.67.0) blocking git '
            'worktree add targeting .git (including .git./ADS variants and -C .git) as deny and external, dynamic, '
            'or post-cd/env -C targets as ask across Bash and PowerShell.'
        ),
        label='ARRESTED WORKTREE SPUR',
        factualConcept=(
            'CVE-2026-55607 exposed sandbox escape via Git worktree ".git" path confusion and external worktree '
            'navigation, driving Agentic Vault v0.67.0 deny-guard.py git worktree add containment.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal basalt: a precision dark '
            'anodized-aluminum twin-rail branching fixture where the primary straight brushed-steel channel continues '
            'cleanly forward while a diverging secondary side spur rail is mechanically dead-ended by a heavy chamfered '
            'satin-copper stop-block and a vertical translucent crimson-amber optical prism cleanly isolating the main '
            'housing. Generous dark margins, crisp macro focus, shallow depth of field, centered balanced composition '
            'filling the central 75 percent of the frame. Absolutely zero text, zero letters, zero numbers, zero '
            'engravings, zero logos, zero watermarks, zero screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-55607'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-55607'),
            ('assets/adapters/deny-guard/guide.md', 'CVE-2026-55607'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-55607'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-55607'],
    ),
    dict(
        slug='cve-2026-39861-symlink-escape',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-39861',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-39861',
        extra_keys=[],
        kind='article',
        title='CVE-2026-39861 — Claude Code Sandbox Escape via Symlink Following Arbitrary File Write',
        year=2026,
        aliases=[
            'CVE-2026-39861',
            'Claude Code symlink following arbitrary file write',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-04-21, CVSS 7.7 HIGH) documenting arbitrary file write outside the '
            'workspace in Claude Code (<2.1.64) when sandboxed processes create symlinks pointing outside the '
            'workspace. Informed Agentic Vault v0.67.0 deny-guard.py (engine=0.67.0) gating external or dynamic '
            'symlink/junction creation via ln -s, cmd /c mklink, and PowerShell New-Item -ItemType SymbolicLink|Junction '
            'across Bash and PowerShell while allowing safe in-vault relative links.'
        ),
        label='SEVERED LINK CONDUIT',
        factualConcept=(
            'CVE-2026-39861 demonstrated workspace write escapes via external-target symlinks, driving Agentic Vault '
            'v0.67.0 deny-guard.py external/dynamic symlink and junction creation gating.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: two precision dark '
            'matte-ceramic and machined-steel optical bench pedestals separated by a wide clean void; a slender curved '
            'smoked-glass pointer rod emerging from the inner left pedestal terminates flush against a thick vertical '
            'matte-obsidian boundary glass plate with a subtle cool cyan edge highlight before it can bridge across to '
            'the outer right pedestal. Generous dark margins, crisp macro focus, shallow depth of field, centered '
            'balanced composition filling the central 75 percent of the frame. Absolutely zero text, zero letters, zero '
            'numbers, zero engravings, zero logos, zero watermarks, zero screens, zero UI, zero people, zero shields, '
            'zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-39861'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-39861'),
            ('assets/adapters/deny-guard/guide.md', 'CVE-2026-39861'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-39861'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-39861'],
    ),
    dict(
        slug='cve-2026-50549-canonical-fallback',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-50549',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-50549',
        extra_keys=[],
        kind='article',
        title='CVE-2026-50549 — Cursor Desktop Sandbox Escape via Symlink and Failed Path Canonicalization',
        year=2026,
        aliases=[
            'CVE-2026-50549',
            'Cursor Desktop symlink failed path canonicalization escape',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-06-25, CVSS 9.3 CRITICAL) documenting sandbox escape in Cursor Desktop '
            '(<3.0) when path canonicalization fails on symlink targets and falls back open to the raw path. Informed '
            'Agentic Vault v0.67.0 fail-closed Guard._is_outside_vault() and Guard._resolve_git_c_base() in '
            'assets/adapters/deny-guard/deny-guard.py rejecting dynamic, unresolvable, leading-backslash POSIX, and '
            'drive-less Windows root paths instead of falling back to allow.'
        ),
        label='FAIL-CLOSED PATH GAUGE',
        factualConcept=(
            'CVE-2026-50549 showed how fail-open fallback after failed symlink path canonicalization enables critical '
            'sandbox escape, driving Agentic Vault v0.67.0 fail-closed path canonicalization in deny-guard.py.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: a precision '
            'brushed-titanium stepped alignment block and a small clear triangular quartz calibration prism resting '
            'along a narrow dark basalt baseline groove; a short slightly crooked glass rod coming from the left stops '
            'dead flat against the left face of a thick solid vertical satin-brass shutter plate, with completely empty '
            'dark groove on the right side of the brass shutter plate and nothing passing through it. Generous dark '
            'margins, crisp macro focus, shallow depth of field, centered balanced composition filling the central 75 '
            'percent of the frame. Absolutely zero text, zero letters, zero numbers, zero engravings, zero logos, zero '
            'watermarks, zero screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-50549'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-50549'),
            ('assets/adapters/deny-guard/guide.md', 'CVE-2026-50549'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-50549'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-50549'],
    ),
    dict(
        slug='cve-2026-63093-binary-planting',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-63093',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-63093',
        extra_keys=[],
        kind='article',
        title='CVE-2026-63093 — Cursor for Windows RCE via Malicious git.exe in Workspace',
        year=2026,
        aliases=[
            'CVE-2026-63093',
            'Cursor for Windows malicious git.exe binary planting RCE',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-07-17, CVSS 8.7 HIGH) documenting arbitrary code execution in Cursor '
            'for Windows (3.2.16) when a cloned repository plants a malicious git.exe in the workspace root. Informed '
            'two Agentic Vault v0.67.0 defenses: (1) workspace-root PATHEXT binary planting audit '
            '(_scan_workspace_root_binaries -> workspace_binary_planting, bounded by max_root_entries: 2048) in '
            'skills/agentic-vault/scripts/vault_policy_drift.py; and (2) workspace-local shadowed executable gating '
            '(./git.exe, .\\git.cmd, Start-Process, wrapped invocations) in assets/adapters/deny-guard/deny-guard.py.'
        ),
        label='SHADOWED TOOL PLINTH',
        factualConcept=(
            'CVE-2026-63093 exposed Windows workspace binary planting via root git.exe shadowing, driving Agentic Vault '
            'v0.67.0 workspace_binary_planting drift scanning and deny-guard.py local shadowed executable gating.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal basalt: a minimalist recessed '
            'dark anodized-aluminum drafting plinth holding a finely milled brushed-steel master geometric prism '
            'elevated cleanly at center-back, while a near-identical matte-obsidian decoy silhouette block rests '
            'separated in the foreground inside a crisp thin recessed warm-amber ceramic quarantine ring. Generous dark '
            'margins, crisp macro focus, shallow depth of field, centered balanced composition filling the central 75 '
            'percent of the frame. Absolutely zero text, zero letters, zero numbers, zero engravings, zero logos, zero '
            'watermarks, zero screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-63093'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-63093'),
            ('docs/policy-drift.md', 'CVE-2026-63093'),
            ('assets/adapters/deny-guard/guide.md', 'CVE-2026-63093'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-63093'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-63093'],
    ),
    dict(
        slug='cve-2026-30615-windsurf-mcp',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-30615',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-30615',
        extra_keys=[],
        kind='article',
        title='CVE-2026-30615 — Windsurf Prompt Injection Unauthorized Local MCP Configuration Modification',
        year=2026,
        aliases=[
            'CVE-2026-30615',
            'Windsurf local MCP configuration modification prompt injection',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-04-15) documenting prompt-injection-triggered unauthorized modification '
            'of local MCP configuration and malicious server registration in Windsurf (1.9544.26). Informed Agentic '
            'Vault v0.67.0 addition of .windsurf/mcp_config.json to HOST_CONFIG_RELS in '
            'skills/agentic-vault/scripts/vault_policy_drift.py (expanding tracked workspace configs to 10 files with '
            'SHA-256 drift and static MCP security auditing while preserving v0.60.0-v0.66.0 baseline compatibility).'
        ),
        label='PINNED CONFIG CASSETTE',
        factualConcept=(
            'CVE-2026-30615 showed how prompt injection silently mutates Windsurf local MCP configs, driving Agentic '
            'Vault v0.67.0 inclusion of .windsurf/mcp_config.json in vault_policy_drift.py SHA-256 drift auditing.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: a precision-milled '
            'gunmetal-steel and brushed-brass modular configuration cassette seated snugly inside a dark slate docking '
            'cradle, secured symmetrically by two knurled titanium retaining collars and a slim translucent ice-blue '
            'frosted quartz witness bar spanning cleanly across the top seam. Generous dark margins, crisp macro focus, '
            'shallow depth of field, centered balanced composition filling the central 75 percent of the frame. '
            'Absolutely zero text, zero letters, zero numbers, zero engravings, zero logos, zero watermarks, zero '
            'screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-30615'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-30615'),
            ('docs/policy-drift.md', 'CVE-2026-30615'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-30615'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-30615'],
    ),
    dict(
        slug='cve-2026-42856-wildcard-mcp',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-42856',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-42856',
        extra_keys=[],
        kind='article',
        title='CVE-2026-42856 — Network-AI Missing Authentication on MCP HTTP 0.0.0.0 Endpoint',
        year=2026,
        aliases=[
            'CVE-2026-42856',
            'Network-AI unauthenticated MCP HTTP 0.0.0.0 bind',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-05-11, CVSS 8.7 HIGH) documenting unauthenticated privileged JSON-RPC '
            'tools/call execution via default 0.0.0.0 HTTP MCP binding in Network-AI (<5.1.3). Informed Agentic Vault '
            'v0.67.0 _is_wildcard_bind_host() and mcp_wildcard_http_bind detection in '
            'skills/agentic-vault/scripts/vault_policy_drift.py covering 0.0.0.0, ::, [::0], IPv4-mapped IPv6 '
            '[::ffff:0.0.0.0], and schemeless wildcard host:port MCP endpoints.'
        ),
        label='CLOSED WILDCARD APERTURE',
        factualConcept=(
            'CVE-2026-42856 demonstrated unauthenticated privileged tool invocation on wildcard 0.0.0.0 MCP HTTP '
            'binds, driving Agentic Vault v0.67.0 mcp_wildcard_http_bind auditing in vault_policy_drift.py.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal basalt: a heavy machined '
            'blackened-steel circular optical iris diaphragm mounted upright on a dark anodized plinth, its nine '
            'overlapping satin-titanium blades contracted tightly around a pinpoint cool teal glass core so no '
            'omnidirectional light escapes past the matte outer housing ring. Generous dark margins, crisp macro focus, '
            'shallow depth of field, centered balanced composition filling the central 75 percent of the frame. '
            'Absolutely zero text, zero letters, zero numbers, zero engravings, zero logos, zero watermarks, zero '
            'screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-42856'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-42856'),
            ('docs/policy-drift.md', 'CVE-2026-42856'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-42856'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-42856'],
    ),
    dict(
        slug='cve-2026-34742-localhost-rebinding',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-34742',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-34742',
        extra_keys=[],
        kind='article',
        title='CVE-2026-34742 — MCP Go SDK Localhost HTTP/SSE DNS Rebinding Protection Disabled by Default',
        year=2026,
        aliases=[
            'CVE-2026-34742',
            'MCP Go SDK localhost HTTP/SSE DNS rebinding',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-04-02, CVSS 7.6 HIGH) documenting missing default DNS rebinding '
            'protection for unauthenticated localhost HTTP/SSE MCP servers in modelcontextprotocol/go-sdk (<1.4.0). '
            'Informed Agentic Vault v0.67.0 mcp_localhost_http_unauthenticated audit in '
            'skills/agentic-vault/scripts/vault_policy_drift.py flagging explicit http/sse/streamable-http/ws '
            'transports, /sse paths (with query/fragment), ws://, schemeless localhost:<port>, and disabled auth '
            'markers while keeping plain {"url": "http://127.0.0.1:8080/mcp"} zero-FP.'
        ),
        label='LOOPBACK ORIGIN BAFFLE',
        factualConcept=(
            'CVE-2026-34742 exposed DNS rebinding against unauthenticated localhost HTTP/SSE MCP endpoints, driving '
            'Agentic Vault v0.67.0 mcp_localhost_http_unauthenticated detection in vault_policy_drift.py.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: a compact closed '
            'U-shaped satin-copper and smoked-borosilicate glass optical return loop resting on a dark milled stone '
            'cradle, guarded at its entry aperture by a precision slotted deep-sapphire glass baffle ring that cleanly '
            'deflects a faint external silver light ray away from the inner closed loop. Generous dark margins, crisp '
            'macro focus, shallow depth of field, centered balanced composition filling the central 75 percent of the '
            'frame. Absolutely zero text, zero letters, zero numbers, zero engravings, zero logos, zero watermarks, '
            'zero screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-34742'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-34742'),
            ('docs/policy-drift.md', 'CVE-2026-34742'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-34742'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-34742'],
    ),
    dict(
        slug='cve-2026-75130-custom-instructions',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-75130',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-75130',
        extra_keys=[],
        kind='article',
        title='CVE-2026-75130 — Context7 Prompt Injection via Custom AI Instructions',
        year=2026,
        aliases=[
            'CVE-2026-75130',
            'Context7 custom AI instructions prompt injection',
        ],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD vulnerability advisory (2026-08-18, CVSS 6.4 MEDIUM) documenting indirect prompt injection across '
            'connected AI coding agents via poisoned Custom AI Instructions (Context7 <=2.1.2). Informed Agentic Vault '
            'v0.67.0 expansion of read-only skills/agentic-vault/scripts/vault_instruction_hygiene.py to audit '
            'multi-host companion instruction files and directories (GEMINI.md, .github/copilot-instructions.md, '
            '.github/instructions/, .clinerules, .windsurfrules, .windsurf/rules/) with fail-closed type-confusion '
            'checks, full hidden-text/DDIPE/frontmatter/Log-To-Leak/UTF-16 scanning, and companion_instructions_scanned.'
        ),
        label='COMPANION RULE LOUPE',
        factualConcept=(
            'CVE-2026-75130 showed how poisoned custom AI instruction surfaces compromise coding agents, driving '
            'Agentic Vault v0.67.0 multi-host companion instruction auditing in vault_instruction_hygiene.py.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal basalt: four uniform thin '
            'matte-charcoal architectural slate tablets arranged in a neat symmetrical fan arc on a dark stone '
            'worktable, inspected from slightly above by a precision machined brushed-brass and clear crown-glass '
            'jeweler inspection loupe highlighting a single narrow translucent amber glass sliver tucked along the '
            'edge of the third tablet. Generous dark margins, crisp macro focus, shallow depth of field, centered '
            'balanced composition filling the central 75 percent of the frame. Absolutely zero text, zero letters, '
            'zero numbers, zero engravings, zero logos, zero watermarks, zero screens, zero UI, zero people, zero '
            'shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-75130'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-75130'),
            ('docs/instruction-hygiene.md', 'CVE-2026-75130'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-75130'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-75130'],
    ),
    dict(
        slug='cve-2026-86063-plugin-pin',
        id='url:https://nvd.nist.gov/vuln/detail/CVE-2026-86063',
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-86063',
        extra_keys=[],
        kind='article',
        title='CVE-2026-86063 — Claude Code Plugin Hash Pin Bypass',
        year=2026,
        aliases=[
            'CVE-2026-86063',
            'Claude Code plugin hash pin bypass',
        ],
        tags=['보안·안전', '에이전트', '신뢰성', '검증'],
        note=(
            'NVD vulnerability advisory (2026-10-13, CVSS 7.5 HIGH) documenting plugin installation hash-pin bypass '
            'in Claude Code and Claude Desktop (<2.1.179) where git checkout is not verified against the pinned '
            '40-character commit SHA. Informed Agentic Vault v0.67.0 zero-subprocess verify_plugin_sha_pins() '
            '(schema: agentic-vault/plugin-sha-pins/v1), verify-pins --plugins-manifest, and opt-in status '
            '--plugins-manifest in skills/agentic-vault/scripts/vault_install_state.py resolving detached HEAD, '
            'bounded loose symrefs, packed-refs, and linked worktree gitdir:/commondir directly in stdlib Python '
            'with content-free plugin_digest_prefix output.'
        ),
        label='VERIFIED HEAD PIN',
        factualConcept=(
            'CVE-2026-86063 revealed plugin hash-pin bypass when checked-out Git HEAD is never verified against the '
            'pinned 40-char SHA, driving Agentic Vault v0.67.0 zero-subprocess verify-pins in vault_install_state.py.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: a precision-turned '
            'brushed-titanium faceted cylindrical registration dowel seated perfectly flush inside a heavy dark '
            'anodized-aluminum cylindrical master socket, ringed at the flush collar joint by a glowing warm '
            'gold-amber sapphire witness gasket confirming exact mechanical match with zero play. Generous dark '
            'margins, crisp macro focus, shallow depth of field, centered balanced composition filling the central 75 '
            'percent of the frame. Absolutely zero text, zero letters, zero numbers, zero engravings, zero logos, zero '
            'watermarks, zero screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-86063'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-86063'),
            ('docs/release-integrity.md', 'CVE-2026-86063'),
            ('docs/verification/v0.67.0.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-86063'),
        ],
        ref_urls=['https://nvd.nist.gov/vuln/detail/CVE-2026-86063'],
    ),
    dict(
        slug='arxiv-2606-09090-context-rot',
        id='arxiv:2606.09090',
        url='https://arxiv.org/abs/2606.09090',
        extra_keys=[],
        kind='paper',
        title='Context Rot in AI-Assisted Software Development: Repurposing Documentation Consistency for AI Configuration Artifacts (arXiv:2606.09090)',
        year=2026,
        aliases=[
            'arXiv:2606.09090',
            'Context Rot in AI-Assisted Software Development',
            'Treude & Baltes Context Rot',
        ],
        tags=['기억·맥락', '신뢰성', '에이전트', '검증'],
        note=(
            'Treude & Baltes (2026-06-08) analyzing how AI configuration artifacts (CLAUDE.md, AGENTS.md, rules '
            'files) accumulate stale code/script references ("context rot") as repositories evolve, and proposing '
            'automated consistency checks. Informed Agentic Vault v0.67.0 _extract_script_refs() and '
            'stale_script_reference detection in skills/agentic-vault/scripts/vault_instruction_hygiene.py flagging '
            'missing local relative scripts inside inline backtick commands across root, skill, agent, and companion '
            'instructions without duplicating blind_path_reference.'
        ),
        label='STALE SCRIPT DRIFT',
        factualConcept=(
            'Treude & Baltes (arXiv:2606.09090) formalized context rot in persistent AI configuration files, driving '
            'Agentic Vault v0.67.0 stale_script_reference consistency checks in vault_instruction_hygiene.py.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: two parallel '
            'precision-milled matte-steel architectural gauge bars laid horizontally side by side; the lower freshly '
            'machined silver-steel bar has crisp evenly spaced recessed slots while the upper aged patinated-bronze '
            'bar shows visibly misaligned offset notches, with a delicate vertical frosted-glass reference indicator '
            'resting between the mismatched notches. Generous dark margins, crisp macro focus, shallow depth of field, '
            'centered balanced composition filling the central 75 percent of the frame. Absolutely zero text, zero '
            'letters, zero numbers, zero engravings, zero logos, zero watermarks, zero screens, zero UI, zero people, '
            'zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://arxiv.org/abs/2606.09090'),
            ('README.md', 'https://arxiv.org/abs/2606.09090'),
            ('docs/instruction-hygiene.md', '2606.09090'),
            ('docs/verification/v0.67.0.md', 'https://arxiv.org/abs/2606.09090'),
        ],
        ref_urls=['https://arxiv.org/abs/2606.09090'],
    ),
    dict(
        slug='arxiv-2607-17937-skill-rot',
        id='arxiv:2607.17937',
        url='https://arxiv.org/abs/2607.17937',
        extra_keys=[],
        kind='paper',
        title='When and How Context Rot Appears in Coding Agents: A White-Box Study of Agent Skills in Code Auditing (arXiv:2607.17937)',
        year=2026,
        aliases=[
            'arXiv:2607.17937',
            'When and How Context Rot Appears in Coding Agents',
            'Yue Xue Agent Skills Context Rot',
        ],
        tags=['기억·맥락', '신뢰성', '에이전트', '평가·테스트'],
        note=(
            'Yue Xue (2026-07-20, v2 2026-08-01) white-box study of Agent Skills over long tool-using trajectories '
            'showing how procedural instructions degrade via lost requirements, editing drift, and stale artifact '
            'checks. Informed Agentic Vault v0.67.0 skill/command/companion instruction hygiene coverage and '
            'stale_script_reference detection in skills/agentic-vault/scripts/vault_instruction_hygiene.py.'
        ),
        label='TRAJECTORY CHECK DECAY',
        factualConcept=(
            'Yue Xue (arXiv:2607.17937) studied how Agent Skills lose procedural requirements and drift over long '
            'trajectories, informing Agentic Vault v0.67.0 stale script and companion instruction hygiene checks.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio product photography on deep matte charcoal slate: a linear row of six '
            'small upright smoked-glass optical checkpoint plates mounted along a slender dark anodized-aluminum bench '
            'rail viewed in gentle three-quarter perspective; a crisp cool turquoise light beam passes sharply through '
            'the first two clear glass plates, subtly softens across two lightly frosted middle plates, and sharpens '
            'again through a precision brass-rimmed convex optical lens at the final plate. Generous dark margins, '
            'crisp macro focus, shallow depth of field, centered balanced composition filling the central 75 percent '
            'of the frame. Absolutely zero text, zero letters, zero numbers, zero engravings, zero logos, zero '
            'watermarks, zero screens, zero UI, zero people, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.67.0.md', 'https://arxiv.org/abs/2607.17937'),
            ('README.md', 'https://arxiv.org/abs/2607.17937'),
            ('docs/instruction-hygiene.md', '2607.17937'),
            ('docs/verification/v0.67.0.md', 'https://arxiv.org/abs/2607.17937'),
        ],
        ref_urls=['https://arxiv.org/abs/2607.17937'],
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
    cards_by_slug = {c['slug']: c for c in cards_meta['cards']}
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

    # Append strictly the 12 new records
    next_index = max(a['index'] for a in artwork['assets']) + 1
    for offset, item in enumerate(NEW_SOURCES):
        meta = cards_by_slug[item['slug']]
        card_idx = next_index + offset
        if meta['index'] != card_idx:
            raise ValueError(f'Index mismatch for {item["slug"]}: meta={meta["index"]} expected={card_idx}')
        output_rel = f"media/cards/card-{card_idx}-{item['slug']}.webp"
        card_path = ROOT / output_rel
        if not card_path.is_file():
            raise ValueError(f'Missing rendered card image: {card_path}')
        card_bytes = card_path.read_bytes()
        card_sha = hashlib.sha256(card_bytes).hexdigest()
        assert card_sha == meta['sha256'], f'Card SHA mismatch for {output_rel}'
        ev_urls = new_ev_by_id[item['id']]
        artwork['assets'].append(dict(
            index=card_idx,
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
        card_index_range=[next_index, next_index + len(NEW_SOURCES) - 1],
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
