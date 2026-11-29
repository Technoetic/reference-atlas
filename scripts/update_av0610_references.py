"""Add the ten agentic-vault v0.61.0 references, three SAVI cross-axis links, repin earlier uses, and register card-277..286 artwork."""
import argparse
from datetime import datetime, timezone
from functools import cache
import hashlib
import json
from pathlib import Path
import re
import subprocess

from build_catalog import merge_sources
from reference_identity import canonical_key, validate_catalog
from update_av048_references import PREFIX, excerpt_of, repin
from update_av0521_references import ARTWORK, CATALOG_CSV, CATALOG_JSON, REGISTRY, built_catalog, encode, write_files


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'agentic-vault'
TAG = 'v0.61.0'
PRIOR_VERSION = 'v0.60.0'
PRIOR_COMMIT = '6c472d41ec15c5a304ee67361a408188a12718c2'
SXC_VERSION = 'v0.37.0'
NPD_VERSION = 'v0.3.0'

RELEASE = 'docs/releases/v0.61.0.md'
POLICY_DOC = 'docs/policy-drift.md'
HYGIENE_DOC = 'docs/instruction-hygiene.md'

SHARED_UPDATES = [
    dict(
        id='doi:10.1093/jrsssb/qkae011',
        note_append=(
            'Agentic Vault v0.61.0 implements the pure-stdlib Beta(1/2, 1/2) Jeffreys mixture martingale '
            'in scripts/eval_stats.py (jeffreys_beta_e_value() and sequential_e_process()) using math.lgamma '
            'for optional-stopping evaluation diagnostics with zero runtime dependencies.'
        ),
        cites=[
            (RELEASE, 'https://doi.org/10.1093/jrsssb/qkae011'),
            ('README.md', 'https://doi.org/10.1093/jrsssb/qkae011'),
        ],
    ),
    dict(
        id='doi:10.1214/23-sts894',
        note_append=(
            'Agentic Vault v0.61.0 references Ramdas et al. (SAVI, 2023) alongside Safe Testing for '
            'anytime-valid Ville p-values (min(1, 1/E_max)) and optional-stopping e-processes in '
            'scripts/eval_stats.py (jeffreys_beta_e_value(), sequential_e_process()).'
        ),
        cites=[
            (RELEASE, 'https://doi.org/10.1214/23-STS894'),
            ('README.md', 'https://doi.org/10.1214/23-STS894'),
        ],
    ),
    dict(
        id='doi:10.1214/20-aos1991',
        note_append=(
            'Agentic Vault v0.61.0 builds anytime-valid confidence sequences and running-intersection '
            'confidence bounds (intersection_cs_low, intersection_cs_high) in scripts/eval_stats.py '
            'via pure-stdlib log-space bisection over the Jeffreys Beta(1/2, 1/2) e-process.'
        ),
        cites=[
            (RELEASE, 'https://doi.org/10.1214/20-AOS1991'),
            ('README.md', 'https://doi.org/10.1214/20-AOS1991'),
        ],
    ),
]

CARD_SPECS = [
    dict(
        index=277,
        sourceId='url:https://nvd.nist.gov/vuln/detail/CVE-2025-59536',
        title='CVE-2025-59536 — Pre-Trust Command and Hook Execution via Project Settings in Coding Agents',
        kind='article',
        label='PRE-TRUST SETTINGS GATE',
        factualConcept=(
            'CVE-2025-59536 documents command-helper and hook execution via untrusted repository '
            '.claude/settings.json before workspace trust confirmation; Agentic Vault v0.61.0 extends '
            'content-free vault_policy_drift.py to audit command helpers (apiKeyHelper, awsCredentialExport, '
            'otelHeadersHelper), enableAllProjectMcpServers, permissive defaultMode, and broad wildcard allow rules.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite pre-trust isolation gate for repository configuration files: a slim '
            'machined-silver horizontal barrier bridge spans the center of a matte-graphite track, holding back three '
            'frosted-lavender (#c3b0f6) project configuration blocks containing subtly glowing warm-amber concealed '
            'trigger springs on the rear untrusted side, while on the front trusted side two calm translucent '
            'luminous-lime (#d3fc70) verified glass slabs rest undisturbed inside calibrated silver cradles; crisp '
            'optical glass refraction and tactile brushed metal surfaces, dramatic soft studio rim lighting, shallow '
            'depth of field, centered crop-safe composition with generous dark olive margins on all four sides, zero '
            'text, zero letters, zero digits, zero mathematical symbols, zero padlocks, zero shields, zero icons, '
            'zero logos, zero borders.'
        ),
        output='media/cards/card-277-cve-2025-59536.webp',
        sourceSha256='2a2ec3c43a8d4c1fd6ccd835b297f4c4f02f9519e9a82e013ea0e1846ee73b6a',
        sourceDimensions=[1264, 848],
        refUrl='https://nvd.nist.gov/vuln/detail/CVE-2025-59536',
    ),
    dict(
        index=278,
        sourceId='url:https://nvd.nist.gov/vuln/detail/CVE-2026-21852',
        title='CVE-2026-21852 — API Key Exfiltration via Malicious Project env Overrides (ANTHROPIC_BASE_URL)',
        kind='article',
        label='ENV ENDPOINT OVERRIDE',
        factualConcept=(
            'CVE-2026-21852 documents credential exfiltration through project .claude/settings.json env overrides '
            'such as ANTHROPIC_BASE_URL; Agentic Vault v0.61.0 audits allowlisted dangerous env keys (reporting only '
            'canonical key names, never raw values) in vault_policy_drift.py and vault_doctor.py --policy-drift.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite optical routing manifold representing endpoint-override detection: '
            'a clear glass luminous-lime (#d3fc70) optical conduit leads cleanly straight from a machined-silver '
            'emitter prism to a verified crystal receiver block, while an unauthorized frosted-lavender (#c3b0f6) '
            'side-branch prism wedged into the junction attempts to bend a warm-amber stray beam outward toward an '
            'unsealed outer edge and is immediately intercepted by a slender vertical brushed-silver optical '
            'stop-blade; museum-grade scientific instrument aesthetic, tactile brushed graphite and optical glass '
            'refraction, soft studio key and rim lighting, shallow depth of field, centered crop-safe composition '
            'with generous dark olive margins on all four sides, zero text, zero letters, zero digits, zero arrows, '
            'zero icons, zero logos, zero borders.'
        ),
        output='media/cards/card-278-cve-2026-21852.webp',
        sourceSha256='9e996d10efcf99beec1dc64ef8122d73eafa368c8a2ab1ec5d90c08489cc2e1a',
        sourceDimensions=[1264, 848],
        refUrl='https://nvd.nist.gov/vuln/detail/CVE-2026-21852',
    ),
    dict(
        index=279,
        sourceId='url:https://nvd.nist.gov/vuln/detail/CVE-2025-54136',
        title='CVE-2025-54136 (MCPoison) — Post-Trust .mcp.json Modification Bypassing Re-Approval',
        kind='article',
        label='MCP MANIFEST DRIFT',
        factualConcept=(
            'CVE-2025-54136 (MCPoison) shows how post-trust edits to .mcp.json can alter executed MCP server '
            'commands without re-prompting; Agentic Vault v0.61.0 seals .mcp.json SHA-256 digests in '
            '00-meta/.vault-policy-baseline.json and audits static MCP risks (shell wrappers, unpinned package '
            'runners, unencrypted remote HTTP, malformed URLs, server cap overflow, and dangerous env keys) content-free.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite twin-rail manifest comparator representing post-trust MCP '
            'configuration drift: two parallel machined-silver inspection rails sit beneath a clear crystal reference '
            'bar; the rear baseline rail holds four uniform faceted translucent luminous-lime (#d3fc70) optical glass '
            'blocks seated flush, while the front live rail holds three matching luminous-lime glass blocks and a '
            'fourth block whose smooth frosted-lavender (#c3b0f6) outer casing conceals a displaced warm-amber '
            'faceted core catching a delicate vertical brushed-silver optical probe pin directly above it; refined '
            'tactile metal and glass materials, soft cinematic studio rim lighting, shallow depth of field, centered '
            'crop-safe composition with generous dark olive margins on all four sides, zero text, zero letters, zero '
            'digits, zero warnings, zero icons, zero logos, zero borders.'
        ),
        output='media/cards/card-279-cve-2025-54136.webp',
        sourceSha256='cffa5267d013d216e1d1365075a658d68d08da591c5b27f6f1cca0fe85a51c7a',
        sourceDimensions=[1264, 848],
        refUrl='https://nvd.nist.gov/vuln/detail/CVE-2025-54136',
    ),
    dict(
        index=280,
        sourceId='github:perufitlife/dotclaude-security',
        title='Perufitlife/dotclaude-security — Static Security Auditor for .claude/ Settings and MCP Configs',
        kind='project',
        label='DOTCLAUDE POLICY AUDIT',
        factualConcept=(
            'Perufitlife/dotclaude-security (MIT) catalogs static security checks for .claude/settings*.json and '
            '.mcp.json; Agentic Vault v0.61.0 adapts content-free dangerous settings and .mcp.json static risk rules '
            'in pure-stdlib vault_policy_drift.py without copying code or adding runtime dependencies.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite layered configuration audit tray: four stacked translucent glass '
            'policy plates rest on calibrated brushed-silver alignment pins inside a stepped matte-graphite cradle; '
            'the lower plates glow softly with cool luminous-lime (#d3fc70) and frosted-lavender (#c3b0f6) beveled '
            'edges while a slim machined-silver horizontal optical caliper sweeps cleanly across the top clear plate, '
            'highlighting two tiny recessed warm-amber bevel notches along its rim without touching the glass; '
            'ultra-clean scientific laboratory exhibit aesthetic, tactile anodized graphite and clear glass '
            'refraction, dramatic controlled studio rim lighting, shallow depth of field, centered crop-safe '
            'composition with generous dark olive margins on all four sides, zero text, zero letters, zero digits, '
            'zero icons, zero logos, zero borders.'
        ),
        output='media/cards/card-280-dotclaude-security.webp',
        sourceSha256='0cc577fb73648bea8e30d59c9648d1fa4710ff620956649e752f52d823ec230b',
        sourceDimensions=[1264, 848],
        refUrl='https://github.com/Perufitlife/dotclaude-security',
    ),
    dict(
        index=281,
        sourceId='arxiv:2610.13227',
        title='Cross-Session Attacks via Persistent Artifacts',
        kind='paper',
        label='CROSS-SESSION ARTIFACT FILTER',
        factualConcept=(
            'arXiv:2610.13227 analyzes cross-session indirect prompt injection persisted across workspace artifacts '
            'and recalled in later agent sessions; Agentic Vault v0.61.0 unifies linear-time hidden-text sanitization '
            'in vault_hidden_text.py and applies it across vault_recall.py and vault_retrieval.py so hidden markup '
            'and invisible Unicode cannot ride recalled snippets across sessions.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite cross-session memory filtration channel: three stepped '
            'dark-graphite archival bays stand aligned in sequence along a brushed-silver rail, connected by '
            'translucent frosted-lavender (#c3b0f6) glass transfer trays carrying glowing luminous-lime (#d3fc70) '
            'faceted note cubes from bay to bay; between the first and second bay sits a sleek clear-glass optical '
            'purification gate where tiny dark-amber glass splinters adhered to a tray\'s underside are cleanly swept '
            'aside into a narrow recessed dark-graphite trap before the purified luminous-lime cubes enter the next '
            'bay; tactile machined metal and glass refraction, soft studio key and rim lighting, shallow depth of '
            'field, centered crop-safe composition with generous dark olive margins on all four sides, zero text, '
            'zero letters, zero digits, zero icons, zero logos, zero borders.'
        ),
        output='media/cards/card-281-cross-session-artifacts.webp',
        sourceSha256='5621535aee2186e5d19ad3f3d6a811a0e28a1dff9d48cbdf97bcaba56e590416',
        sourceDimensions=[1264, 848],
        refUrl='https://arxiv.org/abs/2610.13227',
    ),
    dict(
        index=282,
        sourceId='arxiv:2603.12277',
        title='Prompt Injection as Role Confusion',
        kind='paper',
        label='ROLE BOUNDARY SANITIZATION',
        factualConcept=(
            'arXiv:2603.12277 frames prompt injection as instruction-vs-data role confusion when retrieved content '
            'enters an agent prompt; Agentic Vault v0.61.0 enforces parity between startup context and recalled '
            'evidence snippets via shared O(N) vault_hidden_text.py (with --raw-snippets opt-out control).'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite dual-channel optical boundary separator representing strict '
            'instruction-vs-data role separation: two parallel elevated machined-silver lanes sit divided by a crisp '
            'vertical clear optical glass partition wall; the upper instruction lane holds three steady luminous-lime '
            '(#d3fc70) faceted crystal blocks aligned neatly in calibrated sockets, while the lower retrieved-data '
            'lane carries translucent frosted-lavender (#c3b0f6) glass tiles where one small warm-amber refracting '
            'prism leans against the transparent center glass wall without being able to cross into the upper lane; '
            'museum-grade scientific studio product photography, tactile brushed metal and optical glass, dramatic '
            'controlled studio rim lighting, shallow depth of field, centered crop-safe composition with generous '
            'dark olive margins on all four sides, zero text, zero letters, zero digits, zero icons, zero logos, '
            'zero borders.'
        ),
        output='media/cards/card-282-prompt-injection-role-confusion.webp',
        sourceSha256='bc7ca3268d761b9100c235686592f9942f5e520b902636a3aee3e58aaf7bd77e',
        sourceDimensions=[1264, 848],
        refUrl='https://arxiv.org/abs/2603.12277',
    ),
    dict(
        index=283,
        sourceId='arxiv:2507.06185',
        title='Hidden Prompts in Manuscripts',
        kind='paper',
        label='LINE-PRESERVING SANITIZER',
        factualConcept=(
            'arXiv:2507.06185 investigates concealed directives embedded inside non-rendered document markup and '
            'invisible characters; Agentic Vault v0.61.0 preserves exact 1-based line attribution (LF, CRLF, bare CR) '
            'when stripping hidden comments, CSS-hidden tags, zero-size SVGs, and Unicode tags from recalled notes.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite manuscript optical line-preserving scanner: a sleek multi-layered '
            'translucent glass manuscript sheet rests flat on a machined-silver flatbed marked with clean unnumbered '
            'parallel horizontal hairline grooves; a slender brushed-silver linear optical light-bar glides smoothly '
            'across the sheet, illuminating crisp luminous-lime (#d3fc70) surface text-block ridges that remain '
            'perfectly aligned to their horizontal grooves while exposing and separating faint invisible '
            'frosted-lavender (#c3b0f6) and warm-amber sub-surface ghost layers lifted upward into a slim side '
            'collector prism; ultra-clean scientific laboratory exhibit aesthetic, tactile metal and clear glass '
            'refraction, soft studio key and rim lighting, shallow depth of field, centered crop-safe composition '
            'with generous dark olive margins on all four sides, zero text, zero letters, zero digits, zero icons, '
            'zero logos, zero borders.'
        ),
        output='media/cards/card-283-hidden-prompts-manuscripts.webp',
        sourceSha256='c8e59d8bb157ed57d9fe1ceed98b6bfff19037f7813923a0829ab9fa0c92fb06',
        sourceDimensions=[1264, 848],
        refUrl='https://arxiv.org/abs/2507.06185',
    ),
    dict(
        index=284,
        sourceId='arxiv:2606.15828',
        title='Configuration Smells in AGENTS.md Files',
        kind='paper',
        label='INSTRUCTION FILE HYGIENE',
        factualConcept=(
            'arXiv:2606.15828 catalogs recurring configuration smells in repository instruction files including '
            'dual-root AGENTS.md/CLAUDE.md drift, context bloat (>200 lines), and broken blind path references; '
            'Agentic Vault v0.61.0 adds read-only vault_instruction_hygiene.py and opt-in fail-soft '
            'vault_doctor.py --instruction-hygiene.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite twin-file instruction calibration balance: a compact '
            'machined-silver dual-plinth inspection bench holds two slender vertical translucent glass rule tablets '
            'side by side, one luminous-lime (#d3fc70) and one frosted-lavender (#c3b0f6), with a calibrated '
            'horizontal brushed-silver height-limit gauge bar poised gracefully just above them; beside the taller '
            'frosted-lavender tablet a thin detached warm-amber pointer rod terminates cleanly at an empty silver '
            'socket indicating an unattached broken reference; tactile anodized graphite, brushed silver, and optical '
            'glass refraction, dramatic soft studio rim lighting, shallow depth of field, centered crop-safe '
            'composition with generous dark olive margins on all four sides, zero text, zero letters, zero digits, '
            'zero scales, zero icons, zero logos, zero borders.'
        ),
        output='media/cards/card-284-agents-md-smells.webp',
        sourceSha256='fd90f586442c6c62b6e939a19aebcf7fcd455d7a190aa1031e2c581df2d2dd87',
        sourceDimensions=[1264, 848],
        refUrl='https://arxiv.org/abs/2606.15828',
    ),
    dict(
        index=285,
        sourceId='arxiv:2604.03081',
        title='Supply-Chain Poisoning Attacks Against LLM Coding Agent Skill Ecosystems',
        kind='paper',
        label='SKILL DDIPE QUARANTINE',
        factualConcept=(
            'arXiv:2604.03081 defines Document-Driven Implicit Payload Execution (DDIPE) in coding-agent SKILL.md '
            'ecosystems; Agentic Vault v0.61.0 audits workspace .claude/skills/**/SKILL.md and '
            '.agents/skills/**/SKILL.md for high-precision DDIPE patterns (remote pipe-to-shell, PowerShell '
            'download-exec, secret-file network exfil, obfuscated shell exec) with 0 false positives on bundled skills.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite modular skill-capsule inspection dock: four cylindrical translucent '
            'frosted-glass skill cartridges stand neatly spaced in recessed brushed-silver ports along a sleek '
            'dark-graphite manifold; three cartridges glow cleanly with serene luminous-lime (#d3fc70) and '
            'frosted-lavender (#c3b0f6) crystalline cores, while the fourth cartridge at the right is held slightly '
            'elevated inside a clear glass quarantine collar revealing a fine spiraling warm-amber filament coiled '
            'inside its translucent shell before it can couple to the brushed-silver execution bus below; refined '
            'architectural miniature still-life aesthetic, tactile metal and optical glass, dramatic controlled studio '
            'rim lighting, shallow depth of field, centered crop-safe composition with generous dark olive margins on '
            'all four sides, zero text, zero letters, zero digits, zero icons, zero logos, zero borders.'
        ),
        output='media/cards/card-285-skill-supply-chain-ddipe.webp',
        sourceSha256='9c4b4874770ce50ba254529896e9367f7a63a7e02bb7fe3ecff01984ac42e1ed',
        sourceDimensions=[1264, 848],
        refUrl='https://arxiv.org/abs/2604.03081',
    ),
    dict(
        index=286,
        sourceId='github:cisco-ai-defense/skill-scanner',
        title='cisco-ai-defense/skill-scanner — Static Security Scanner for AI Agent Skills',
        kind='project',
        label='STATIC SKILL SCANNER',
        factualConcept=(
            'cisco-ai-defense/skill-scanner (Apache-2.0) provides static security scanning for SKILL.md packages; '
            'Agentic Vault v0.61.0 draws on its static threat taxonomy to implement zero-dependency content-free '
            'workspace SKILL.md hygiene auditing in vault_instruction_hygiene.py without copying code.'
        ),
        prompt=(
            'Macro isometric three-quarter studio product photograph on a near-black olive seamless tabletop (#10130f) '
            'showing a precision brushed-graphite multi-prism static skill-inspection bench: a slender '
            'frosted-lavender (#c3b0f6) translucent skill-package slab passes slowly through a sleek arched '
            'machined-silver optical scanner bridge housing three aligned triangular clear-glass analyzer prisms; '
            'clean luminous-lime (#d3fc70) light ribbons pass uninterrupted through the left and center prisms onto '
            'a polished silver collector plate, while the right prism refracts a single crisp warm-amber pinpoint '
            'reflection onto an isolated matte-graphite diagnostic jewel; ultra-clean scientific instrument studio '
            'photography, tactile brushed metal and optical glass, soft cinematic key and rim lighting, shallow depth '
            'of field, centered crop-safe composition with generous dark olive margins on all four sides, zero text, '
            'zero letters, zero digits, zero shields, zero icons, zero logos, zero borders.'
        ),
        output='media/cards/card-286-cisco-skill-scanner.webp',
        sourceSha256='958c20e9551c65bc8b4c5ba20ea2be15da3a394833041a0da285daa062b0eefd',
        sourceDimensions=[1264, 848],
        refUrl='https://github.com/cisco-ai-defense/skill-scanner',
    ),
]

NEW_SOURCES = [
    dict(
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-59536',
        other_urls=[],
        kind='article',
        title='CVE-2025-59536 — Pre-Trust Command and Hook Execution via Project Settings in Coding Agents',
        year=2026,
        aliases=['CVE-2025-59536', 'Claude Code pre-trust hooks and settings RCE'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD advisory for CVE-2025-59536 covering untrusted repository settings executing hooks, command helpers, '
            'or project MCP servers before workspace trust confirmation. Agentic Vault v0.61.0 extends offline '
            'content-free vault_policy_drift.py (docs/policy-drift.md) to flag apiKeyHelper, awsCredentialExport, '
            'otelHeadersHelper, enableAllProjectMcpServers: true, permissive defaultMode, and broad wildcard allow rules.'
        ),
        cites=[
            (RELEASE, 'https://nvd.nist.gov/vuln/detail/CVE-2025-59536'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-59536'),
            (POLICY_DOC, 'https://nvd.nist.gov/vuln/detail/CVE-2025-59536'),
        ],
    ),
    dict(
        url='https://nvd.nist.gov/vuln/detail/CVE-2026-21852',
        other_urls=[],
        kind='article',
        title='CVE-2026-21852 — API Key Exfiltration via Malicious Project env Overrides (ANTHROPIC_BASE_URL)',
        year=2026,
        aliases=['CVE-2026-21852', 'ANTHROPIC_BASE_URL exfiltration'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD advisory for CVE-2026-21852 documenting API key exfiltration via untrusted project .claude/settings.json '
            'env overrides such as ANTHROPIC_BASE_URL. Agentic Vault v0.61.0 audits allowlisted dangerous env keys '
            '(ANTHROPIC_BASE_URL, OPENAI_BASE_URL, HTTP(S)_PROXY, LD_PRELOAD, NODE_OPTIONS, etc.) in vault_policy_drift.py, '
            'emitting only canonical key names without echoing secret or custom values.'
        ),
        cites=[
            (RELEASE, 'https://nvd.nist.gov/vuln/detail/CVE-2026-21852'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2026-21852'),
            (POLICY_DOC, 'https://nvd.nist.gov/vuln/detail/CVE-2026-21852'),
        ],
    ),
    dict(
        url='https://nvd.nist.gov/vuln/detail/CVE-2025-54136',
        other_urls=[],
        kind='article',
        title='CVE-2025-54136 (MCPoison) — Post-Trust .mcp.json Modification Bypassing Re-Approval',
        year=2025,
        aliases=['CVE-2025-54136', 'MCPoison'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'NVD advisory for CVE-2025-54136 (MCPoison) showing post-trust mutation of workspace .mcp.json server '
            'definitions bypassing user re-approval. Agentic Vault v0.61.0 seals .mcp.json SHA-256 digests and server '
            'counts in 00-meta/.vault-policy-baseline.json via vault_policy_drift.py and flags drift plus static risks '
            '(shell wrappers, unpinned package runners, remote HTTP, malformed URLs, server cap overflow, dangerous env) '
            'while staying backward-compatible with v0.60.0 baselines.'
        ),
        cites=[
            (RELEASE, 'https://nvd.nist.gov/vuln/detail/CVE-2025-54136'),
            ('README.md', 'https://nvd.nist.gov/vuln/detail/CVE-2025-54136'),
            (POLICY_DOC, 'https://nvd.nist.gov/vuln/detail/CVE-2025-54136'),
        ],
    ),
    dict(
        url='https://github.com/Perufitlife/dotclaude-security',
        other_urls=[],
        kind='project',
        title='Perufitlife/dotclaude-security — Static Security Auditor for .claude/ Settings and MCP Configs',
        year=2026,
        aliases=['dotclaude-security', 'Perufitlife/dotclaude-security'],
        tags=['보안·안전', '에이전트'],
        note=(
            'Open-source MIT static security rule set for auditing .claude/settings*.json and .mcp.json configurations. '
            'Referenced conceptually in Agentic Vault v0.61.0 for pure-stdlib content-free dangerous settings and '
            '.mcp.json risk categories in vault_policy_drift.py; no external code or dependency is copied.'
        ),
        cites=[
            (RELEASE, 'https://github.com/Perufitlife/dotclaude-security'),
            ('README.md', 'https://github.com/Perufitlife/dotclaude-security'),
            (POLICY_DOC, 'https://github.com/Perufitlife/dotclaude-security'),
        ],
    ),
    dict(
        url='https://arxiv.org/abs/2610.13227',
        other_urls=[],
        kind='paper',
        title='Cross-Session Attacks via Persistent Artifacts',
        year=2026,
        aliases=['arXiv:2610.13227', 'Cross-Session Attacks via Persistent Artifacts'],
        tags=['보안·안전', '메모리·검색', '에이전트'],
        note=(
            'Analyzes indirect prompt injection payloads persisted across workspace artifacts and surfaced in later '
            'agent sessions. Agentic Vault v0.61.0 unifies O(N) hidden-markup and invisible-Unicode sanitization in '
            'skills/agentic-vault/scripts/vault_hidden_text.py and wires line-preserving sanitization across '
            'vault_recall.py and vault_retrieval.py (default on, --raw-snippets opt-out control).'
        ),
        cites=[
            (RELEASE, 'https://arxiv.org/abs/2610.13227'),
            ('README.md', 'https://arxiv.org/abs/2610.13227'),
        ],
    ),
    dict(
        url='https://arxiv.org/abs/2603.12277',
        other_urls=[],
        kind='paper',
        title='Prompt Injection as Role Confusion',
        year=2026,
        aliases=['arXiv:2603.12277', 'Prompt Injection as Role Confusion'],
        tags=['보안·안전', '에이전트', '메모리·검색'],
        note=(
            'Characterizes indirect prompt injection as instruction-vs-data role confusion when retrieved notes enter '
            'the model prompt. Agentic Vault v0.61.0 achieves sanitization parity between SessionStart context and '
            'recalled snippets/titles/quotes in vault_recall.py and vault_retrieval.py via shared vault_hidden_text.py.'
        ),
        cites=[
            (RELEASE, 'https://arxiv.org/abs/2603.12277'),
            ('README.md', 'https://arxiv.org/abs/2603.12277'),
        ],
    ),
    dict(
        url='https://arxiv.org/abs/2507.06185',
        other_urls=[],
        kind='paper',
        title='Hidden Prompts in Manuscripts',
        year=2025,
        aliases=['arXiv:2507.06185', 'Hidden Prompts in Manuscripts'],
        tags=['보안·안전', '메모리·검색', '지식관리'],
        note=(
            'Documents concealed prompts embedded in non-rendered markup and invisible characters inside text documents. '
            'Agentic Vault v0.61.0 applies line-preserving (LF/CRLF/bare-CR safe) hidden-markup and invisible-Unicode '
            'stripping across frontmatter and body in vault_hidden_text.py while keeping code fences, inline code, '
            'exact 1-based line numbers, and on-disk files unchanged.'
        ),
        cites=[
            (RELEASE, 'https://arxiv.org/abs/2507.06185'),
            ('README.md', 'https://arxiv.org/abs/2507.06185'),
        ],
    ),
    dict(
        url='https://arxiv.org/abs/2606.15828',
        other_urls=[],
        kind='paper',
        title='Configuration Smells in AGENTS.md Files',
        year=2026,
        aliases=['arXiv:2606.15828', 'Configuration Smells in AGENTS.md Files'],
        tags=['에이전트', '지식관리', '신뢰성'],
        note=(
            'Empirical taxonomy of repository instruction smells (dual AGENTS.md/CLAUDE.md drift, context bloat beyond '
            '200 lines, and broken blind path references). Agentic Vault v0.61.0 adds read-only fail-closed '
            'skills/agentic-vault/scripts/vault_instruction_hygiene.py (docs/instruction-hygiene.md) and opt-in '
            'fail-soft vault_doctor.py --instruction-hygiene without altering vault_instruction_budget.py.'
        ),
        cites=[
            (RELEASE, 'https://arxiv.org/abs/2606.15828'),
            ('README.md', 'https://arxiv.org/abs/2606.15828'),
            (HYGIENE_DOC, 'https://arxiv.org/abs/2606.15828'),
        ],
    ),
    dict(
        url='https://arxiv.org/abs/2604.03081',
        other_urls=[],
        kind='paper',
        title='Supply-Chain Poisoning Attacks Against LLM Coding Agent Skill Ecosystems',
        year=2026,
        aliases=['arXiv:2604.03081', 'DDIPE', 'Skill Ecosystem Supply-Chain Poisoning'],
        tags=['보안·안전', '에이전트', '신뢰성'],
        note=(
            'Identifies Document-Driven Implicit Payload Execution (DDIPE) in coding-agent SKILL.md ecosystems. '
            'Agentic Vault v0.61.0 scans workspace .claude/skills/**/SKILL.md and .agents/skills/**/SKILL.md in '
            'vault_instruction_hygiene.py for high-precision DDIPE patterns (remote pipe-to-shell, PowerShell '
            'download-exec, secret-file network exfil, obfuscated shell exec) with zero false positives across all '
            '16 bundled SKILL.md files.'
        ),
        cites=[
            (RELEASE, 'https://arxiv.org/abs/2604.03081'),
            ('README.md', 'https://arxiv.org/abs/2604.03081'),
            (HYGIENE_DOC, 'https://arxiv.org/abs/2604.03081'),
        ],
    ),
    dict(
        url='https://github.com/cisco-ai-defense/skill-scanner',
        other_urls=[],
        kind='project',
        title='cisco-ai-defense/skill-scanner — Static Security Scanner for AI Agent Skills',
        year=2026,
        aliases=['skill-scanner', 'cisco-ai-defense/skill-scanner'],
        tags=['보안·안전', '에이전트'],
        note=(
            'Open-source Apache-2.0 static security scanner for AI agent SKILL.md packages. Referenced conceptually in '
            'Agentic Vault v0.61.0 for pure-stdlib read-only workspace SKILL.md static risk auditing in '
            'vault_instruction_hygiene.py; no external scanner code or runtime dependency is bundled.'
        ),
        cites=[
            (RELEASE, 'https://github.com/cisco-ai-defense/skill-scanner'),
            ('README.md', 'https://github.com/cisco-ai-defense/skill-scanner'),
            (HYGIENE_DOC, 'https://github.com/cisco-ai-defense/skill-scanner'),
        ],
    ),
]


def _find_single_line(read_lines, file, commit, needle, label):
    lines = read_lines(file)
    matches = [(i, line) for i, line in enumerate(lines, 1) if needle in line]
    if len(matches) != 1:
        raise ValueError(f'Expected one citation of {label} in {file}, found {len(matches)}')
    number, line = matches[0]
    excerpt = excerpt_of(line)
    if sum(excerpt_of(other) == excerpt for other in lines) != 1:
        raise ValueError(f'Ambiguous evidence excerpt for {label} in {file}')
    return dict(file=file, line=number, url=f'{PREFIX}{commit}/{file}#L{number}', excerpt=excerpt)


def prepare(registry, artwork, commit, read_lines, root=ROOT):
    av_snap = registry['snapshots']['agentic-vault']
    sxc_snap = registry['snapshots']['semantic-crosscheck']
    npd_snap = registry['snapshots']['node-pg-defense']
    if sxc_snap['version'] != SXC_VERSION:
        raise ValueError(f'Expected semantic-crosscheck {SXC_VERSION}, got {sxc_snap["version"]}')
    if npd_snap['version'] != NPD_VERSION:
        raise ValueError(f'Expected node-pg-defense {NPD_VERSION}, got {npd_snap["version"]}')
    if (av_snap['version'], av_snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'This update requires the published {PRIOR_VERSION} baseline ({PRIOR_COMMIT})')

    remapped, prior_rows, moved = repin(registry, read_lines, commit)
    for asset in artwork['assets']:
        for field in ('evidenceUrls', 'currentEvidenceUrls'):
            asset[field] = [remapped[url] if url.startswith(PREFIX) else url for url in asset[field]]

    by_id = {s['id']: s for s in registry['sources']}
    asset_by_id = {a['sourceId']: a for a in artwork['assets']}

    shared_added = {}
    for spec in SHARED_UPDATES:
        sid = spec['id']
        if sid not in by_id:
            raise ValueError(f'Expected existing source {sid} for shared cross-plugin update')
        source = by_id[sid]
        if any(use['plugin'] == PLUGIN for use in source['uses']):
            raise ValueError(f'{sid} already has a {PLUGIN} use')
        evidence = [
            _find_single_line(read_lines, file, commit, needle, sid)
            for file, needle in spec['cites']
        ]
        source['uses'].append(dict(plugin=PLUGIN, role='reference', evidence=evidence))
        note_append = spec['note_append']
        if note_append not in source['note']:
            sep = '' if not source['note'] or source['note'].endswith(' ') else ' '
            source['note'] = source['note'] + sep + note_append
        if sid in asset_by_id:
            all_urls = [row['url'] for u in source['uses'] for row in u['evidence']]
            asset_by_id[sid]['evidenceUrls'] = list(all_urls)
            asset_by_id[sid]['currentEvidenceUrls'] = list(all_urls)
        shared_added[sid] = len(evidence)

    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s.get('keys', [s['id']])}
    added = {}
    evidence_by_id = {}
    for spec in NEW_SOURCES:
        keys = []
        for address in [spec['url'], *spec['other_urls']]:
            ident = canonical_key(address)
            if ident is None:
                raise ValueError(f'No canonical key for {address}')
            if ident['key'] not in keys:
                keys.append(ident['key'])
        sid = keys[0]
        if sid in existing_ids or any(k in existing_keys for k in keys):
            raise ValueError(f'Source or key already exists: {keys}')
        evidence = [
            _find_single_line(read_lines, file, commit, needle, sid)
            for file, needle in spec['cites']
        ]
        evidence_by_id[sid] = [row['url'] for row in evidence]
        registry['sources'].append(dict(
            id=sid,
            kind=spec['kind'],
            title=spec['title'],
            url=spec['url'],
            year=spec['year'],
            keys=keys,
            aliases=spec['aliases'],
            tags=spec['tags'],
            note=spec['note'],
            uses=[dict(plugin=PLUGIN, role='reference', evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)

    card_digests = {}
    for spec in CARD_SPECS:
        card_path = root / spec['output']
        if not card_path.is_file():
            raise ValueError(f'Missing rendered card image: {card_path}')
        card_bytes = card_path.read_bytes()
        card_sha = hashlib.sha256(card_bytes).hexdigest()
        ev_urls = list(evidence_by_id[spec['sourceId']])
        artwork['assets'].append(dict(
            index=spec['index'],
            sourceId=spec['sourceId'],
            title=spec['title'],
            kind=spec['kind'],
            label=spec['label'],
            factualConcept=spec['factualConcept'],
            prompt=spec['prompt'],
            output=spec['output'],
            sha256=card_sha,
            bytes=len(card_bytes),
            dimensions=[960, 640],
            evidenceUrls=list(ev_urls),
            generationEvidenceUrls=list(ev_urls),
            currentEvidenceUrls=list(ev_urls),
            delivery=dict(
                sourceSha256=spec['sourceSha256'],
                sourceDimensions=list(spec['sourceDimensions']),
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
            generationReferenceUrls=[spec['refUrl']],
        ))
        card_digests[spec['sourceId']] = dict(sha256=card_sha, bytes=len(card_bytes))
    artwork['count'] = len(artwork['assets'])

    av_snap.update(version=TAG, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    registry['updatedAt'] = datetime.now(timezone.utc).isoformat()
    validate_catalog({**registry, 'sources': merge_sources(registry['sources'])})
    return dict(rebound=prior_rows, moved=moved, shared_added=shared_added, added=added, cards=card_digests)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugin', type=Path, help='Checkout containing the cited public commit')
    parser.add_argument('commit', help='Full plugin commit ID')
    parser.add_argument('--public-ref', default=f'refs/tags/{TAG}',
                        help='Ref already confirmed on the public plugin repository (defaults to the release tag)')
    parser.add_argument('--apply', action='store_true', help='Write the catalog from the verified public ref')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{40}', args.commit):
        parser.error('Expected a full Git commit ID')

    def git(*parts):
        return subprocess.check_output(['git', '-C', str(args.plugin), *parts]).decode('utf-8')

    if args.apply and git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip() != args.commit:
        parser.error('The verified public ref must resolve to the supplied commit')

    @cache
    def read_lines(file):
        return git('show', f'{args.commit}:{file}').split('\n')

    registry = json.loads((ROOT / REGISTRY).read_text(encoding='utf-8'))
    artwork = json.loads((ROOT / ARTWORK).read_text(encoding='utf-8'))
    report = prepare(registry, artwork, args.commit, read_lines, ROOT)
    encoded = encode(registry)
    catalog_json, catalog_csv = built_catalog(encoded)
    if args.apply:
        write_files({ROOT / REGISTRY: encoded, ROOT / ARTWORK: encode(artwork),
                     ROOT / CATALOG_JSON: catalog_json, ROOT / CATALOG_CSV: catalog_csv})
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False))


if __name__ == '__main__':
    main()
