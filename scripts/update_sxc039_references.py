"""Update Semantic Crosscheck snapshot to v0.39.0, repin existing citations, add 12 verified primary sources (10 PostgreSQL 17/18 docs + AutoDiDact + Disposable Application Layer Integrity), cross-link 2 existing PG 17 sources (sql-createfunction, collation), and register card-333..card-344."""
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

SXC_SPEC = dict(
    name='Semantic Crosscheck',
    version='v0.39.0',
    prior_version='v0.38.0',
    prior_commit='ccec428149f245231094b740435074497014f0ac',
    prefix='https://github.com/Technoetic/semantic-crosscheck/blob/',
)

NEW_SOURCES = [
    dict(
        index=333,
        slug='pg17-libpq-connect',
        id='url:https://www.postgresql.org/docs/17/libpq-connect.html',
        url='https://www.postgresql.org/docs/17/libpq-connect.html',
        kind='article',
        title='PostgreSQL 17 Documentation — 32.1. Database Connection Control Functions',
        year=2024,
        aliases=['PostgreSQL 17 libpq-connect', 'libpq Connection Parameter Key Words'],
        tags=['SQL', '보안·안전', '신뢰성'],
        note=(
            'Official PostgreSQL 17 libpq connection parameter specification covering sslmode, sslrootcert, '
            'channel_binding, sslnegotiation, target_session_attrs, sslminprotocolversion, sslmaxprotocolversion, '
            'gssencmode, and require_auth. Informed semantic-crosscheck v0.39.0 fail-closed DSN parsing in db.py '
            'and cube_run.py (case-insensitive query key normalization, duplicate sslmode/sslrootcert refusal, '
            'UNSUPPORTED_LIBPQ_SECURITY rejection with EXIT_ENV, and refusing sslmode=allow/prefer downgrade in Cube).'
        ),
        label='DSN SECURITY KEYWAY',
        factualConcept=(
            'PostgreSQL 17 libpq connection control documentation specifies transport and session security DSN '
            'keywords that pg8000 does not enforce, guiding semantic-crosscheck v0.39.0 fail-closed rejection of '
            'unsupported security parameters, duplicate sslmode/sslrootcert keys, and silent Cube TLS downgrade.'
        ),
        prompt=(
            'Minimalist 3:2 studio photograph of two precision-machined dark anodized graphite coupling barrels locked '
            'at a faceted teal-sapphire optical prism flange with a brushed-steel keyway detent on a matte charcoal '
            'slate plinth, with a rejected misaligned brass sleeve resting alongside. Generous dark margins, museum '
            'rim lighting, shallow depth of field, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
            'zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/libpq-connect.html'),
        ],
    ),
    dict(
        index=334,
        slug='pg17-libpq-envars',
        id='url:https://www.postgresql.org/docs/17/libpq-envars.html',
        url='https://www.postgresql.org/docs/17/libpq-envars.html',
        kind='article',
        title='PostgreSQL 17 Documentation — 32.15. Environment Variables',
        year=2024,
        aliases=['PostgreSQL 17 libpq-envars', 'PGSSLMODE PGSSLROOTCERT libpq Environment Variables'],
        tags=['SQL', '보안·안전', '신뢰성'],
        note=(
            'Official PostgreSQL 17 libpq environment variable specification defining PGSSLMODE, PGSSLROOTCERT, '
            'PGCHANNELBINDING, PGSSLNEGOTIATION, PGTARGETSESSIONATTRS, PGSSLMINPROTOCOLVERSION, '
            'PGSSLMAXPROTOCOLVERSION, PGGSSENCMODE, and PGREQUIREAUTH. Informed semantic-crosscheck v0.39.0 '
            'consistent PGSSLMODE/PGSSLROOTCERT inheritance and fail-closed UNSUPPORTED_PG_ENV refusal in db.py and '
            'cube_run.py.'
        ),
        label='PG ENVIRONMENT GUARD',
        factualConcept=(
            'PostgreSQL 17 libpq environment variable rules define PGSSLMODE, PGSSLROOTCERT, and transport-hardening '
            'PG* variables, guiding semantic-crosscheck v0.39.0 consistent Python/Cube env fallback and fail-closed '
            'refusal of unsupported PG* security variables.'
        ),
        prompt=(
            'Minimalist 3:2 studio photograph of a vertical matte-black machined aluminum patch-bay manifold on a dark '
            'basalt base, showing three anodized silver jumper pins cleanly seated in warm-amber ceramic sockets and '
            'an oversized copper pin physically blocked at a frosted pale-blue sapphire collar. Generous dark margins, '
            'museum lighting, shallow depth of field, zero text, zero letters, zero numbers, zero logos, zero '
            'watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/libpq-envars.html'),
        ],
    ),
    dict(
        index=335,
        slug='pg17-pg-trigger',
        id='url:https://www.postgresql.org/docs/17/catalog-pg-trigger.html',
        url='https://www.postgresql.org/docs/17/catalog-pg-trigger.html',
        kind='article',
        title='PostgreSQL 17 Documentation — 51.58. pg_trigger',
        year=2024,
        aliases=['PostgreSQL 17 pg_trigger', 'pg_trigger.tgenabled tgconstraint'],
        tags=['SQL', '신뢰성', '검증'],
        note=(
            'Official PostgreSQL 17 system catalog specification for pg_trigger, documenting internal constraint '
            'triggers (tgconstraint <> 0) and firing states tgenabled (O/D/R/A) that remain independent of '
            'pg_constraint.convalidated. Informed semantic-crosscheck v0.39.0 zero-extra-round-trip detection of '
            'disabled or replica-only FK constraint triggers across parent relations and pg_inherits child partitions '
            'in doctor.py, grain.py, and report.py.'
        ),
        label='DISABLED TRIGGER ESCAPEMENT',
        factualConcept=(
            'PostgreSQL 17 pg_trigger catalog records tgconstraint and tgenabled states separately from '
            'pg_constraint.convalidated, guiding semantic-crosscheck v0.39.0 detection of disabled or replica-only '
            'constraint triggers on parent tables and inherited partitions.'
        ),
        prompt=(
            'Minimalist 3:2 macro studio photograph of an exposed brushed-titanium mechanical escapement assembly on '
            'a dark obsidian plinth, featuring a copper detent spring visibly lifted and disengaged from a finely '
            'toothed steel ratchet wheel under a narrow warm amber inspection light. Generous dark margins, crisp '
            'shadows, shallow depth of field, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
            'zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/catalog-pg-trigger.html'),
        ],
    ),
    dict(
        index=336,
        slug='pg17-materialized-views',
        id='url:https://www.postgresql.org/docs/17/rules-materializedviews.html',
        url='https://www.postgresql.org/docs/17/rules-materializedviews.html',
        kind='article',
        title='PostgreSQL 17 Documentation — 39.3. Materialized Views',
        year=2024,
        aliases=['PostgreSQL 17 Materialized Views', 'pg_class.relispopulated WITH NO DATA'],
        tags=['SQL', '신뢰성', '검증'],
        note=(
            'Official PostgreSQL 17 documentation for materialized views, including WITH NO DATA creation and '
            'pg_class.relispopulated = false semantics where dependent view reads fail at runtime. Informed '
            'semantic-crosscheck v0.39.0 recursive vdeps traversal across relkind IN (\'v\', \'m\') and disclosure of '
            'unpopulated materialized-view chains (view_dep_unpopulated_mvs) in doctor.py, grain.py, and report.py.'
        ),
        label='UNPOPULATED MV CHAIN',
        factualConcept=(
            'PostgreSQL 17 materialized views created WITH NO DATA leave pg_class.relispopulated false until '
            'refreshed, guiding semantic-crosscheck v0.39.0 recursive view/MV dependency traversal and preflight '
            'disclosure of unpopulated materialized views.'
        ),
        prompt=(
            'Minimalist 3:2 editorial studio photograph of three stepped architectural slabs on a matte charcoal '
            'surface: two translucent smoky-quartz upper slabs catching cool ice-blue rim light above an unpolished, '
            'visibly hollow and unfilled dark-slate lower casting. Generous dark margins, crisp shadows, shallow '
            'depth of field, zero text, zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero '
            'padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/rules-materializedviews.html'),
        ],
    ),
    dict(
        index=337,
        slug='pg17-functions-math',
        id='url:https://www.postgresql.org/docs/17/functions-math.html',
        url='https://www.postgresql.org/docs/17/functions-math.html',
        kind='article',
        title='PostgreSQL 17 Documentation — 9.3. Mathematical Functions and Operators',
        year=2024,
        aliases=['PostgreSQL 17 Mathematical Functions', 'random_normal setseed'],
        tags=['SQL', '평가·테스트', '신뢰성'],
        note=(
            'Official PostgreSQL 17 mathematical functions reference covering volatile pseudo-random functions '
            'including PostgreSQL 17 random_normal() and setseed(). Informed semantic-crosscheck v0.39.0 addition of '
            'random_normal and setseed to tlp._VOLATILE so TLP and NoREC reject nondeterministic predicates rather '
            'than emitting false partition-mismatch alerts.'
        ),
        label='GAUSSIAN VOLATILITY BLOCK',
        factualConcept=(
            'PostgreSQL 17 added random_normal() alongside setseed() as volatile mathematical functions, guiding '
            'semantic-crosscheck v0.39.0 TLP and NoREC volatility blocking across both unquoted and double-quoted SQL '
            'calls.'
        ),
        prompt=(
            'Minimalist 3:2 studio photograph on dark slate showing a matte-graphite and machined-brass Gaussian '
            'bell-curve sculptural wave beside a mirror-chrome plumb bob frozen mid-swing against a thin vertical '
            'frosted glass arrestor bar under crisp cyan-white rim light. Generous dark margins, soft museum '
            'lighting, shallow depth of field, zero text, zero letters, zero numbers, zero logos, zero watermarks, '
            'zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/functions-math.html'),
        ],
    ),
    dict(
        index=338,
        slug='pg17-functions-sequence',
        id='url:https://www.postgresql.org/docs/17/functions-sequence.html',
        url='https://www.postgresql.org/docs/17/functions-sequence.html',
        kind='article',
        title='PostgreSQL 17 Documentation — 9.17. Sequence Manipulation Functions',
        year=2024,
        aliases=['PostgreSQL 17 Sequence Manipulation Functions', 'currval lastval nextval'],
        tags=['SQL', '평가·테스트', '신뢰성'],
        note=(
            'Official PostgreSQL 17 sequence manipulation functions reference documenting session-stateful volatile '
            'functions currval() and lastval() alongside nextval() and setval(). Informed semantic-crosscheck v0.39.0 '
            'addition of currval, lastval, txid_current, and pg_current_xact_id to tlp._VOLATILE to keep TLP and '
            'NoREC differential partitions deterministic.'
        ),
        label='SEQUENCE STATE DETENT',
        factualConcept=(
            'PostgreSQL 17 sequence functions currval() and lastval() depend on mutable session state, guiding '
            'semantic-crosscheck v0.39.0 expansion of tlp._VOLATILE to block stateful sequence and transaction-ID '
            'calls in TLP and NoREC checks.'
        ),
        prompt=(
            'Minimalist 3:2 studio photograph of a blank brushed-steel and dark-anodized cylindrical tally counter '
            'drum with a brass ratchet pawl engaging a single grooved aluminum step ring on a dark walnut and slate '
            'block under warm golden sidelight. Generous dark margins, shallow depth of field, zero text, zero '
            'letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/functions-sequence.html'),
        ],
    ),
    dict(
        index=339,
        slug='pg17-ddl-constraints',
        id='url:https://www.postgresql.org/docs/17/ddl-constraints.html',
        url='https://www.postgresql.org/docs/17/ddl-constraints.html',
        kind='article',
        title='PostgreSQL 17 Documentation — 5.5. Constraints',
        year=2024,
        aliases=['PostgreSQL 17 DDL Constraints', 'UNIQUE NULLS NOT DISTINCT CHECK'],
        tags=['SQL', '검증', '신뢰성'],
        note=(
            'Official PostgreSQL 17 DDL constraints specification covering UNIQUE NULLS NOT DISTINCT (introduced in '
            'PG 15) and table-level multi-column CHECK constraints with SQL three-valued UNKNOWN satisfaction rules. '
            'Informed semantic-crosscheck v0.39.0 Z3 finite-domain support for boolean columns, UNIQUE NULLS NOT '
            'DISTINCT, and two-column relational CHECK rules across constraints.py, witness.py, counterexample.py, '
            'and constraint_audit.py.'
        ),
        label='DISTINCT NULL CONSTRAINT',
        factualConcept=(
            'PostgreSQL 17 DDL constraints define UNIQUE NULLS NOT DISTINCT and SQL three-valued CHECK semantics, '
            'guiding semantic-crosscheck v0.39.0 Z3 finite-domain witness encoding for boolean columns, non-distinct '
            'NULL uniqueness, and two-column CHECK inequalities.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on a deep matte charcoal slate table: a row of five precision '
            'machined dark gunmetal rectangular gauge blocks seated neatly inside a grooved anodized aluminum '
            'alignment rail, with two identical smoked-glass translucent prisms tightly locked flush side by side in '
            'the center slot illuminated by a crisp cool cyan rim light. Generous dark margins, shallow depth of '
            'field, zero text, zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/ddl-constraints.html'),
        ],
    ),
    dict(
        index=340,
        slug='pg18-pg-constraint',
        id='url:https://www.postgresql.org/docs/18/catalog-pg-constraint.html',
        url='https://www.postgresql.org/docs/18/catalog-pg-constraint.html',
        kind='article',
        title='PostgreSQL 18 Documentation — 52.13. pg_constraint',
        year=2025,
        aliases=['PostgreSQL 18 pg_constraint', 'pg_constraint.conenforced NOT ENFORCED'],
        tags=['SQL', '신뢰성', '검증'],
        note=(
            'Official PostgreSQL 18 system catalog specification introducing pg_constraint.conenforced for SQL '
            'standard NOT ENFORCED CHECK and FOREIGN KEY constraints. Informed semantic-crosscheck v0.39.0 '
            'version-gated (server_version_num >= 180000) catalog hygiene check in doctor.py, grain.py, and '
            'report.py detecting conenforced = false constraints without breaking PostgreSQL 17 catalogs.'
        ),
        label='UNENFORCED CHECK CALIPER',
        factualConcept=(
            'PostgreSQL 18 adds pg_constraint.conenforced to distinguish NOT ENFORCED constraints from enforced ones, '
            'guiding semantic-crosscheck v0.39.0 version-gated PG 18 catalog hygiene detection in doctor.py and '
            'grain.py.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on dark volcanic basalt: a precision machined brushed brass '
            'and matte black titanium mechanical vice clamp with its spring-loaded locking toggle lever clearly '
            'disengaged and held slightly ajar by a small amber ceramic spacer pin, casting a crisp soft studio '
            'shadow across a machined dark rail. Generous dark margins, shallow depth of field, zero text, zero '
            'letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/18/catalog-pg-constraint.html'),
        ],
    ),
    dict(
        index=341,
        slug='pg18-generated-columns',
        id='url:https://www.postgresql.org/docs/18/ddl-generated-columns.html',
        url='https://www.postgresql.org/docs/18/ddl-generated-columns.html',
        kind='article',
        title='PostgreSQL 18 Documentation — 5.4. Generated Columns',
        year=2025,
        aliases=['PostgreSQL 18 Generated Columns', 'VIRTUAL Generated Columns attgenerated v'],
        tags=['SQL', '신뢰성', '검증'],
        note=(
            'Official PostgreSQL 18 specification introducing default VIRTUAL generated columns computed on read '
            '(pg_attribute.attgenerated = \'v\') alongside STORED columns (\'s\'). Informed semantic-crosscheck '
            'v0.39.0 version-gated PG 18 catalog hygiene disclosure of VIRTUAL generated columns on inspected tables '
            'and partition descendants in doctor.py, grain.py, and report.py.'
        ),
        label='VIRTUAL READ PROJECTION',
        factualConcept=(
            'PostgreSQL 18 makes VIRTUAL generated columns (attgenerated = \'v\', computed on read) the default, '
            'guiding semantic-crosscheck v0.39.0 version-gated catalog hygiene reporting of virtual columns in '
            'inspected grain tables.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on deep midnight slate: two solid dark brushed steel '
            'rectangular blocks standing beside a precision optical glass beam-splitter prism mounted on a slim '
            'matte black laboratory holder, projecting a clean luminous emerald-teal geometric light rectangle onto '
            'the empty dark tabletop with no solid block underneath. Generous dark margins, shallow depth of field, '
            'zero text, zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/18/ddl-generated-columns.html'),
        ],
    ),
    dict(
        index=342,
        slug='pg18-functions-uuid',
        id='url:https://www.postgresql.org/docs/18/functions-uuid.html',
        url='https://www.postgresql.org/docs/18/functions-uuid.html',
        kind='article',
        title='PostgreSQL 18 Documentation — 9.14. UUID Functions',
        year=2025,
        aliases=['PostgreSQL 18 UUID Functions', 'uuidv4 uuidv7'],
        tags=['SQL', '평가·테스트', '신뢰성'],
        note=(
            'Official PostgreSQL 18 UUID functions documentation introducing built-in volatile uuidv4() and '
            'time-ordered uuidv7() generators. Informed semantic-crosscheck v0.39.0 addition of uuidv4 and uuidv7 '
            'to tlp._VOLATILE so TLP and NoREC reject nondeterministic UUID generation in SQL differential checks.'
        ),
        label='MONOTONIC UUID ENTROPY',
        factualConcept=(
            'PostgreSQL 18 introduces built-in volatile uuidv4() and uuidv7() functions, guiding semantic-crosscheck '
            'v0.39.0 expansion of tlp._VOLATILE to refuse nondeterministic UUID calls in TLP and NoREC checks.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on deep matte obsidian: a precision-milled stepped brass bar '
            'rising cleanly in monotonic staircase increments from left to right beside a compact cluster of '
            'unnumbered blank faceted matte ceramic geometric icosahedra in muted terracotta and slate blue, warm '
            'directional key light. Generous dark margins, shallow depth of field, zero text, zero letters, zero '
            'numbers, zero pips, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/18/functions-uuid.html'),
        ],
    ),
    dict(
        index=343,
        slug='autodidact',
        id='arxiv:2611.20969',
        url='https://arxiv.org/abs/2611.20969',
        kind='paper',
        title='AutoDiDact: Input Reduction over Inferred Structure',
        year=2026,
        aliases=['AutoDiDact', 'arXiv:2611.20969', '2611.20969'],
        tags=['평가·테스트', 'SQL', '검증'],
        note=(
            'Input-reduction paper (Aarush Kumbhakern & Rahul Gopinath, 2026) demonstrating that structure-aware '
            'delta debugging avoids invalid intermediate trials caused by blind flat deletion. Conceptually informed '
            'semantic-crosscheck v0.39.0 FK-aware dependency_chunk_deletion DDMIN prelude in reduction.py, which '
            'deletes contiguous seed slices together with their exact reverse-FK dependency closure while keeping '
            'strict exact-closure replay_trace() verification and deletion_1_minimal guarantees.'
        ),
        label='DEPENDENCY CLOSURE PRUNING',
        factualConcept=(
            'AutoDiDact (arXiv:2611.20969) shows structure-aware delta debugging avoids invalid intermediate inputs '
            'that plague flat DDMIN, conceptually informing semantic-crosscheck v0.39.0 reverse-FK closure '
            'dependency_chunk_deletion prelude in reduction.py.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on dark graphite surface: a geometric anodized aluminum '
            'modular lattice where three linked peripheral dark titanium segments have detached cleanly together as '
            'a single pruned sub-unit sliding outward to one side, leaving a compact warm brushed-gold core lattice '
            'rigidly interlocked at the center with a faint amber seam glow. Generous dark margins, shallow depth of '
            'field, zero text, zero letters, zero numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://arxiv.org/abs/2611.20969'),
            ('CHANGELOG.md', '2611.20969'),
        ],
    ),
    dict(
        index=344,
        slug='disposable-app-integrity',
        id='arxiv:2610.36418',
        url='https://arxiv.org/abs/2610.36418',
        kind='paper',
        title='When the Application Layer Is Disposable: Putting Integrity Constraints Back in the Database',
        year=2026,
        aliases=['When the Application Layer Is Disposable', 'arXiv:2610.36418', '2610.36418'],
        tags=['SQL', '검증', '신뢰성'],
        note=(
            'Database integrity paper (Hasara Kalumin & Amol Deshpande, 2026) arguing that as AI-generated '
            'application layers become disposable, correctness invariants must live inside database constraints '
            '(UNIQUE NULLS NOT DISTINCT, multi-column CHECK, FK enforcement, and catalog hygiene). Conceptually '
            'informed semantic-crosscheck v0.39.0 Z3 constraint expressiveness and PG 17/18 catalog hygiene guards.'
        ),
        label='DATABASE INVARIANT PLINTH',
        factualConcept=(
            'Kalumin & Deshpande (arXiv:2610.36418) argue that disposable AI-authored application layers make '
            'database-enforced integrity constraints essential, conceptually informing semantic-crosscheck v0.39.0 '
            'PG 17/18 constraint hygiene and Z3 multi-column CHECK / UNIQUE NULLS NOT DISTINCT verification.'
        ),
        prompt=(
            'Minimalist 3:2 studio product photography on dark charcoal stone: a light translucent frosted-glass '
            'architectural shell suspended cleanly above a heavy precision-milled solid dark tungsten-steel '
            'foundation plinth with tight interlocking dovetail joints illuminated by a subtle deep cobalt-blue edge '
            'light inside the seams. Generous dark margins, shallow depth of field, zero text, zero letters, zero '
            'numbers, zero logos, zero watermarks, zero shields, zero padlocks.'
        ),
        cites=[
            ('docs/releases/v0.39.0.md', 'https://arxiv.org/abs/2610.36418'),
        ],
    ),
]

EXISTING_CROSSLINKS = [
    dict(
        id='url:https://www.postgresql.org/docs/17/sql-createfunction.html',
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/sql-createfunction.html'),
        ],
    ),
    dict(
        id='url:https://www.postgresql.org/docs/17/collation.html',
        cites=[
            ('docs/releases/v0.39.0.md', 'https://www.postgresql.org/docs/17/collation.html'),
        ],
    ),
]


def _git(repo: Path, *parts: str) -> str:
    return subprocess.check_output(['git', '-C', str(repo), *parts]).decode('utf-8')


def _find_first_line(lines: list[str], needle: str, file_path: str) -> tuple[int, str]:
    hits = [(idx, text) for idx, text in enumerate(lines, 1) if needle in text]
    if not hits:
        raise ValueError(f'Needle {needle!r} not found in {file_path}')
    return hits[0]


def _find_line_by_excerpt(
    read_lines,
    old_excerpt: str,
    old_line: int,
    rel_file: str,
    src_id: str,
) -> tuple[str, int, str]:
    lines = read_lines(rel_file)
    matches = [idx for idx, text in enumerate(lines, 1) if excerpt_of(text) == old_excerpt]
    if len(matches) == 1:
        idx = matches[0]
        return rel_file, idx, excerpt_of(lines[idx - 1])
    if len(matches) > 1:
        idx = min(matches, key=lambda i: abs(i - old_line))
        return rel_file, idx, excerpt_of(lines[idx - 1])
    # README.md rotates its latest-release highlight from v0.38.0 (shirudo) to v0.39.0;
    # repin shirudo's rotated README highlight to CHANGELOG.md's permanent v0.38.0 entry.
    if src_id == 'github:shirudo-dev/shirudo' and rel_file == 'README.md':
        ch_lines = read_lines('CHANGELOG.md')
        idx, text = _find_first_line(ch_lines, 'shirudo-dev/shirudo', 'semantic-crosscheck:CHANGELOG.md')
        return 'CHANGELOG.md', idx, excerpt_of(text)
    raise ValueError(f'Could not uniquely locate excerpt ({len(matches)} matches) in {rel_file} for {src_id}: {old_excerpt!r}')


def apply_update(sxc_root: Path, sxc_commit: str, cards_meta_path: Path, apply: bool) -> dict:
    if not re.fullmatch(r'[a-f0-9]{40}', sxc_commit):
        raise ValueError(f'Invalid commit SHA: {sxc_commit}')
    tag = SXC_SPEC['version']
    resolved = _git(sxc_root, 'rev-parse', '--verify', '--end-of-options', f'refs/tags/{tag}^{{commit}}').strip()
    if resolved != sxc_commit:
        raise ValueError(f'semantic-crosscheck refs/tags/{tag} resolves to {resolved}, expected {sxc_commit}')

    reg_path = ROOT / REGISTRY
    art_path = ROOT / ARTWORK
    registry = json.loads(reg_path.read_text(encoding='utf-8'))
    artwork = json.loads(art_path.read_text(encoding='utf-8'))
    cards_meta = json.loads(cards_meta_path.read_text(encoding='utf-8'))
    cards_by_index = {c['index']: c for c in cards_meta['cards']}
    pillow_ver = cards_meta['pillow_version']

    snap = registry['snapshots']['semantic-crosscheck']
    if snap['version'] != SXC_SPEC['prior_version'] or snap['commit'] != SXC_SPEC['prior_commit']:
        raise ValueError(
            f'Unexpected prior snapshot: {snap["version"]}@{snap["commit"]} '
            f'(expected {SXC_SPEC["prior_version"]}@{SXC_SPEC["prior_commit"]})'
        )

    @cache
    def read_lines(rel_file: str) -> list[str]:
        return _git(sxc_root, 'show', f'{sxc_commit}:{rel_file}').split('\n')

    rebound = 0
    moved = 0
    prefix = SXC_SPEC['prefix']
    old_commit = SXC_SPEC['prior_commit']
    url_re = re.compile(re.escape(prefix) + r'([0-9a-f]{40})/(.+)#L(\d+)$')

    for src in registry['sources']:
        for use in src['uses']:
            if use['plugin'] != 'semantic-crosscheck':
                continue
            for ev in use['evidence']:
                m = url_re.match(ev['url'])
                if not m:
                    raise ValueError(f'Unexpected evidence URL: {ev["url"]}')
                ev_commit, rel_file, old_line_s = m.group(1), m.group(2), m.group(3)
                if ev_commit != old_commit:
                    raise ValueError(f'Evidence commit mismatch: {ev_commit} != {old_commit}')
                old_line = int(old_line_s)
                new_file, new_line, new_excerpt = _find_line_by_excerpt(
                    read_lines, ev['excerpt'], old_line, rel_file, src['id']
                )
                if new_file != rel_file or new_line != old_line:
                    moved += 1
                ev['file'] = new_file
                ev['line'] = new_line
                ev['excerpt'] = new_excerpt
                ev['url'] = f'{prefix}{sxc_commit}/{new_file}#L{new_line}'
                rebound += 1

    snap.update(
        name=SXC_SPEC['name'],
        version=SXC_SPEC['version'],
        commit=sxc_commit,
        url=f'https://github.com/Technoetic/semantic-crosscheck/tree/{sxc_commit}',
    )

    existing_by_id = {s['id']: s for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s.get('keys', [s['id']])}
    existing_labels = {a['label'] for a in artwork['assets']}

    crosslinked_ids = []
    crosslinked_evidence_count = 0
    for link in EXISTING_CROSSLINKS:
        src = existing_by_id.get(link['id'])
        if src is None:
            raise ValueError(f'Expected existing source missing: {link["id"]}')
        sxc_use = next((u for u in src['uses'] if u['plugin'] == 'semantic-crosscheck'), None)
        if sxc_use is None:
            sxc_use = dict(plugin='semantic-crosscheck', role='reference', evidence=[])
            src['uses'].append(sxc_use)
        existing_urls = {row['url'] for row in sxc_use['evidence']}
        for rel_file, needle in link['cites']:
            lines = read_lines(rel_file)
            lineno, line_text = _find_first_line(lines, needle, f'semantic-crosscheck:{rel_file}')
            url = f'{prefix}{sxc_commit}/{rel_file}#L{lineno}'
            if url in existing_urls:
                raise ValueError(f'Duplicate crosslink evidence URL: {url}')
            sxc_use['evidence'].append(dict(file=rel_file, line=lineno, excerpt=excerpt_of(line_text), url=url))
            existing_urls.add(url)
            crosslinked_evidence_count += 1
        crosslinked_ids.append(link['id'])

    added_ids = []
    added_evidence_count = 0
    new_ev_by_id: dict[str, list[str]] = {}

    for item in NEW_SOURCES:
        ident = canonical_key(item['url'])
        if ident is None or ident['key'] != item['id']:
            raise ValueError(f'Canonical key mismatch for {item["id"]}: {ident}')
        if item['id'] in existing_by_id or item['id'] in existing_keys:
            raise ValueError(f'Source already exists: {item["id"]}')
        if item['label'] in existing_labels:
            raise ValueError(f'Duplicate artwork label: {item["label"]}')
        existing_labels.add(item['label'])

        ev_rows = []
        ev_urls = []
        for rel_file, needle in item['cites']:
            lines = read_lines(rel_file)
            lineno, line_text = _find_first_line(lines, needle, f'semantic-crosscheck:{rel_file}')
            url = f'{prefix}{sxc_commit}/{rel_file}#L{lineno}'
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
            uses=[dict(plugin='semantic-crosscheck', role='reference', evidence=ev_rows)],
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

    # Append strictly the 12 new records (card-333..card-344)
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
        crosslinked_ids=crosslinked_ids,
        crosslinked_evidence_count=crosslinked_evidence_count,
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
    parser.add_argument('--sxc-root', type=Path, required=True)
    parser.add_argument('--sxc-commit', required=True)
    parser.add_argument('--cards-meta', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    result = apply_update(args.sxc_root, args.sxc_commit, args.cards_meta, args.apply)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
