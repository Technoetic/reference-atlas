"""Pin agentic-vault-decision-router v0.11.0 in Reference Atlas.

Repins every existing agentic-vault-decision-router citation from v0.6.0 to the
published v0.11.0 commit. A row whose cited line was reworded between the two
releases is relocated by its identifier within the same file. Adds router uses to
existing cross-axis sources without duplicating entries, records alias keys for
other addresses of already registered works, and registers the sources first cited
by v0.7.0 to v0.11.0 in docs/references.md, docs/deviations.md, README.md and
THIRD_PARTY_NOTICES.md. The CDMS paper, which the router cites as arXiv:astro-ph/0405033,
is registered under its DOI because canonical_key does not parse old-style arXiv
identifiers; the arXiv form is kept as an alias. Writes through sync_releases.publish, which stages the
registry, refreshes artwork evidence links and rebuilds both exports atomically.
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
from reference_identity import canonical_key, validate_catalog  # noqa: E402
import sync_releases  # noqa: E402

REGISTRY = Path('data/registry.source.json')

PLUGIN = 'agentic-vault-decision-router'
PREFIX = f'https://github.com/Technoetic/{PLUGIN}/blob/'
PRIOR_VERSION = 'v0.6.0'
PRIOR_COMMIT = '53f1e3ca9382637cca061b759578cd87d23ae12d'
TAG = 'v0.11.0'

# Rows whose whole cited line changed between v0.6.0 and v0.11.0: relocate them by an
# identifier that occurs on exactly one line of the same file.
RELOCATE = {
    ('url:https://www.unicode.org/reports/tr39', 'docs/references.md'): 'unicode.org/reports/tr39',
    ('arxiv:2407.10834', 'docs/references.md'): 'arxiv.org/abs/2407.10834',
    ('doi:10.1145/1571941.1572114', 'docs/references.md'): 'doi.org/10.1145/1571941.1572114',
}

ALIAS_KEYS = {'url:https://www.unicode.org/reports/tr39': ['https://www.unicode.org/reports/tr39/tr39-34.html'],
 'url:https://bioq.bio/docs': ['https://bioq.bio/mcp.md'],
 'url:https://astroq.ai3discovery.com/docs': ['https://astroq.us/docs']}

EXISTING_UPDATES = [{'id': 'arxiv:2510.09023',
  'role': 'background',
  'cites': [('docs/references.md', 'arxiv.org/abs/2510.09023'),
            ('docs/deviations.md', 'arxiv.org/abs/2510.09023'),
            ('README.md', 'arxiv.org/abs/2510.09023')],
  'note_append': ' Agentic Vault Decision Router v0.11.0 cites it as a caveat in docs/references.md, '
                 'docs/deviations.md and README.md: its catalog lint, `<route-input>` delimiter-spoof '
                 'rejection, secret and PII patterns and invisible-Unicode checks '
                 '(`decision_router/catalog.py` `_LINT_RULES`, `decision_router/inputs.py`) are fixed '
                 'pattern checks not claimed robust to adaptive attackers, and its data-only framing is not '
                 'claimed robust given the adaptive attack results against Spotlighting that the paper '
                 'reports (section 5.1, Table 7).'},
 {'id': 'arxiv:2612.11578',
  'role': 'reference',
  'cites': [('docs/references.md', 'arxiv.org/abs/2612.11578'),
            ('docs/deviations.md', 'Of arXiv:2612.11578, only the abstract was read'),
            ('docs/deviations.md', 'arxiv.org/abs/2612.11578')],
  'note_append': ' Agentic Vault Decision Router v0.11.0 cites the paper together with its repository as an '
                 'adopted pattern only (locked specification, exact checker apart from the search, '
                 'deviations record and paired gates in `decision_router/spec.py`, '
                 '`decision_router/gate.py`, `decision_router/certify.py` and `docs/deviations.md`); only '
                 "the abstract was read, the practices were taken from the repository's own documents, and "
                 "neither Lean nor the paper's mathematics is used."},
 {'id': 'github:google-research/symmetric-q-stability-lean',
  'role': 'reference',
  'cites': [('docs/references.md', 'github.com/google-research/symmetric-q-stability-lean'),
            ('docs/deviations.md', '### [google-research/symmetric-q-stability-lean')],
  'note_append': ' Agentic Vault Decision Router v0.11.0 adopts four working practices from it as a pattern '
                 'only: a locked specification (`decision_router/spec.py` pinned by `SPEC_LOCK.sha256`), an '
                 'exact checker kept apart from the floating-point search that produces its input '
                 '(`decision_router/certify.py`), a deviations document (`docs/deviations.md`), and a syntax '
                 'scan paired with a loaded-module check (`decision_router/gate.py`), while nothing is '
                 "proved and Lean, Mathlib and the paper's mathematics are not used."},
 {'id': 'arxiv:2503.01747',
  'role': 'reference',
  'cites': [('docs/references.md', 'arxiv.org/abs/2503.01747')],
  'note_append': ' Agentic Vault Decision Router v0.11.0 cites it as an evaluation reference in '
                 'docs/references.md: because intervals based on the central limit theorem understate '
                 'uncertainty with few datapoints, the 24-row accuracy in `decision_router/evaluate.py` also '
                 'gets a report-only exact Clopper-Pearson interval (`_eval_calibration_cascade` '
                 '`exact_interval`, `_clopper_pearson_lower`, `_clopper_pearson_upper`), a choice the router '
                 'documents as its own, with only the abstract read.'},
 {'id': 'url:https://bioq.bio/docs',
  'role': 'background',
  'cites': [('docs/references.md', 'bioq.bio/docs#ep-structure'),
            ('docs/references.md', 'bioq.bio/docs#ep-semantic_search'),
            ('docs/references.md', 'BioQ MCP notes: sequence privacy'),
            ('docs/references.md', 'BioQ MCP notes: dependency tool')],
  'note_append': ' Agentic Vault Decision Router v0.11.0 cites it as design background in '
                 'docs/references.md: its structure-layer 404 bodies, where a miss says what was searched '
                 'and is not proof of absence, for the `rerank_min_score` abstention in '
                 '`decision_router/router.py` (`_abstention`), and its `semantic_search` entry, which states '
                 'the ranking rule in words, for a footnote that states its ranking rule (`_ranking_rule`, '
                 '`_tool_footnote`). It also cites the BioQ MCP notes (bioq.bio/mcp.md): the paragraph on '
                 'pasted sequences, for summarising sensitive content by its size in the opt-in egress line '
                 '(`_SendLog`, `_egress_line` in `decision_router/router.py`), and, through a sentence that '
                 "comes from the connector's `dependency` tool description rather than from mcp.md, for "
                 'comparing each group with the rest in `evaluate --telemetry` `escalation_rate_vs_rest` '
                 "(`_escalation_vs_rest`, `_fisher_two_sided` in `decision_router/evaluate.py`), with BioQ's "
                 'own computation neither known nor implemented.'},
 {'id': 'url:https://astroq.ai3discovery.com/docs',
  'role': 'reference',
  'cites': [('docs/references.md', 'astroq.us/docs#get-object'),
            ('docs/references.md', 'astroq.us/docs#post-periodogram'),
            ('docs/references.md', 'astroq.us/docs#post-query'),
            ('docs/deviations.md', '### [AstroQ API documentation: object, new and lightcurve routes')],
  'note_append': ' Agentic Vault Decision Router v0.11.0 cites the documentation at astroq.us/docs for '
                 'partial adoption of per-part status and milliseconds, a constant format identifier and a '
                 'self-imposed daily cap in opt-in local telemetry and an opt-in local spend guard '
                 '(`decision_router/providers.py`, `decision_router/router.py`, `decision_router/cache.py`), '
                 "and as design background for labelling the basis of a result's confidence, naming the "
                 'bound in settings notices and naming the cap that truncated an answer (`_strength_note`, '
                 '`_settings_warning`, `_tool_footnote`), with nothing called and no code copied.'}]

NEW_SOURCES = [{'kind': 'paper',
  'role': 'reference',
  'title': 'SkillRouter: Skill Routing for LLM Agents at Scale',
  'url': 'https://arxiv.org/abs/2603.22455',
  'other_urls': [],
  'year': 2026,
  'aliases': ['SkillRouter'],
  'tags': ['라우팅', '도구 검색', '메모리·검색'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2603.22455'),
            ('docs/deviations.md', 'arxiv.org/abs/2603.22455')],
  'note': "Skill routing for LLM agents over large skill catalogs that uses each skill's full body in "
          'fine-tuned retrieval and reranking (Zheng et al., arXiv:2603.22455, 2026). Agentic Vault Decision '
          "Router v0.11.0 partially adopts the idea that an entry's full body is useful retrieval evidence: "
          'an optional per-entry body feeds only the local BM25 index in decision_router/catalog.py '
          '(entry_bodies, bm25_scores) and is never embedded, reranked or shown. The fine-tuned retriever '
          'and reranker are not implemented, and paper metrics are not claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Stability-Compensated Threshold Calibration for Selection-Conditioned Risk Control in Large '
           'Language Models',
  'url': 'https://arxiv.org/abs/2611.21384',
  'other_urls': [],
  'year': 2026,
  'aliases': ['Stability-Compensated Threshold Calibration'],
  'tags': ['신뢰성', '판단 모델', '검증'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2611.21384')],
  'note': 'Threshold calibration for selection-conditioned risk control in LLMs that compensates for the '
          'instability of empirically selected thresholds (Wang et al., arXiv:2611.21384, 2026). Agentic '
          'Vault Decision Router v0.11.0 cites it as a caveat that heuristic confidence thresholds do not by '
          'themselves control the error among accepted answers and that an empirical selection rule can miss '
          'its population target: the decision_router/calibration.py certify_threshold docstring and '
          'docs/releases/v0.7.0.md cite it, and docs/references.md maps the caveat to the '
          'decision_router/certify.py output note. Its own method is not implemented, and paper metrics are '
          'not claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Calibrating gravitational-wave search algorithms with conformal prediction',
  'url': 'https://arxiv.org/abs/2402.19313',
  'other_urls': [],
  'year': 2024,
  'aliases': [],
  'tags': ['신뢰성', '검증'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2402.19313')],
  'note': 'Conformal prediction applied to gravitational-wave search algorithms so that detection thresholds '
          'are calibrated and the error rate can be validated (Ashton et al., arXiv:2402.19313, 2024; '
          'published in Phys. Rev. D 109, 123027). Agentic Vault Decision Router v0.11.0 cites it as design '
          'background, an analogue from another field for a detection threshold calibrated against a '
          'validated error rate, for decision_router/calibration.py (certify_threshold). Its method is not '
          'implemented, and paper results are not claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Statistical isotropy of the universe and the look-elsewhere effect',
  'url': 'https://arxiv.org/abs/2602.10178',
  'other_urls': [],
  'year': 2026,
  'aliases': ['look-elsewhere effect'],
  'tags': ['검증', '신뢰성'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2602.10178')],
  'note': 'A cosmology study of statistical isotropy tests and how the look-elsewhere effect inflates '
          'apparent significance (Guth and Namjoo, arXiv:2602.10178, 2026). Agentic Vault Decision Router '
          'v0.11.0 cites it as a caveat, an analogue from another field: the README decision criteria ask '
          'for one certification run with the sample size fixed before labelling, or delta divided by the '
          'planned number of runs or models, and since v0.11.0 decision_router/certify.py (planned_delta, '
          "--planned-runs) does that division. The paper's own analysis is not implemented, and its results "
          'are not claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Reducing Inference Cost of Coding Agents with Timeout Cascades',
  'url': 'https://arxiv.org/abs/2611.24324',
  'other_urls': [],
  'year': 2026,
  'aliases': ['Timeout Cascades'],
  'tags': ['에이전트', '라우팅', '시간'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2611.24324')],
  'note': 'Timeout cascades that give a cheaper coding agent a time-limited first attempt before falling '
          'back to a stronger one (Zhou et al., arXiv:2611.24324, 2026). Agentic Vault Decision Router '
          'v0.11.0 cites it as design background for a time-limited first attempt before a fallback in '
          'decision_router/providers.py (Client.time_slice) and decision_router/router.py '
          '(_decide_with_fallback), noting that the paper studies coding agents with far longer limits than '
          "the hook's six seconds. Paper metrics are not claimed for the plugin."},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Adaptive LLM Routing under Budget Constraints',
  'url': 'https://arxiv.org/abs/2508.21141',
  'other_urls': [],
  'year': 2025,
  'aliases': [],
  'tags': ['라우팅', '판단 모델'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2508.21141')],
  'note': 'Budget-constrained LLM routing framed as a contextual bandit initialized with an offline '
          'preference prior (Panda et al., Findings of EMNLP 2025, arXiv:2508.21141). Agentic Vault Decision '
          'Router v0.11.0 cites it as design background for decision_router/bandit.py; the method is not '
          'implemented because it needs query embeddings and preference data. Paper metrics are not claimed '
          'for the plugin.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Who Pays for Efficient Inference? Confidence-Based Small-to-Large LLM Routing Across Tasks and '
           'Languages',
  'url': 'https://arxiv.org/abs/2610.23249',
  'other_urls': [],
  'year': 2026,
  'aliases': ['Who Pays for Efficient Inference?'],
  'tags': ['라우팅', '신뢰성', '평가·테스트'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2610.23249')],
  'note': 'A study of confidence-based small-to-large LLM routing across tasks and languages that reports '
          'escalation rates differing by language under one global threshold (Hossen et al., '
          'arXiv:2610.23249, 2026). Agentic Vault Decision Router v0.11.0 cites it as measurement '
          'motivation: opt-in local telemetry is grouped by script class in decision_router/inputs.py '
          '(script_class), decision_router/cache.py (telemetry_summary) and decision_router/evaluate.py '
          '(--telemetry), which is not language identification. Paper metrics are not claimed for the '
          'plugin.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'ToolTweak: An Attack on Tool Selection in LLM-based Agents',
  'url': 'https://arxiv.org/abs/2510.02554',
  'other_urls': [],
  'year': 2025,
  'aliases': ['ToolTweak'],
  'tags': ['보안·안전', '도구 검색', '에이전트'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2510.02554')],
  'note': "An attack that edits a tool's name and description to bias tool selection in LLM-based agents "
          '(Sneh et al., arXiv:2510.02554, 2025). Agentic Vault Decision Router v0.11.0 cites it as a threat '
          'model for a wording-heuristic description lint in decision_router/catalog.py (_LINT_RULES, '
          'lint_description, lint_catalog), decision_router/router.py (_tools) and eval/dataset.json '
          '(description_lint). The lint does not stop optimized or paraphrased text, and paper results are '
          'not claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'Metamorphic Testing: A Review of Challenges and Opportunities',
  'url': 'https://doi.org/10.1145/3143561',
  'other_urls': [],
  'year': 2018,
  'aliases': ['Metamorphic Testing'],
  'tags': ['평가·테스트', '검증'],
  'cites': [('docs/references.md', 'doi.org/10.1145/3143561'),
            ('docs/deviations.md', '### [Metamorphic Testing')],
  'note': 'Survey of metamorphic testing, which checks relations between the outputs of related inputs when '
          'the correct output is not known in advance (Chen et al., ACM Computing Surveys 51(1), 2018). '
          'Agentic Vault Decision Router v0.11.0 adopts two metamorphic relations as unit tests in '
          'tests/test_v0110_properties.py (InvarianceTests): reordering the records leaves the pipeline '
          'result and checker verdicts unchanged, and one order-preserving map (squaring) applied to scores '
          "and grid maps the threshold and leaves counts and verdicts unchanged. The router's deviations "
          "entry says only Crossref metadata was read and the survey's methods for identifying and "
          'prioritising relations are not implemented.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'Using simulation studies to evaluate statistical methods',
  'url': 'https://doi.org/10.1002/sim.8086',
  'other_urls': ['https://arxiv.org/abs/1712.03198'],
  'year': 2019,
  'aliases': ['Morris, White & Crowther simulation tutorial', 'simulation studies tutorial'],
  'tags': ['평가·테스트', '검증'],
  'cites': [('docs/references.md', 'doi.org/10.1002/sim.8086'),
            ('docs/deviations.md', '### [Using simulation studies')],
  'note': 'Tutorial on planning, running and reporting simulation studies (Morris, White and Crowther, '
          'Statistics in Medicine 38(11), 2019; preprint arXiv:1712.03198). Agentic Vault Decision Router '
          'v0.11.0 adopts its Monte Carlo standard error of a proportion and its formula for the number of '
          'repetitions needed for a target standard error in decision_router/evaluate.py '
          '(_simulation_precision, _runs_for_mcse), reported as certified_threshold.simulation.monte_carlo '
          'for the 300-run coverage simulation with the seed and platform printed. The figures are '
          "report-only, the pass rule violation_rate <= delta is unchanged, and the tutorial's other "
          'performance measures are not implemented.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'Evidence-Unit Fairness and the Limits of Query-Adaptive Sparse-Dense Fusion in Financial '
           'Document Retrieval',
  'url': 'https://arxiv.org/abs/2608.00183',
  'other_urls': [],
  'year': 2026,
  'aliases': ['Evidence-Unit Fairness'],
  'tags': ['평가·테스트', '메모리·검색'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2608.00183'),
            ('docs/deviations.md', '### [Evidence-Unit Fairness')],
  'note': 'Study of sparse-dense fusion in financial document retrieval that tests fusion changes at the '
          'unit of independence (Wu and Lin, arXiv:2608.00183, 2026). Agentic Vault Decision Router v0.11.0 '
          'partially adopts its evaluation discipline in the opt-in evaluate --compare-fusion of '
          'decision_router/evaluate.py (compare_fusion, _sign_flip_test, _sign_test, _metric): RRF and '
          'convex fusion are compared with outbound query states as the unit, a sign-flip permutation test '
          "and a Bonferroni level, and no winner is named without evidence. The source's clustered "
          'bootstrap, grouped cross-validation and adaptive per-query weighting are not implemented, and '
          'paper results are not claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'RouterArena: An Open Platform for Comprehensive Comparison of LLM Routers',
  'url': 'https://arxiv.org/abs/2510.00202',
  'other_urls': [],
  'year': 2025,
  'aliases': ['RouterArena paper'],
  'tags': ['라우팅', '평가·테스트'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2510.00202'), ('docs/deviations.md', '### [RouterArena')],
  'note': 'Open platform and benchmark for comparing LLM routers on accuracy, cost, optimality, latency and '
          'robustness (Lu et al., arXiv:2510.00202, 2025). Agentic Vault Decision Router v0.11.0 partially '
          'adopts its robustness notion, how often the routing choice flips after a prompt is perturbed '
          'without model calls, in decision_router/evaluate.py (_eval_perturbations, _rule_variants, '
          '_first_call; perturbation_robustness), applied report-only to 103 Korean and English rewrites of '
          "the router's own 13 fixed runtime examples (44 made by rule in _rule_variants and 59 written by "
          'hand in eval/perturbations.json). No RouterArena code or data is used, no score or '
          "rank is computed, and RouterArena's other metrics and leaderboard results are not claimed for the "
          'plugin.'},
 {'kind': 'project',
  'role': 'reference',
  'title': 'RouteWorks/RouterArena',
  'url': 'https://github.com/RouteWorks/RouterArena',
  'other_urls': [],
  'year': 2025,
  'aliases': ['RouterArena'],
  'tags': ['라우팅', '평가·테스트'],
  'cites': [('docs/references.md', 'github.com/RouteWorks/RouterArena'),
            ('docs/deviations.md', 'github.com/RouteWorks/RouterArena')],
  'note': 'RouteWorks/RouterArena (Apache-2.0), the open framework and live leaderboard for evaluating LLM '
          'routers that accompanies arXiv:2510.00202, 2025. Agentic Vault Decision Router v0.11.0 read its '
          'README for the robustness metric (routing-choice flips under prompt perturbation) and applies '
          'that idea report-only in decision_router/evaluate.py (_eval_perturbations; '
          'perturbation_robustness) with eval/perturbations.json. No RouterArena code or data is used, and '
          'its leaderboard results are not claimed for the plugin.'},
 {'kind': 'article',
  'role': 'background',
  'title': 'random — Generate pseudo-random numbers',
  'url': 'https://docs.python.org/3/library/random.html',
  'other_urls': [],
  'year': None,
  'aliases': ['Notes on Reproducibility', 'Python random module'],
  'tags': ['신뢰성', '평가·테스트'],
  'cites': [('docs/references.md', 'docs.python.org/3/library/random.html')],
  'note': 'Official Python standard-library documentation for the random module, whose Notes on '
          'Reproducibility section guarantees that random() keeps producing the same sequence when the '
          'compatible seeder is given the same seed. Agentic Vault Decision Router v0.11.0 uses it as design '
          'background in decision_router/evaluate.py (_simulation_precision reproducibility, '
          'portable_counts_sha256, _sign_flip_test): the simulations, the bootstrap and the sign-flip test '
          'draw with random() only, the report prints the seed, Python version and platform, and machines '
          'are compared on integer outcomes and their digest.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'ParetoBandit: Budget-Paced Adaptive Routing for Non-Stationary LLM Serving',
  'url': 'https://arxiv.org/abs/2604.00136',
  'other_urls': [],
  'year': 2026,
  'aliases': ['ParetoBandit'],
  'tags': ['라우팅'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2604.00136'), ('docs/deviations.md', '### [ParetoBandit')],
  'note': 'Budget-paced contextual bandit for adaptive LLM routing under non-stationary serving conditions '
          '(Taberner-Miller, arXiv:2604.00136, 2026). Agentic Vault Decision Router v0.11.0 adopts geometric '
          'forgetting of older feedback in decision_router/bandit.py (BanditConfig.discount, Bandit._apply), '
          "multiplying every arm's Beta counts by discount (0.5 to 1, 1 keeps the earlier behaviour) each "
          'time a reward is applied. The budget pacer and the contextual linear model are not implemented, '
          'and paper metrics are not claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'An Analysis of Fusion Functions for Hybrid Retrieval',
  'url': 'https://arxiv.org/abs/2210.11934',
  'other_urls': [],
  'year': 2022,
  'aliases': ['Fusion Functions for Hybrid Retrieval'],
  'tags': ['메모리·검색', '도구 검색'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2210.11934'),
            ('docs/deviations.md', '### [An Analysis of Fusion Functions')],
  'note': 'Analysis of lexical-semantic fusion functions for hybrid retrieval, comparing convex combination '
          'with reciprocal rank fusion (Bruch et al., arXiv:2210.11934, 2022). Agentic Vault Decision Router '
          'v0.11.0 adopts an opt-in convex combination of min-max-scaled dense and BM25 scores in '
          'decision_router/catalog.py (convex_fusion, ranked_candidates), evaluated in '
          'decision_router/evaluate.py (_eval_tool_retrieval), with RRF kept as the default. Normalisation '
          "uses the candidate list's plain minimum and maximum and fusion_alpha defaults to 0.5 without "
          'tuning; paper results are not claimed for the plugin.'},
 {'kind': 'project',
  'role': 'reference',
  'title': 'gitleaks/gitleaks',
  'url': 'https://github.com/gitleaks/gitleaks',
  'other_urls': [],
  'year': 2018,
  'aliases': ['gitleaks', 'Gitleaks'],
  'tags': ['보안·안전'],
  'cites': [('docs/references.md', 'github.com/gitleaks/gitleaks'),
            ('docs/deviations.md', '### [gitleaks/gitleaks (MIT)]'),
            ('THIRD_PARTY_NOTICES.md', '## gitleaks')],
  'note': 'gitleaks/gitleaks, an MIT-licensed secret scanner whose default rule file config/gitleaks.toml '
          '(minVersion v8.25.0) defines token rules. Agentic Vault Decision Router v0.11.0 adapts nine '
          'prefix-anchored GitLab and Square token rules of that default configuration in '
          '`decision_router/inputs.py` (`_GITLEAKS_RULES`, `_selected_secret`), applied to selected text '
          "only and without the source's entropy threshold, keyword pre-filter or allowlists. The MIT "
          'attribution is kept in THIRD_PARTY_NOTICES.md; scanning of files and commits and the other rules '
          'are not implemented.'},
 {'kind': 'project',
  'role': 'reference',
  'title': 'Yelp/detect-secrets',
  'url': 'https://github.com/Yelp/detect-secrets',
  'other_urls': [],
  'year': 2017,
  'aliases': ['detect-secrets'],
  'tags': ['보안·안전'],
  'cites': [('docs/references.md', 'github.com/Yelp/detect-secrets'),
            ('docs/deviations.md', '### [Yelp/detect-secrets (Apache-2.0)]'),
            ('THIRD_PARTY_NOTICES.md', '## detect-secrets')],
  'note': 'Yelp/detect-secrets, an Apache-2.0 secret detection tool whose plugins include '
          '`BasicAuthDetector`. Agentic Vault Decision Router v0.11.0 follows the idea of that plugin in '
          '`decision_router/inputs.py` (`_URI_CREDENTIALS`, `_selected_secret`), a rule written anew that '
          'blocks selected text carrying credentials between `://` and `@` in any scheme except http and '
          'https. No code or text is copied, and the other plugins, entropy detectors and the baseline and '
          'audit workflow are not implemented.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Why Language Models Hallucinate',
  'url': 'https://arxiv.org/abs/2509.04664',
  'other_urls': [],
  'year': 2025,
  'aliases': ['Kalai et al. 2025'],
  'tags': ['판단 모델', '신뢰성'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2509.04664'), ('README.md', 'arxiv.org/abs/2509.04664')],
  'note': 'Why Language Models Hallucinate (Kalai et al., arXiv:2509.04664, 2025), cited for its '
          'confidence-target scoring rule: with a target t, answering only above t maximizes the expected '
          'score when a wrong answer loses t/(1−t) and abstaining earns 0. Agentic Vault Decision Router '
          'v0.11.0 cites it as a caveat in the README decision criteria, reading the 0.8 default this way '
          'only when a calibration profile makes strength a probability and noting that a re-check is billed '
          'rather than free. The method is not implemented, and paper results are not claimed for the '
          'plugin.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement',
  'url': 'https://arxiv.org/abs/2407.18370',
  'other_urls': [],
  'year': 2024,
  'aliases': ['Trust or Escalate'],
  'tags': ['판단 모델', '신뢰성', '검증'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2407.18370'),
            ('docs/deviations.md', '### [Trust or Escalate')],
  'note': 'Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement (Jung et al., '
          'arXiv:2407.18370, 2024). Agentic Vault Decision Router v0.11.0 adopts its fixed-sequence testing '
          'down a threshold grid fixed in advance, with an exact binomial upper bound on the error among '
          'accepted answers, in `decision_router/calibration.py` (`binomial_upper_bound`, '
          '`certify_threshold`), `decision_router/spec.py` (`check_certificate`) and '
          '`decision_router/certify.py` (`confirm_stop`, `planned_delta`), evaluated in '
          '`decision_router/evaluate.py`. Paper metrics are not claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'Same Answer, Different Confidence: Protocol Sensitivity in LLM Confidence Calibration',
  'url': 'https://arxiv.org/abs/2605.27752',
  'other_urls': [],
  'year': 2026,
  'aliases': ['Same Answer, Different Confidence'],
  'tags': ['판단 모델', '신뢰성'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2605.27752'),
            ('docs/deviations.md', '### [Same Answer, Different Confidence')],
  'note': 'Same Answer, Different Confidence: Protocol Sensitivity in LLM Confidence Calibration (Kim and '
          'Kang, arXiv:2605.27752, 2026), on how LLM confidence moves with the elicitation protocol. Agentic '
          'Vault Decision Router v0.11.0 partially adopts it in `decision_router/certify.py` '
          '(`question_templates`, `protocol_for`, `protocol_differences`, `--check --model`): a certificate '
          "records the model given with `--model`, a SHA-256 of the router's questions and a SHA-256 of the "
          "calibration profile, and `--check --model` compares them. The decision API's protocol sensitivity "
          'is not measured, a mismatched threshold is not refused at run time, and paper metrics are not '
          'claimed for the plugin.'},
 {'kind': 'format',
  'role': 'reference',
  'title': 'PEP 578 – Python Runtime Audit Hooks',
  'url': 'https://peps.python.org/pep-0578/',
  'other_urls': [],
  'year': 2018,
  'aliases': ['PEP 578', 'Python Runtime Audit Hooks'],
  'tags': ['검증', '표준'],
  'cites': [('docs/references.md', 'peps.python.org/pep-0578'), ('docs/deviations.md', '### [PEP 578')],
  'note': 'PEP 578 – Python Runtime Audit Hooks (Standards Track, Final, created 2018, Python 3.8), which '
          'adds `sys.addaudithook` and audited runtime events. Agentic Vault Decision Router v0.11.0 '
          "installs an audit hook only in the gate's clean child interpreter in `decision_router/gate.py` "
          '(`_PROBE`, `check_audit_events`) to record the modules imported with the specification and every '
          'audited event while the sample certificates run. It is a review aid, and as the PEP says it is '
          'not a sandbox: nothing is blocked.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'Certifying algorithms',
  'url': 'https://doi.org/10.1016/j.cosrev.2010.09.009',
  'other_urls': [],
  'year': 2011,
  'aliases': ['McConnell et al. 2011'],
  'tags': ['검증'],
  'cites': [('docs/references.md', 'doi.org/10.1016/j.cosrev.2010.09.009'),
            ('docs/deviations.md', '### [Certifying algorithms')],
  'note': 'Certifying algorithms (McConnell et al., Computer Science Review 5(2), 2011), on algorithms that '
          'return a witness with their output so that a separate checker can confirm the pair. Agentic Vault '
          'Decision Router v0.11.0 adopts the pattern in `decision_router/certify.py` (`stop_claim`, '
          '`confirm_stop`, `--check` `fixed_sequence_result`): the certificate records where the '
          "fixed-sequence walk stopped, and that step is confirmed with the specification's exact "
          'primitives, a discrepancy being reported rather than corrected. The checker is tested, not '
          'formally verified.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'Hypothesis: A new approach to property-based testing',
  'url': 'https://doi.org/10.21105/joss.01891',
  'other_urls': [],
  'year': 2019,
  'aliases': ['Hypothesis paper'],
  'tags': ['평가·테스트'],
  'cites': [('docs/references.md', 'doi.org/10.21105/joss.01891'),
            ('docs/deviations.md', '### [Hypothesis:')],
  'note': 'Hypothesis: A new approach to property-based testing (MacIver, Hatfield-Dodds et al., Journal of '
          'Open Source Software 4(43), 2019). Agentic Vault Decision Router v0.11.0 adopts the '
          'property-based testing pattern in `tests/test_v0110_properties.py`: properties are checked on '
          'record sets generated from 24 fixed `random.Random` seeds, and a failing set is shrunk by chunk '
          'deletion before it is reported. Hypothesis is not a dependency, and its strategies, example '
          'database, adaptive search and stateful testing are not implemented.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Prompt Injection Attack to Tool Selection in LLM Agents',
  'url': 'https://arxiv.org/abs/2504.19793',
  'other_urls': [],
  'year': 2025,
  'aliases': ['ToolHijacker'],
  'tags': ['보안·안전', '도구 검색', '에이전트'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2504.19793')],
  'note': 'Prompt injection attack (ToolHijacker) that inserts a crafted tool document into a tool library '
          "to steer an LLM agent's retrieval-and-selection of tools (Shi et al., arXiv:2504.19793, 2025). "
          'Agentic Vault Decision Router v0.11.0 cites it in docs/references.md as the threat model for the '
          'heuristic catalog lint (`_LINT_RULES` in `decision_router/catalog.py`, `description_lint` cases '
          'in `eval/dataset.json`), which flags plainly written wording that addresses the selector and can '
          "be passed by optimized or paraphrased text. The paper's attack and defense results are not "
          'claimed for the plugin.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Design Patterns for Securing LLM Agents against Prompt Injections',
  'url': 'https://arxiv.org/abs/2506.08837',
  'other_urls': [],
  'year': 2025,
  'aliases': [],
  'tags': ['보안·안전', '에이전트'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2506.08837')],
  'note': 'Set of principled design patterns for building LLM agents with provable resistance to prompt '
          'injection (Beurer-Kellner et al., arXiv:2506.08837, 2025). Agentic Vault Decision Router v0.11.0 '
          'cites its action-selector pattern as design background in docs/references.md: a model reply can '
          'only select one label from the set the router sends, give a probability or rubric score, or score '
          'catalog records, and the host message is built from fixed templates, label keys, catalog records, '
          'numbers and error codes (`decision_router/providers.py` `_decode`, `_answer`, `Client.decide`; '
          '`decision_router/router.py` `_question`, `_render`, `_failure`, `_tool_result`). No new mechanism '
          "is implemented and the paper's other patterns are not adopted."},
 {'kind': 'paper',
  'role': 'background',
  'title': 'Beyond Direct Identifiers: Probabilistic Privacy Risk Estimation for Privacy-Conscious LLM Query '
           'Delegation',
  'url': 'https://arxiv.org/abs/2608.09140',
  'other_urls': [],
  'year': 2026,
  'aliases': [],
  'tags': ['보안·안전'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2608.09140')],
  'note': 'Study of privacy-conscious LLM query delegation that adds LLM-driven probabilistic k-anonymity '
          'estimation for quasi-identifying self-disclosures and introduces the PUPA-SD dataset (Li et al., '
          'arXiv:2608.09140, 2026). Agentic Vault Decision Router v0.11.0 cites it in docs/references.md as '
          'a documented limitation behind the README.md data-transfer caution: removing explicit identifiers '
          'leaves re-identification risk from combinations of indirect details. No risk estimator is '
          "implemented, and the paper's results are not claimed for the plugin."},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'LLMRouterBench: A Massive Benchmark and Unified Framework for LLM Routing',
  'url': 'https://arxiv.org/abs/2601.07206',
  'other_urls': [],
  'year': 2026,
  'aliases': ['LLMRouterBench'],
  'tags': ['라우팅', '평가·테스트'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2601.07206')],
  'note': 'Large-scale benchmark and unified framework for LLM routing covering over 400K instances from 21 '
          'datasets and 33 models with 10 routing baselines (Li et al., arXiv:2601.07206, 2026). Agentic '
          'Vault Decision Router v0.11.0 cites it as an evaluation reference in docs/references.md for '
          'comparing a router against simple baselines before reporting a gain, applied in '
          '`decision_router/evaluate.py` (`_eval_calibration_cascade`: surface and random controls with '
          'bootstrap intervals). The benchmark itself is not run, and its metrics are not claimed for the '
          'plugin.'},
 {'kind': 'paper',
  'role': 'reference',
  'title': 'Not Every Input Needs Everything: Unifying Expert Gating, Model Cascades, and Agent '
           'Orchestration',
  'url': 'https://arxiv.org/abs/2611.34112',
  'other_urls': [],
  'year': 2026,
  'aliases': ['Not Every Input Needs Everything'],
  'tags': ['라우팅', '평가·테스트'],
  'cites': [('docs/references.md', 'arxiv.org/abs/2611.34112')],
  'note': 'Systematic review of 2,289 studies that unifies token-level expert gating, query-level model '
          'cascades and task-level agent orchestration under an inspect-then-allocate framework (Mai et al., '
          'arXiv:2611.34112, 2026). Agentic Vault Decision Router v0.11.0 cites it as an evaluation '
          'reference in docs/references.md for reporting variation across resamples and comparing against '
          'the same baselines, applied in `decision_router/evaluate.py` (`_eval_calibration_cascade` '
          "`bootstrap`, `_eval_certified_threshold` simulation). The review's findings are not claimed for "
          'the plugin.'},
 {'kind': 'paper',
  'role': 'background',
  'title': 'First Results from the Cryogenic Dark Matter Search in the Soudan Underground Laboratory',
  'url': 'https://doi.org/10.1103/PhysRevLett.93.211301',
  'other_urls': [],
  'year': 2004,
  'aliases': ['First Results from the Cryogenic Dark Matter Search in the Soudan Underground Lab',
              'arXiv:astro-ph/0405033', 'https://arxiv.org/abs/astro-ph/0405033'],
  'tags': ['검증', '신뢰성'],
  'cites': [('docs/references.md', 'arxiv.org/abs/astro-ph/0405033')],
  'note': 'First results of the Cryogenic Dark Matter Search at the Soudan Underground Laboratory (CDMS '
          'Collaboration, Akerib et al., Phys. Rev. Lett. 93, 211301, 2004; preprint arXiv:astro-ph/0405033). '
          'Agentic Vault Decision Router v0.11.0 cites it as a caveat, an analogue from another field found '
          'through the AstroQ literature index: its references table describes a blind analysis that set its '
          'threshold and selection criteria from calibration data only, and the README decision criteria ask '
          'that records used to fit a calibration profile be kept apart from records used to certify a '
          "threshold. The experiment's analysis is not implemented, and its results are not claimed for the "
          'plugin. The Atlas keys it by DOI because its identity rules do not parse old-style arXiv '
          'identifiers.'}]



def clip_excerpt(line: str, limit: int = 220) -> str:
    text = ' '.join(line.strip().split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str, label: str) -> dict:
    lines = read_lines(file)
    hits = [i + 1 for i, line in enumerate(lines) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'{label}: needle {needle!r} in {file} hits={hits}')
    line_no = hits[0]
    return dict(file=file, line=line_no, url=f'{PREFIX}{commit}/{file}#L{line_no}',
                excerpt=clip_excerpt(lines[line_no - 1]))


def repin(registry: dict, commit: str, old_lines, new_lines) -> dict:
    moved = relocated = rows = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for row in use['evidence']:
                rows += 1
                if f'{PREFIX}{PRIOR_COMMIT}/' not in row['url']:
                    raise ValueError(f'{source["id"]}: row not pinned to {PRIOR_VERSION}: {row["url"]}')
                before = old_lines(row['file'])
                needle = ' '.join(row['excerpt'].split()).strip('…').strip()
                if row['line'] > len(before) or needle not in ' '.join(before[row['line'] - 1].split()):
                    raise ValueError(f'{source["id"]}: unverified baseline citation {row["url"]}')
                full = ' '.join(before[row['line'] - 1].split())
                after = new_lines(row['file'])
                hits = [i + 1 for i, line in enumerate(after) if ' '.join(line.split()) == full]
                if len(hits) != 1:
                    marker = RELOCATE.get((source['id'], row['file']))
                    if marker is None:
                        raise ValueError(f'{source["id"]}: {row["file"]}:{row["line"]} hits={hits}')
                    hits = [i + 1 for i, line in enumerate(after) if marker in line]
                    if len(hits) != 1:
                        raise ValueError(f'{source["id"]}: relocation {marker!r} hits={hits}')
                    relocated += 1
                if hits[0] != row['line']:
                    moved += 1
                row['line'] = hits[0]
                row['url'] = f'{PREFIX}{commit}/{row["file"]}#L{hits[0]}'
                row['excerpt'] = clip_excerpt(after[hits[0] - 1])
    return dict(rows=rows, moved=moved, relocated=relocated)


def add_alias_keys(registry: dict) -> int:
    by_id = {s['id']: s for s in registry['sources']}
    added = 0
    for sid, addresses in ALIAS_KEYS.items():
        source = by_id[sid]
        for address in addresses:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'No strong key for {address}')
            if ident['key'] in source['keys']:
                continue
            source['keys'].append(ident['key'])
            if address not in source['aliases']:
                source['aliases'].append(address)
            added += 1
    return added


def apply_existing_updates(registry: dict, commit: str, read_lines) -> dict:
    by_id = {s['id']: s for s in registry['sources']}
    updated = {}
    for spec in EXISTING_UPDATES:
        source = by_id.get(spec['id'])
        if source is None:
            raise ValueError(f'Missing existing source {spec["id"]}')
        evidence = [find_single_line(read_lines, commit, f, n, spec['id']) for f, n in spec['cites']]
        use = next((u for u in source['uses'] if u['plugin'] == PLUGIN), None)
        if use is None:
            source['uses'].append(dict(plugin=PLUGIN, role=spec['role'], evidence=evidence))
        else:
            seen = {(r['file'], r['line']) for r in use['evidence']}
            use['evidence'].extend(r for r in evidence if (r['file'], r['line']) not in seen)
        if spec.get('note_append') and spec['note_append'].strip() not in source.get('note', ''):
            source['note'] = source.get('note', '') + spec['note_append']
        updated[spec['id']] = len(evidence)
    return updated


def add_new_sources(registry: dict, commit: str, read_lines) -> dict:
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s['keys']}
    added = {}
    for spec in NEW_SOURCES:
        keys = []
        for address in [spec['url'], *spec['other_urls']]:
            ident = canonical_key(address)
            if ident is None or ident['key'].startswith('name:'):
                raise ValueError(f'No canonical key for {address}')
            if ident['key'] not in keys:
                keys.append(ident['key'])
        sid = keys[0]
        if sid in existing_ids or any(k in existing_keys for k in keys):
            raise ValueError(f'Source or key already exists: {keys}')
        evidence = [find_single_line(read_lines, commit, f, n, sid) for f, n in spec['cites']]
        registry['sources'].append(dict(
            id=sid, kind=spec['kind'], title=spec['title'], url=spec['url'], year=spec['year'],
            keys=keys, aliases=spec['aliases'], tags=spec['tags'], note=spec['note'],
            uses=[dict(plugin=PLUGIN, role=spec['role'], evidence=evidence)],
        ))
        existing_ids.add(sid)
        existing_keys.update(keys)
        added[sid] = len(evidence)
    return added


def prepare(registry: dict, commit: str, old_lines, new_lines) -> dict:
    snap = registry['snapshots'][PLUGIN]
    if (snap['version'], snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected {PLUGIN} {PRIOR_VERSION} ({PRIOR_COMMIT}), got {snap}')
    report = dict(repin=repin(registry, commit, old_lines, new_lines))
    report['alias_keys'] = add_alias_keys(registry)
    report['existing'] = apply_existing_updates(registry, commit, new_lines)
    report['new'] = add_new_sources(registry, commit, new_lines)
    snap.update(version=TAG, commit=commit, url=f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}')
    merged = merge_sources(registry['sources'])
    validate_catalog({**registry, 'sources': merged})
    report['total_merged'] = len(merged)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dr-repo', type=Path, required=True)
    parser.add_argument('--dr-commit', required=True)
    parser.add_argument('--public-ref', default=f'refs/tags/{TAG}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{40}', args.dr_commit):
        parser.error('Expected full 40-char commit SHA')

    def git(*parts: str) -> str:
        return subprocess.check_output(['git', '-C', str(args.dr_repo), *parts]).decode('utf-8')

    resolved = git('rev-parse', '--verify', '--end-of-options', f'{args.public_ref}^{{commit}}').strip()
    if resolved != args.dr_commit:
        parser.error(f'{args.public_ref} resolved to {resolved}, expected {args.dr_commit}')
    prior = git('rev-parse', '--verify', '--end-of-options', f'refs/tags/{PRIOR_VERSION}^{{commit}}').strip()
    if prior != PRIOR_COMMIT:
        parser.error(f'{PRIOR_VERSION} resolved to {prior}, expected {PRIOR_COMMIT}')

    @cache
    def lines_at(commit: str, file: str) -> list[str]:
        return git('show', f'{commit}:{file}').lstrip('\ufeff').split('\n')

    original = (ROOT / REGISTRY).read_bytes()
    registry = json.loads(original)
    report = prepare(registry, args.dr_commit,
                     lambda f: lines_at(PRIOR_COMMIT, f), lambda f: lines_at(args.dr_commit, f))
    if args.apply:
        sync_releases.publish(ROOT, registry, original)
    print(json.dumps(dict(**report, applied=args.apply), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
