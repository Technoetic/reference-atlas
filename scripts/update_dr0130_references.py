"""Pin agentic-vault-decision-router v0.13.0 in Reference Atlas.

Repins every existing agentic-vault-decision-router citation from v0.11.0 to the
published v0.13.0 commit, appends v0.12.0/v0.13.0 evidence rows and cross-axis
uses to existing sources (including Learn then Test arXiv:2110.01052, Ramdas et
al. doi:10.1214/23-sts894, AstroQ and BioQ), adds https://bioq.bio/llms-full.txt
as an alias key on url:https://bioq.bio/docs, and registers the 28 sources first
cited in v0.12.0 and v0.13.0 across docs/references.md and docs/deviations.md.
Writes through sync_releases.publish, which stages the registry, refreshes
artwork evidence links and rebuilds both exports atomically.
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
PRIOR_VERSION = 'v0.11.0'
PRIOR_COMMIT = 'f69cdcf21087f74dadaa9693620acb1fbf329185'
TAG = 'v0.13.0'

ALIAS_KEYS = {
    'url:https://bioq.bio/docs': ['https://bioq.bio/llms-full.txt'],
}

EXISTING_UPDATES = [
    {
        'id': 'arxiv:2110.01052',
        'role': 'reference',
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2110.01052'),
            ('docs/deviations.md', '### [Learn then Test: Calibrating Predictive Algorithms'),
        ],
        'note_append': (
            ' Agentic Vault Decision Router v0.13.0 partially adopts it in decision_router/certify.py '
            '(certify_multi_risk, --max-escalation) strictly outside locked spec.py: splitting delta via '
            'union bound across a downward fixed-sequence walk for accepted error rate and an upward '
            'fixed-sequence walk for escalation rate using spec.counts_at and spec.step_passes.'
        ),
    },
    {
        'id': 'doi:10.1214/23-sts894',
        'role': 'reference',
        'cites': [
            ('docs/references.md', 'doi.org/10.1214/23-STS894'),
            ('docs/deviations.md', '### [Game-Theoretic Statistics and Safe Anytime-Valid Inference'),
        ],
        'note_append': (
            ' Agentic Vault Decision Router v0.12.0 partially adopts the test-martingale wealth and '
            "Ville's inequality formulation for bounded betting confidence sequences in "
            'decision_router/monitor.py (BettingConfidenceSequence) and evaluate --monitor/--telemetry.'
        ),
    },
    {
        'id': 'url:https://bioq.bio/docs',
        'role': 'reference',
        'cites': [
            ('docs/references.md', 'bioq.bio/llms-full.txt'),
            ('docs/deviations.md', '### [BioQ API specification: 3-bucket quota'),
        ],
        'note_append': (
            ' Agentic Vault Decision Router v0.13.0 also cites bioq.bio/llms-full.txt for partial adoption '
            'of 3-bucket daily call caps (cheap/escalation/retrieval in cache.py and router.py), '
            'read-only vector-index vs catalog coverage checking in doctor.py, and the minimum '
            'independent-run guard in monitor.triage_alert, with nothing calling BioQ.'
        ),
    },
    {
        'id': 'url:https://astroq.ai3discovery.com/docs',
        'role': 'reference',
        'cites': [
            ('docs/references.md', 'astroq.us/docs#post-controls-sample'),
            ('docs/references.md', 'astroq.us/docs#get-revisit'),
            ('docs/references.md', 'astroq.us/docs#get-ready'),
            ('docs/deviations.md', '### [AstroQ API documentation: controls/sample route'),
            ('docs/deviations.md', '### [AstroQ API documentation: revisit and object/anomalies routes'),
            ('docs/deviations.md', '### [AstroQ API documentation: ready route and LayerInfo'),
        ],
        'note_append': (
            ' Agentic Vault Decision Router v0.13.0 additionally cites astroq.us/docs (#post-controls-sample, '
            '#get-revisit, #get-ready) for partial adoption of strength-bin covariate balance and shortfall '
            'in shadow.py, alert triage (needs_confirmation and explanations_tried) in monitor.py, and '
            'the offline facts-vs-measured readiness check in doctor.py, with nothing calling AstroQ.'
        ),
    },
]

NEW_SOURCES = [
    # --- 6 sources first cited in Decision Router v0.12.0 ---
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Always Valid Inference: Continuous Monitoring of A/B Tests',
        'url': 'https://doi.org/10.1287/opre.2021.2135',
        'other_urls': [],
        'year': 2021,
        'aliases': ['Always Valid Inference'],
        'tags': ['검증', '신뢰성', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'doi.org/10.1287/opre.2021.2135'),
            ('docs/deviations.md', '### [Always Valid Inference: Continuous Monitoring of A/B Tests'),
        ],
        'note': (
            'Time-uniform anytime-valid confidence sequences for continuous monitoring (Howard et al., '
            'Operations Research, 2021, doi:10.1287/opre.2021.2135). Agentic Vault Decision Router v0.12.0 '
            'partially adopts anytime-valid betting confidence sequences on a fixed grid in '
            'decision_router/monitor.py (BettingConfidenceSequence) and evaluate --monitor/--telemetry; '
            'report-only and no external dependency is added.'
        ),
    },
    {
        'kind': 'article',
        'role': 'reference',
        'title': 'scikit-learn: Probability calibration',
        'url': 'https://scikit-learn.org/1.8/modules/calibration.html',
        'other_urls': [],
        'year': 2026,
        'aliases': ['scikit-learn calibration'],
        'tags': ['신뢰성', '판단 모델', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'scikit-learn.org/1.8/modules/calibration.html'),
            ('docs/deviations.md', '### [scikit-learn calibration'),
        ],
        'note': (
            'scikit-learn probability calibration documentation (BSD-3-Clause) comparing parametric and '
            'isotonic post-hoc calibration maps with proper scoring rules. Agentic Vault Decision Router '
            'v0.12.0 partially adopts the candidate comparison pattern in decision_router/fit_profile.py '
            'using pure standard-library fits with no scikit-learn dependency or copied code.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'betacal/python',
        'url': 'https://github.com/betacal/python',
        'other_urls': [],
        'year': 2017,
        'aliases': ['betacal'],
        'tags': ['신뢰성', '판단 모델'],
        'cites': [
            ('docs/references.md', 'github.com/betacal/python'),
            ('docs/deviations.md', '### [betacal/python'),
        ],
        'note': (
            'Three-parameter beta calibration reference implementation (MIT). Agentic Vault Decision Router '
            'v0.12.0 partially adopts the beta calibration family in decision_router/fit_profile.py fitted '
            'via deterministic standard-library Nelder-Mead search with no dependency or copied code.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'dcurves (Decision Curve Analysis)',
        'url': 'https://pypi.org/project/dcurves/0.0.3/',
        'other_urls': [],
        'year': 2023,
        'aliases': ['dcurves'],
        'tags': ['신뢰성', '평가·테스트', '검증'],
        'cites': [
            ('docs/references.md', 'pypi.org/project/dcurves/0.0.3/'),
            ('docs/deviations.md', '### [dcurves'),
        ],
        'note': (
            'Decision-curve net benefit evaluation package (Apache-2.0). Agentic Vault Decision Router '
            'v0.12.0 partially adopts net benefit reporting at candidate acceptance thresholds against '
            'accept-all and accept-none baselines in decision_router/fit_profile.py (net_benefit), '
            'reimplemented in the standard library with no dependency.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'st-tech/zr-obp: Open Bandit Pipeline',
        'url': 'https://github.com/st-tech/zr-obp',
        'other_urls': [],
        'year': 2020,
        'aliases': ['Open Bandit Pipeline', 'zr-obp'],
        'tags': ['라우팅', '평가·테스트', '검증'],
        'cites': [
            ('docs/references.md', 'github.com/st-tech/zr-obp/'),
            ('docs/deviations.md', '### [st-tech/zr-obp: Open Bandit Pipeline'),
        ],
        'note': (
            'Open Bandit Pipeline logged bandit feedback and off-policy evaluation toolkit (Apache-2.0). '
            'Agentic Vault Decision Router v0.12.0 partially adopts propensity-logged shadow exploration '
            'and IPS/SNIPS/doubly-robust estimators in decision_router/shadow.py and evaluate --ope, '
            'implemented in standard-library Python with no code copied or dependency added.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'gostevehoward/confseq',
        'url': 'https://github.com/gostevehoward/confseq',
        'other_urls': [],
        'year': 2020,
        'aliases': ['confseq'],
        'tags': ['검증', '신뢰성', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'github.com/gostevehoward/confseq'),
            ('docs/deviations.md', '### [gostevehoward/confseq'),
        ],
        'note': (
            'Time-uniform confidence sequences library (MIT). Agentic Vault Decision Router v0.12.0 '
            'partially adopts the incremental betting confidence-sequence pattern in '
            'decision_router/monitor.py (BettingConfidenceSequence) in standard-library Python with '
            'no C++/NumPy dependency or copied code.'
        ),
    },
    # --- 22 sources first cited in Decision Router v0.13.0 ---
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Venn-Abers predictors',
        'url': 'https://arxiv.org/abs/1211.0025',
        'other_urls': [],
        'year': 2014,
        'aliases': ['Venn-Abers predictors'],
        'tags': ['신뢰성', '판단 모델', '검증'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/1211.0025'),
            ('docs/deviations.md', '### [Venn-Abers predictors'),
        ],
        'note': (
            'Distribution-free multiprobability calibration intervals [p0, p1] from isotonic regression '
            'with virtual labels 0 and 1 (Vovk & Petej, UAI 2014, arXiv:1211.0025). Agentic Vault '
            'Decision Router v0.13.0 partially adopts exact-PAVA Venn-Abers intervals and regularized '
            'point probability p = p1 / (1 - p0 + p1) in decision_router/fit_profile.py.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Large-scale probabilistic predictors with and without guarantees of validity',
        'url': 'https://arxiv.org/abs/1511.00213',
        'other_urls': [],
        'year': 2015,
        'aliases': ['Inductive Venn-Abers'],
        'tags': ['신뢰성', '판단 모델', '검증'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/1511.00213'),
            ('docs/deviations.md', '### [Large-scale probabilistic predictors'),
        ],
        'note': (
            'Inductive Venn-Abers predictors (IVAP) scaling Venn-Abers calibration to split calibration '
            'sets (Vovk et al., NeurIPS 2015, arXiv:1511.00213). Agentic Vault Decision Router v0.13.0 '
            'partially adopts inductive split-calibration interval summaries in decision_router/fit_profile.py '
            '(venn_abers_summary) on the chronological train/validation split.'
        ),
    },
    {
        'kind': 'project',
        'role': 'background',
        'title': 'ip200/venn-abers',
        'url': 'https://github.com/ip200/venn-abers',
        'other_urls': [],
        'year': 2023,
        'aliases': ['venn-abers'],
        'tags': ['신뢰성', '판단 모델'],
        'cites': [
            ('docs/references.md', 'github.com/ip200/venn-abers'),
        ],
        'note': (
            'Python inductive Venn-Abers calibration package (MIT). Agentic Vault Decision Router v0.13.0 '
            'cites it as design background for the inductive Venn-Abers API shape in '
            'decision_router/fit_profile.py; no code or dependency is used.'
        ),
    },
    {
        'kind': 'project',
        'role': 'background',
        'title': 'ptocca/VennABERS',
        'url': 'https://github.com/ptocca/VennABERS',
        'other_urls': [],
        'year': 2015,
        'aliases': ['VennABERS'],
        'tags': ['신뢰성', '판단 모델'],
        'cites': [
            ('docs/references.md', 'github.com/ptocca/VennABERS'),
        ],
        'note': (
            'Reference implementation of Venn-Abers calibration intervals (MIT). Agentic Vault Decision '
            'Router v0.13.0 cites it as design background for decision_router/fit_profile.py; no code '
            'or dependency is used.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'The Best of Many Worlds: Dual Mirror Descent for Online Allocation Problems',
        'url': 'https://arxiv.org/abs/2011.10124',
        'other_urls': [],
        'year': 2020,
        'aliases': ['Dual Mirror Descent'],
        'tags': ['라우팅', '신뢰성', '에이전트'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2011.10124'),
            ('docs/deviations.md', '### [The Best of Many Worlds: Dual Mirror Descent'),
        ],
        'note': (
            'Online dual mirror descent for budget-paced resource allocation (Balseiro, Lu & Mirrokni, '
            'arXiv:2011.10124, 2020). Agentic Vault Decision Router v0.13.0 partially adopts a projected '
            'dual multiplier persisted per UTC day in SQLite (cache.DailyCap.pacing_adjustment, '
            'router.py budget_pacing) to lower the escalation threshold smoothly when daily spend outpaces time.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Pathwise-Budgeted LLM Routing: Online Allocation with K-Bit Tail-Cost Learning',
        'url': 'https://arxiv.org/abs/2611.05835',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Pathwise-Budgeted LLM Routing'],
        'tags': ['라우팅', '판단 모델', '신뢰성'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2611.05835'),
            ('docs/deviations.md', '### [Pathwise-Budgeted LLM Routing'),
        ],
        'note': (
            'Online LLM routing under pathwise budgets with tail-cost awareness (arXiv:2611.05835, 2026). '
            'Agentic Vault Decision Router v0.13.0 partially adopts empirical escalation tail-cost tracking '
            '(daily_cost_samples) and opt-in tail_cost_guard in cache.py and router.py to skip Gemini '
            'escalation when remaining daily USD falls below the observed escalation quantile.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'background',
        'title': 'Optimally Pacing Budget Spending and Learning',
        'url': 'https://arxiv.org/abs/2610.11074',
        'other_urls': [],
        'year': 2026,
        'aliases': ['Optimally Pacing Budget Spending'],
        'tags': ['라우팅', '에이전트'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2610.11074'),
        ],
        'note': (
            'Joint budget pacing and online learning under non-stationary demand (arXiv:2610.11074, 2026). '
            'Agentic Vault Decision Router v0.13.0 cites it as design background for opt-in budget pacing '
            'in decision_router/cache.py; the paper algorithm itself is not implemented.'
        ),
    },
    {
        'kind': 'project',
        'role': 'background',
        'title': 'aangelopoulos/ltt',
        'url': 'https://github.com/aangelopoulos/ltt',
        'other_urls': [],
        'year': 2021,
        'aliases': ['ltt'],
        'tags': ['검증', '신뢰성'],
        'cites': [
            ('docs/references.md', 'github.com/aangelopoulos/ltt'),
        ],
        'note': (
            'Reference repository for Learn then Test risk control (MIT). Agentic Vault Decision Router '
            'v0.13.0 cites it as design background for decision_router/certify.py (certify_multi_risk); '
            'no code is copied and no dependency is added.'
        ),
    },
    {
        'kind': 'project',
        'role': 'background',
        'title': 'scikit-learn-contrib/MAPIE',
        'url': 'https://github.com/scikit-learn-contrib/MAPIE',
        'other_urls': [],
        'year': 2021,
        'aliases': ['MAPIE'],
        'tags': ['검증', '신뢰성', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'github.com/scikit-learn-contrib/MAPIE'),
        ],
        'note': (
            'Model Agnostic Prediction Interval Estimator implementing conformal and Learn then Test '
            'risk control (BSD-3-Clause). Agentic Vault Decision Router v0.13.0 cites it as design '
            'background for multi-risk certification in decision_router/certify.py; no dependency is used.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Word Translation Without Parallel Data',
        'url': 'https://arxiv.org/abs/1710.04087',
        'other_urls': [],
        'year': 2018,
        'aliases': ['CSLS', 'MUSE'],
        'tags': ['도구 검색', '메모리·검색', '라우팅'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/1710.04087'),
            ('docs/deviations.md', '### [Word Translation Without Parallel Data'),
        ],
        'note': (
            'Introduces Cross-domain Similarity Local Scaling (CSLS) to mitigate high-dimensional hubness '
            '(Conneau et al., ICLR 2018, arXiv:1710.04087). Agentic Vault Decision Router v0.13.0 partially '
            'adopts opt-in CSLS scoring (hubness_norm: "csls") in decision_router/catalog.py over catalog '
            'peer vectors or supplied probes with zero extra API calls.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Cross Modal Retrieval with Querybank Normalisation',
        'url': 'https://arxiv.org/abs/2112.12777',
        'other_urls': [],
        'year': 2022,
        'aliases': ['QB-Norm', 'Querybank Normalisation'],
        'tags': ['도구 검색', '메모리·검색', '라우팅'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2112.12777'),
            ('docs/deviations.md', '### [Cross Modal Retrieval with Querybank Normalisation'),
        ],
        'note': (
            'Dynamic Inverted Softmax / Querybank Normalisation (QB-Norm) for hubness reduction in dense '
            'retrieval (Bogolin et al., CVPR 2022, arXiv:2112.12777). Agentic Vault Decision Router v0.13.0 '
            'partially adopts opt-in log-space QB-Norm scoring (hubness_norm: "qbnorm") in '
            'decision_router/catalog.py.'
        ),
    },
    {
        'kind': 'project',
        'role': 'reference',
        'title': 'VarIr/scikit-hubness',
        'url': 'https://github.com/VarIr/scikit-hubness',
        'other_urls': [],
        'year': 2020,
        'aliases': ['scikit-hubness'],
        'tags': ['도구 검색', '메모리·검색', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'github.com/VarIr/scikit-hubness'),
            ('docs/deviations.md', '### [VarIr/scikit-hubness'),
        ],
        'note': (
            'Hubness measurement and reduction library (BSD-3-Clause). Agentic Vault Decision Router '
            'v0.13.0 partially adopts k-occurrence skewness and the Robin Hood hubness index in '
            'decision_router/catalog.py (hubness_diagnostics) and evaluate --hubness over cached vectors, '
            'reimplemented in standard-library Python with no dependency.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'E-detectors: a nonparametric framework for sequential change detection',
        'url': 'https://arxiv.org/abs/2203.03532',
        'other_urls': [],
        'year': 2022,
        'aliases': ['E-detectors'],
        'tags': ['검증', '신뢰성', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2203.03532'),
            ('docs/deviations.md', '### [E-detectors: a nonparametric framework'),
        ],
        'note': (
            'Nonparametric sequential changepoint detection via e-value Shiryaev-Roberts and CUSUM '
            'recursions with guaranteed ARL_0 >= 1/gamma (Shin, Ramdas & Rinaldo, arXiv:2203.03532, 2022). '
            'Agentic Vault Decision Router v0.13.0 partially adopts a 5-point discrete-mixture betting '
            'E-detector in decision_router/monitor.py (BettingEDetector) and evaluate --monitor --e-gamma.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'background',
        'title': 'Drifting Features: Detection and evaluation in the context of automatic RRLs identification in VVV',
        'url': 'https://arxiv.org/abs/2105.01714',
        'other_urls': [],
        'year': 2021,
        'aliases': ['Drifting Features'],
        'tags': ['평가·테스트', '신뢰성'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2105.01714'),
        ],
        'note': (
            'Label-free input-feature drift detection surfaced through the AstroQ literature index '
            '(arXiv:2105.01714, 2021). Agentic Vault Decision Router v0.13.0 cites it as design background '
            'for chronological first-half vs second-half TVD/JSD feature-drift summaries in '
            'decision_router/monitor.py (feature_drift_summary) and evaluate --telemetry.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'background',
        'title': 'Conformal PID Control for Time Series Prediction',
        'url': 'https://arxiv.org/abs/2307.16895',
        'other_urls': [],
        'year': 2023,
        'aliases': ['Conformal PID Control'],
        'tags': ['신뢰성', '검증'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2307.16895'),
        ],
        'note': (
            'Online conformal calibration with PID feedback under distribution shift (Angelopoulos, '
            'Candes & Tibshirani, arXiv:2307.16895, 2023). Agentic Vault Decision Router v0.13.0 cites it '
            'as design background in docs/references.md; automatic online threshold updates are not implemented.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'background',
        'title': 'Adaptive Conformal Inference Under Distribution Shift',
        'url': 'https://arxiv.org/abs/2106.00170',
        'other_urls': [],
        'year': 2021,
        'aliases': ['Adaptive Conformal Inference', 'ACI'],
        'tags': ['신뢰성', '검증'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2106.00170'),
        ],
        'note': (
            'Adaptive Conformal Inference for maintaining coverage under distribution shift (Gibbs & '
            'Candes, NeurIPS 2021, arXiv:2106.00170). Agentic Vault Decision Router v0.13.0 cites it as '
            'design background in docs/references.md; automatic online updates are not implemented.'
        ),
    },
    {
        'kind': 'project',
        'role': 'background',
        'title': 'online-ml/river',
        'url': 'https://github.com/online-ml/river',
        'other_urls': [],
        'year': 2021,
        'aliases': ['River'],
        'tags': ['평가·테스트', '신뢰성'],
        'cites': [
            ('docs/references.md', 'github.com/online-ml/river'),
        ],
        'note': (
            'Streaming machine learning and drift detection library (BSD-3-Clause). Agentic Vault Decision '
            'Router v0.13.0 cites it as design background for streaming drift monitoring in '
            'decision_router/monitor.py; no code or dependency is used.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Pareto Smoothed Importance Sampling',
        'url': 'https://arxiv.org/abs/1507.02646',
        'other_urls': [],
        'year': 2024,
        'aliases': ['PSIS'],
        'tags': ['검증', '신뢰성', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/1507.02646'),
            ('docs/deviations.md', '### [Pareto Smoothed Importance Sampling'),
        ],
        'note': (
            'Generalized Pareto tail fitting, k-hat convergence diagnostic, and Pareto-smoothed importance '
            'weights (Vehtari et al., JMLR 2024, arXiv:1507.02646). Agentic Vault Decision Router v0.13.0 '
            'partially adopts pure-stdlib Zhang-Stephens GPD fitting, k-hat reliability grading, and '
            'smoothed IPS weights in decision_router/shadow.py (psis_diagnostics).'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Optimal and Adaptive Off-policy Evaluation in Contextual Bandits',
        'url': 'https://arxiv.org/abs/1612.01205',
        'other_urls': [],
        'year': 2017,
        'aliases': ['SWITCH-DR'],
        'tags': ['라우팅', '평가·테스트', '검증'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/1612.01205'),
            ('docs/deviations.md', '### [Optimal and Adaptive Off-policy Evaluation'),
        ],
        'note': (
            'Introduces the SWITCH-DR off-policy estimator that falls back to the direct reward model when '
            'importance weights exceed a threshold tau (Wang, Agarwal & Dudik, ICML 2017, arXiv:1612.01205). '
            'Agentic Vault Decision Router v0.13.0 partially adopts fixed-cutoff SWITCH-DR in '
            'decision_router/shadow.py (switch_dr_estimate) and evaluate --ope --switch-tau.'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Off-policy Confidence Sequences',
        'url': 'https://arxiv.org/abs/2102.09540',
        'other_urls': [],
        'year': 2021,
        'aliases': ['Off-policy Confidence Sequences'],
        'tags': ['라우팅', '검증', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2102.09540'),
            ('docs/deviations.md', '### [Off-policy Confidence Sequences'),
        ],
        'note': (
            'Anytime-valid confidence sequences for off-policy evaluation under continuous monitoring '
            '(Karampatziakis, Mineiro & Ramdas, ICML 2021, arXiv:2102.09540). Agentic Vault Decision Router '
            'v0.13.0 partially adopts bounded betting confidence sequences on per-row policy value gain '
            'and a conservative promotion gate in decision_router/shadow.py (off_policy_confidence_sequence).'
        ),
    },
    {
        'kind': 'paper',
        'role': 'reference',
        'title': 'Anytime-valid off-policy inference for contextual bandits',
        'url': 'https://arxiv.org/abs/2210.10768',
        'other_urls': [],
        'year': 2024,
        'aliases': ['Anytime-valid off-policy inference'],
        'tags': ['라우팅', '검증', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'arxiv.org/abs/2210.10768'),
            ('docs/deviations.md', '### [Anytime-valid off-policy inference for contextual bandits'),
        ],
        'note': (
            'Sequential off-policy inference using predictable doubly-robust reward models (Waudby-Smith '
            'et al., ACM/IMS JDS 2024, arXiv:2210.10768). Agentic Vault Decision Router v0.13.0 partially '
            'adopts a strictly causal online binned reward model (_online_predictable_mu) inside '
            'decision_router/shadow.py so gain_cs preserves martingale predictability.'
        ),
    },
    {
        'kind': 'project',
        'role': 'background',
        'title': 'VowpalWabbit/estimators',
        'url': 'https://github.com/VowpalWabbit/estimators',
        'other_urls': [],
        'year': 2021,
        'aliases': ['VW estimators'],
        'tags': ['라우팅', '평가·테스트'],
        'cites': [
            ('docs/references.md', 'github.com/VowpalWabbit/estimators'),
        ],
        'note': (
            'Off-policy confidence interval estimators library (BSD-3-Clause). Agentic Vault Decision '
            'Router v0.13.0 cites it as design background for decision_router/shadow.py; no code or '
            'dependency is used.'
        ),
    },
]


def excerpt(line: str, limit: int = 215) -> str:
    text = ' '.join(line.strip().split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + '…'


def find_single_line(read_lines, commit: str, file: str, needle: str, label: str) -> dict:
    lines = read_lines(file)
    hits = [i for i, line in enumerate(lines, 1) if needle in line]
    if len(hits) != 1:
        raise ValueError(f'{label}: expected 1 line matching {needle!r} in {file}, found {hits}')
    line_no = hits[0]
    return dict(
        file=file,
        line=line_no,
        excerpt=excerpt(lines[line_no - 1]),
        url=f'{PREFIX}{commit}/{file}#L{line_no}',
    )


def repin(registry: dict, commit: str, old_lines, new_lines) -> dict:
    moved = unchanged = 0
    for source in registry['sources']:
        for use in source['uses']:
            if use['plugin'] != PLUGIN:
                continue
            for row in use['evidence']:
                if row.get('historical'):
                    continue
                file, old_no = row['file'], row['line']
                old_text = old_lines(file)[old_no - 1]
                cur = new_lines(file)
                hits = [i for i, line in enumerate(cur, 1) if line == old_text]
                if len(hits) != 1:
                    raise ValueError(f'{source["id"]}: {file}#L{old_no} matched {hits} lines')
                new_no = hits[0]
                if new_no == old_no:
                    unchanged += 1
                else:
                    moved += 1
                row['line'] = new_no
                row['excerpt'] = excerpt(cur[new_no - 1])
                row['url'] = f'{PREFIX}{commit}/{file}#L{new_no}'
    return dict(moved=moved, unchanged=unchanged)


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
            use['role'] = spec['role']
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
