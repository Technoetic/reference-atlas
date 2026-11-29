"""Repin node-pg-defense to v0.4.0, add 35 net-new primary references from docs/references.md, and register card-287..321 artwork."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

from build_catalog import build, merge_sources
from reference_identity import canonical_key, validate_catalog
from update_av048_references import excerpt_of

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'node-pg-defense'
PLUGIN_NAME = 'Node PG Defense'
VERSION = 'v0.4.0'
PRIOR_VERSION = 'v0.3.0'
PRIOR_COMMIT = '3677b4bf1e2974c7f51515c78ca62021eeb6cc76'
REF_FILE = 'docs/references.md'

NEW_SOURCES = [{'id': 'github:porsager/postgres',
  'url': 'https://github.com/porsager/postgres',
  'kind': 'project',
  'title': 'Postgres.js (porsager/postgres)',
  'year': None,
  'aliases': ['Postgres.js', 'porsager/postgres'],
  'tags': ['SQL', '보안·안전'],
  'note': 'PostgreSQL client for Node.js using tagged template literals for default parameter binding with '
          'sql.unsafe() as an explicit raw-SQL boundary. Referenced by Node PG Defense v0.4.0 (Controls 04 and 06) for '
          'AST-backed raw escape-hatch detection in lib/js-scan.cjs; no code or runtime dependency is copied.'},
 {'id': 'github:gajus/slonik',
  'url': 'https://github.com/gajus/slonik',
  'kind': 'project',
  'title': 'Slonik (gajus/slonik)',
  'year': None,
  'aliases': ['Slonik', 'gajus/slonik'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL client for Node.js emphasizing tagged SQL templates, runtime type validation, and explicit '
          'sql.unsafe boundaries. Referenced by Node PG Defense v0.4.0 (Controls 04 and 06) for stack detection and '
          'raw-SQL escape-hatch scanning; no code or runtime dependency is copied.'},
 {'id': 'github:kysely-org/kysely',
  'url': 'https://github.com/kysely-org/kysely',
  'kind': 'project',
  'title': 'Kysely (kysely-org/kysely)',
  'year': None,
  'aliases': ['Kysely', 'kysely-org/kysely'],
  'tags': ['SQL', '보안·안전'],
  'note': 'Type-safe TypeScript SQL query builder with explicit sql.raw raw-SQL escape hatches. Referenced by Node PG '
          'Defense v0.4.0 (Controls 04 and 06) for AST-backed raw-fragment boundary auditing; no code or runtime '
          'dependency is copied.'},
 {'id': 'github:drizzle-team/drizzle-orm',
  'url': 'https://github.com/drizzle-team/drizzle-orm',
  'kind': 'project',
  'title': 'Drizzle ORM (drizzle-team/drizzle-orm)',
  'year': None,
  'aliases': ['Drizzle ORM', 'drizzle-orm', 'drizzle-team/drizzle-orm'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'TypeScript ORM with sql.raw and sql.identifier APIs. Referenced by Node PG Defense v0.4.0 (Controls 04, 06, '
          '10, and 30) for raw/identifier boundary scanning and offline lockfile floor checks against CVE-2026-39356 '
          '(<0.45.2 and <1.0.0-beta.20) in lib/advisories.cjs; no code or dependency is copied.'},
 {'id': 'github:vitaly-t/pg-promise',
  'url': 'https://github.com/vitaly-t/pg-promise',
  'kind': 'project',
  'title': 'pg-promise (vitaly-t/pg-promise)',
  'year': None,
  'aliases': ['pg-promise', 'vitaly-t/pg-promise'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL promise interface for Node.js featuring client-side query formatting modifiers (:raw, :value). '
          'Referenced by Node PG Defense v0.4.0 (Controls 04, 06, and 30) for raw-modifier review and offline '
          'version-floor checks against CVE-2025-29744 (<11.5.5) in lib/advisories.cjs.'},
 {'id': 'github:datalanche/node-pg-format',
  'url': 'https://github.com/datalanche/node-pg-format',
  'kind': 'project',
  'title': 'node-pg-format (datalanche/node-pg-format, archived)',
  'year': None,
  'aliases': ['pg-format', 'node-pg-format', 'datalanche/node-pg-format'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'Client-side PostgreSQL SQL string formatting utility archived upstream in 2022. Referenced by Node PG '
          'Defense v0.4.0 (Controls 06 and 30) to flag unquoted %s formatting and warn on archived pg-format '
          'dependencies in lockfiles via lib/advisories.cjs.'},
 {'id': 'github:timescale/pgspot',
  'url': 'https://github.com/timescale/pgspot',
  'kind': 'project',
  'title': 'pgspot (timescale/pgspot)',
  'year': None,
  'aliases': ['pgspot', 'timescale/pgspot'],
  'tags': ['SQL', '보안·안전', '검증'],
  'note': 'Open-source static security checker for PostgreSQL SQL scripts (including PS003 SECURITY DEFINER '
          'search_path checks). Referenced conceptually by Node PG Defense v0.4.0 (Controls 16 and 32) for '
          'zero-dependency SQL routine auditing in lib/sql-scan.cjs; no code or dependency is copied.'},
 {'id': 'github:supabase/splinter',
  'url': 'https://github.com/supabase/splinter',
  'kind': 'project',
  'title': 'Splinter (supabase/splinter)',
  'year': None,
  'aliases': ['Splinter', 'supabase/splinter'],
  'tags': ['SQL', '보안·안전', '검증'],
  'note': 'PostgreSQL schema and security linter cataloging rules for always-true RLS policies, views missing '
          'security_invoker (0010), mutable search_path (0011), and extensions installed in public (0014). Referenced '
          'conceptually by Node PG Defense v0.4.0 in lib/sql-scan.cjs; no code or dependency is copied.'},
 {'id': 'github:github/codeql',
  'url': 'https://github.com/github/codeql',
  'kind': 'project',
  'title': 'CodeQL (github/codeql)',
  'year': None,
  'aliases': ['CodeQL', 'github/codeql'],
  'tags': ['보안·안전', '검증'],
  'note': 'Semantic code analysis engine and public JavaScript security query suite covering SQL injection and '
          'disabled TLS certificate verification. Referenced conceptually by Node PG Defense v0.4.0 (Controls 24 and '
          '36) for Acorn AST static checks in lib/js-scan.cjs; no CodeQL code or runtime tool is bundled.'},
 {'id': 'github:semgrep/semgrep-rules',
  'url': 'https://github.com/semgrep/semgrep-rules',
  'kind': 'project',
  'title': 'Semgrep Rules (semgrep/semgrep-rules)',
  'year': None,
  'aliases': ['Semgrep Rules', 'semgrep/semgrep-rules'],
  'tags': ['보안·안전', '검증'],
  'note': 'Public static security rule repository covering Node.js raw SQL sinks and TLS verification bypasses '
          '(NODE_TLS_REJECT_UNAUTHORIZED). Referenced conceptually by Node PG Defense v0.4.0 (Controls 24 and 36) for '
          'zero-dependency AST and static pattern checks in lib/js-scan.cjs and lib/controls.cjs; no Semgrep rules or '
          'runtime binary are bundled.'},
 {'id': 'url:https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html',
  'url': 'https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html',
  'kind': 'article',
  'title': 'OWASP Database Security Cheat Sheet',
  'year': None,
  'aliases': ['OWASP Database Security Cheat Sheet'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'OWASP guidance for database transport encryption, strong authentication, credential isolation, and least '
          'privilege. Referenced by Node PG Defense v0.4.0 for the new Connection, Transport, and Operational Boundary '
          'controls (Controls 35-37).'},
 {'id': 'url:https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html',
  'url': 'https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html',
  'kind': 'article',
  'title': 'OWASP Transport Layer Security Cheat Sheet',
  'year': None,
  'aliases': ['OWASP TLS Cheat Sheet', 'OWASP Transport Layer Security Cheat Sheet'],
  'tags': ['보안·안전', '신뢰성'],
  'note': 'OWASP guidance requiring full TLS certificate chain and hostname validation and disallowing verification '
          'bypasses. Referenced by Node PG Defense v0.4.0 (Control 36) across AST, DSN, and server config checks.'},
 {'id': 'url:https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html',
  'url': 'https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html',
  'kind': 'article',
  'title': 'OWASP Secrets Management Cheat Sheet',
  'year': None,
  'aliases': ['OWASP Secrets Management Cheat Sheet'],
  'tags': ['보안·안전', '신뢰성'],
  'note': 'OWASP guidance on keeping credentials out of source files, Dockerfiles, and compose manifests. Referenced '
          'by Node PG Defense v0.4.0 (Control 35) for content-free hardcoded PostgreSQL credential detection in '
          'lib/js-scan.cjs and lib/config-scan.cjs.'},
 {'id': 'url:https://www.postgresql.org/docs/17/ssl-tcp.html',
  'url': 'https://www.postgresql.org/docs/17/ssl-tcp.html',
  'kind': 'article',
  'title': 'PostgreSQL 17 Documentation — 18.9. Secure TCP/IP Connections with SSL',
  'year': 2026,
  'aliases': ['PostgreSQL 17 ssl-tcp', 'PostgreSQL Secure TCP/IP SSL'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'Official PostgreSQL 17 documentation covering server TLS settings and sslmode=verify-full certificate and '
          'hostname verification. Referenced by Node PG Defense v0.4.0 (Control 36) for postgresql.conf and client TLS '
          'auditing.'},
 {'id': 'url:https://www.postgresql.org/docs/17/auth-pg-hba-conf.html',
  'url': 'https://www.postgresql.org/docs/17/auth-pg-hba-conf.html',
  'kind': 'article',
  'title': 'PostgreSQL 17 Documentation — 20.1. The pg_hba.conf File',
  'year': 2026,
  'aliases': ['PostgreSQL 17 pg_hba.conf', 'auth-pg-hba-conf'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'Official PostgreSQL 17 reference for pg_hba.conf record types, CIDR rules, and authentication methods. '
          'Referenced by Node PG Defense v0.4.0 (Controls 36 and 37) for static pg_hba.conf auditing in '
          'lib/config-scan.cjs.'},
 {'id': 'url:https://www.postgresql.org/docs/17/auth-password.html',
  'url': 'https://www.postgresql.org/docs/17/auth-password.html',
  'kind': 'article',
  'title': 'PostgreSQL 17 Documentation — 20.5. Password Authentication',
  'year': 2026,
  'aliases': ['PostgreSQL 17 Password Authentication', 'scram-sha-256'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'Official PostgreSQL 17 documentation on password_encryption = scram-sha-256 and deprecating MD5 hashes. '
          'Referenced by Node PG Defense v0.4.0 (Control 37) for postgresql.conf and pgbouncer.ini authentication '
          'configuration checks.'},
 {'id': 'url:https://www.postgresql.org/docs/17/logicaldecoding-explanation.html',
  'url': 'https://www.postgresql.org/docs/17/logicaldecoding-explanation.html',
  'kind': 'article',
  'title': 'PostgreSQL 17 Documentation — 47.2. Logical Decoding Concepts',
  'year': 2026,
  'aliases': ['PostgreSQL 17 Logical Decoding', 'logicaldecoding-explanation'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'Official PostgreSQL 17 guide to logical decoding slots, output plugins, and REPLICATION privilege '
          'boundaries. Referenced by Node PG Defense v0.4.0 (Control 38) for logical decoding plugin review.'},
 {'id': 'url:https://node-postgres.com/features/ssl',
  'url': 'https://node-postgres.com/features/ssl',
  'kind': 'article',
  'title': 'node-postgres Documentation — SSL',
  'year': None,
  'aliases': ['node-postgres SSL', 'pg-connection-string sslmode'],
  'tags': ['SQL', '보안·안전'],
  'note': 'Official node-postgres SSL documentation covering rejectUnauthorized and explicit sslmode=verify-full '
          'semantics ahead of pg v9 / pg-connection-string v3. Referenced by Node PG Defense v0.4.0 (Controls 30 and '
          '36).'},
 {'id': 'url:https://knvd.krcert.or.kr/info/cve',
  'url': 'https://knvd.krcert.or.kr/info/cve',
  'kind': 'article',
  'title': 'KISA KNVD (Korea National Vulnerability Database — CVE Portal)',
  'year': None,
  'aliases': ['KISA KNVD', 'KNVD', '사이버 보안 취약점 정보 포털'],
  'tags': ['보안·안전', '신뢰성'],
  'note': 'Korea Internet & Security Agency (KISA) National Vulnerability Database CVE portal used to cross-check '
          '2025-2026 PostgreSQL, PgBouncer, and Node.js ORM vulnerability floors in Node PG Defense v0.4.0 (Controls '
          '30 and 38).'},
 {'id': 'url:https://www.postgresql.org/support/security/CVE-2025-1094',
  'url': 'https://www.postgresql.org/support/security/CVE-2025-1094/',
  'kind': 'article',
  'title': 'PostgreSQL Security Information — CVE-2025-1094 (Quoting API Invalid UTF-8 SQL Injection)',
  'year': 2025,
  'aliases': ['CVE-2025-1094', 'PostgreSQL CVE-2025-1094'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL security advisory for CVE-2025-1094 where quoting APIs failed to neutralize invalid UTF-8 '
          'sequences, enabling SQL injection in callers relying on client-side quoting rather than parameter binding '
          '(patched in 17.3). Referenced by Node PG Defense v0.4.0 (Controls 06 and 30).'},
 {'id': 'url:https://www.postgresql.org/support/security/CVE-2025-8714',
  'url': 'https://www.postgresql.org/support/security/CVE-2025-8714/',
  'kind': 'article',
  'title': 'PostgreSQL Security Information — CVE-2025-8714 (Untrusted pg_dump Client Code Execution)',
  'year': 2025,
  'aliases': ['CVE-2025-8714', 'PostgreSQL CVE-2025-8714'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL security advisory for CVE-2025-8714 where malicious pg_dump outputs execute arbitrary code on '
          'the restoring client via psql meta-commands. Referenced by Node PG Defense v0.4.0 (Controls 30 and 38).'},
 {'id': 'url:https://www.postgresql.org/support/security/CVE-2025-8715',
  'url': 'https://www.postgresql.org/support/security/CVE-2025-8715/',
  'kind': 'article',
  'title': 'PostgreSQL Security Information — CVE-2025-8715 (Newlines in Object Names during pg_dump)',
  'year': 2025,
  'aliases': ['CVE-2025-8715', 'PostgreSQL CVE-2025-8715'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL security advisory for CVE-2025-8715 involving newline injection in object names emitted by '
          'pg_dump leading to client-side command execution. Referenced by Node PG Defense v0.4.0 (Controls 30 and '
          '38).'},
 {'id': 'url:https://www.postgresql.org/support/security/CVE-2026-18408',
  'url': 'https://www.postgresql.org/support/security/CVE-2026-18408/',
  'kind': 'article',
  'title': 'PostgreSQL Security Information — CVE-2026-18408 (psql \\unrestrict Restore Bypass)',
  'year': 2026,
  'aliases': ['CVE-2026-18408', 'PostgreSQL CVE-2026-18408'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL security advisory for CVE-2026-18408 covering bypass of psql \\restrict protections during '
          'untrusted dump restoration (patched in 18.6/17.11). Referenced by Node PG Defense v0.4.0 (Controls 30 and '
          '38).'},
 {'id': 'url:https://www.postgresql.org/support/security/CVE-2026-6471',
  'url': 'https://www.postgresql.org/support/security/CVE-2026-6471/',
  'kind': 'article',
  'title': 'PostgreSQL Security Information — CVE-2026-6471 (Logical Decoding Missing Authorization dlopen)',
  'year': 2026,
  'aliases': ['CVE-2026-6471', 'PostgreSQL CVE-2026-6471'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL security advisory for CVE-2026-6471 where missing authorization in logical decoding enabled '
          'arbitrary shared-library dlopen execution (patched in 18.6/17.11). Referenced by Node PG Defense v0.4.0 '
          '(Controls 30 and 38).'},
 {'id': 'url:https://www.postgresql.org/support/security/CVE-2026-15741',
  'url': 'https://www.postgresql.org/support/security/CVE-2026-15741/',
  'kind': 'article',
  'title': 'PostgreSQL Security Information — CVE-2026-15741 (EXTRACT() Expression Deparse SQL Injection)',
  'year': 2026,
  'aliases': ['CVE-2026-15741', 'PostgreSQL CVE-2026-15741'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL security advisory for CVE-2026-15741 documenting SQL injection when deparsing EXTRACT() '
          'expressions (patched in 18.6/17.11). Referenced by Node PG Defense v0.4.0 (Control 30) in '
          'lib/advisories.cjs.'},
 {'id': 'url:https://www.postgresql.org/support/security/CVE-2026-120154',
  'url': 'https://www.postgresql.org/support/security/CVE-2026-120154/',
  'kind': 'article',
  'title': 'PostgreSQL Security Information — CVE-2026-120154 (INSERT ON CONFLICT DO UPDATE RLS Bypass)',
  'year': 2026,
  'aliases': ['CVE-2026-120154', 'PostgreSQL CVE-2026-120154'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'PostgreSQL security advisory for CVE-2026-120154 where INSERT ... ON CONFLICT DO UPDATE could read rows '
          'disallowed by RLS SELECT policies (patched in 18.7/17.12/16.16/15.20/14.25). Referenced by Node PG Defense '
          'v0.4.0 (Controls 19 and 30).'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-107350',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2026-107350',
  'kind': 'article',
  'title': 'CVE-2026-107350 — PgBouncer SCRAM Authentication Bypass via Second StartupMessage',
  'year': 2026,
  'aliases': ['CVE-2026-107350', 'PgBouncer CVE-2026-107350'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2026-107350 documenting SCRAM authentication bypass in PgBouncer 1.17.0 through 1.26.0 '
          '(patched in 1.26.1). Referenced by Node PG Defense v0.4.0 (Controls 03, 30, and 37) for container image tag '
          'floor checks in lib/advisories.cjs.'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2025-29744',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2025-29744',
  'kind': 'article',
  'title': 'CVE-2025-29744 — pg-promise Negative-Number Double-Dash SQL Comment Injection',
  'year': 2025,
  'aliases': ['CVE-2025-29744', 'pg-promise CVE-2025-29744'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2025-29744 where pg-promise <11.5.5 could turn unary minus plus negative numeric '
          'substitution into a SQL -- comment. Referenced by Node PG Defense v0.4.0 (Controls 06 and 30) in '
          'lib/advisories.cjs.'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-39356',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2026-39356',
  'kind': 'article',
  'title': 'CVE-2026-39356 — Drizzle ORM escapeName() SQL Identifier Injection',
  'year': 2026,
  'aliases': ['CVE-2026-39356', 'drizzle-orm CVE-2026-39356'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2026-39356 covering SQL identifier injection in drizzle-orm escapeName() prior to '
          '0.45.2 and 1.0.0-beta.20. Referenced by Node PG Defense v0.4.0 (Controls 10 and 30) in lib/advisories.cjs.'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-30951',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2026-30951',
  'kind': 'article',
  'title': 'CVE-2026-30951 — Sequelize v6 JSON/JSONB Cast-Type SQL Injection',
  'year': 2026,
  'aliases': ['CVE-2026-30951', 'sequelize CVE-2026-30951'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2026-30951 documenting JSON/JSONB :: cast-splitting SQL injection in Sequelize 6.x '
          'prior to 6.37.8. Referenced by Node PG Defense v0.4.0 (Controls 13 and 30) in lib/advisories.cjs.'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-34220',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2026-34220',
  'kind': 'article',
  'title': 'CVE-2026-34220 — MikroORM SQL Injection via Crafted Raw Query Fragment Objects',
  'year': 2026,
  'aliases': ['CVE-2026-34220', 'MikroORM CVE-2026-34220'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2026-34220 documenting SQL injection via specially crafted raw query fragment objects '
          'in MikroORM (patched in 6.6.16 and 7.1.7). Referenced by Node PG Defense v0.4.0 in lib/advisories.cjs for '
          '@mikro-orm/core and @mikro-orm/postgresql version floors.'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-44680',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2026-44680',
  'kind': 'article',
  'title': 'CVE-2026-44680 — MikroORM/Knex Runtime-Controlled Identifier and JSON Path SQL Injection',
  'year': 2026,
  'aliases': ['CVE-2026-44680', 'MikroORM CVE-2026-44680'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2026-44680 covering SQL injection via runtime-controlled identifiers and JSON path '
          'keys in MikroORM/Knex (checked in lib/advisories.cjs at @mikro-orm/knex >= 6.6.14, @mikro-orm/sql >= '
          '7.0.14, and combined @mikro-orm/postgresql >= 6.6.16 / 7.1.7).'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-84993',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2026-84993',
  'kind': 'article',
  'title': 'CVE-2026-84993 — MikroORM SQL Injection via Unvalidated orderBy Sort Direction',
  'year': 2026,
  'aliases': ['CVE-2026-84993', 'MikroORM CVE-2026-84993'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2026-84993 documenting SQL injection via unvalidated orderBy sort directions in '
          'MikroORM (patched in 6.6.16 and 7.1.7). Referenced by Node PG Defense v0.4.0 (Controls 10, 13, and 30).'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-104872',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2026-104872',
  'kind': 'article',
  'title': 'CVE-2026-104872 — OpenTelemetry Knex Instrumentation Database Username Exposure in Spans',
  'year': 2026,
  'aliases': ['CVE-2026-104872', 'OpenTelemetry Knex db.user exposure'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2026-104872 where OpenTelemetry Knex instrumentation exposed database usernames in '
          'span attributes. Referenced by Node PG Defense v0.4.0 (Control 27) for telemetry and query-log redaction '
          'checks.'},
 {'id': 'url:https://nvd.nist.gov/vuln/detail/CVE-2025-48757',
  'url': 'https://nvd.nist.gov/vuln/detail/CVE-2025-48757',
  'kind': 'article',
  'title': 'CVE-2025-48757 — Broken Access Control via Missing or Permissive PostgreSQL RLS Policies',
  'year': 2025,
  'aliases': ['CVE-2025-48757', 'RLS missing policy broken access control'],
  'tags': ['SQL', '보안·안전', '신뢰성'],
  'note': 'NVD advisory for CVE-2025-48757 illustrating broken access control from missing or overly permissive '
          'PostgreSQL/Supabase Row-Level Security policies. Referenced by Node PG Defense v0.4.0 (Control 19) in '
          'lib/sql-scan.cjs.'}]

CARD_SPECS = [{'index': 287,
  'sourceId': 'github:porsager/postgres',
  'title': 'Postgres.js (porsager/postgres)',
  'kind': 'project',
  'label': 'TAGGED TEMPLATE ISOLATION',
  'factualConcept': 'Postgres.js binds tagged template expressions as PostgreSQL protocol parameters by default while '
                    'exposing sql.unsafe() as an explicit raw-SQL escape hatch; Node PG Defense v0.4.0 inspects '
                    'sql.unsafe() calls via Acorn AST scanning in lib/js-scan.cjs and lib/controls.cjs (Controls 04 '
                    'and 06).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing Postgres.js tagged-template parameter isolation versus sql.unsafe raw bypass. On a '
            'near-black olive seamless tabletop (#10130f), a precision brushed-graphite dual-lane calibration tray '
            'holds a row of clear crystal tagged-template interlock tiles glowing softly with warm peach-amber '
            '(#ffbf83) sealed data beads underneath, separated by a raised machined-silver safety curb from a single '
            'frosted red-amber raw bypass channel blocked by an articulated metallic shutter gate; crisp glass '
            'refraction, museum-grade scientific instrument lighting, shallow depth of field, centered crop-safe '
            'composition with generous dark olive margins.',
  'output': 'media/cards/card-287-postgres-js.webp',
  'sourceSha256': 'f940fb1a0d954cbf6e744471787060bb2d6fa342b28857c890b5356a7b1b65c5',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/porsager/postgres'},
 {'index': 288,
  'sourceId': 'github:gajus/slonik',
  'title': 'Slonik (gajus/slonik)',
  'kind': 'project',
  'label': 'TYPED QUERY INTERCEPTOR',
  'factualConcept': 'Slonik enforces tagged SQL templates with runtime schema validation (sql.type) and explicit '
                    'sql.unsafe boundaries; Node PG Defense v0.4.0 detects slonik stacks in lib/workspace.cjs and '
                    'flags sql.unsafe calls in lib/js-scan.cjs and lib/controls.cjs (Controls 04 and 06).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing Slonik runtime type-checked PostgreSQL query composition versus sql.unsafe '
            'boundaries. On a near-black olive seamless tabletop (#10130f), a machined brushed-graphite optical '
            'metrology rail features three precision anodized titanium aperture rings aligning translucent warm-amber '
            '(#ffbf83) hexagonal crystal blocks representing runtime type validation, while a single irregular frosted '
            'glass prism at the far rail entrance is stopped cleanly at an optical calibration collar; dramatic soft '
            'studio rim lighting, tactile metal and crystal refraction, shallow depth of field, centered crop-safe '
            'composition with generous dark olive margins.',
  'output': 'media/cards/card-288-slonik.webp',
  'sourceSha256': '6ee26263d438efca39ea6d0f08a590210b3c71caffdb33288159da6e8cdbaec3',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/gajus/slonik'},
 {'index': 289,
  'sourceId': 'github:kysely-org/kysely',
  'title': 'Kysely (kysely-org/kysely)',
  'kind': 'project',
  'label': 'TYPED BUILDER ESCAPE HATCH',
  'factualConcept': 'Kysely provides a type-safe TypeScript SQL query builder while exposing sql.raw for '
                    'unparameterized SQL fragments; Node PG Defense v0.4.0 flags dynamic sql.raw calls via Acorn AST '
                    'scanning in lib/js-scan.cjs and lib/controls.cjs (Controls 04 and 06).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing Kysely type-safe SQL query builder blocks and explicit sql.raw boundary markers. On '
            'a near-black olive seamless tabletop (#10130f), four interlocking brushed-silver modular dovetail builder '
            'blocks snap together along a dark-graphite alignment beam with warm-amber (#ffbf83) optical dowel pins '
            'locking each joint flush, while one detached frosted glass wedge sits inside a separate chamfered '
            'titanium inspection cradle off to the side; museum-grade industrial still life, crisp specular edges, '
            'shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-289-kysely.webp',
  'sourceSha256': 'cac74c108f2734e6e210af7f41af98151f99c4d98f2e7190d61be9e29d4a219b',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/kysely-org/kysely'},
 {'index': 290,
  'sourceId': 'github:drizzle-team/drizzle-orm',
  'title': 'Drizzle ORM (drizzle-team/drizzle-orm)',
  'kind': 'project',
  'label': 'DRIZZLE IDENTIFIER GUARD',
  'factualConcept': 'Drizzle ORM exposes sql.raw and sql.identifier boundaries and fixed escapeName() identifier '
                    'injection (CVE-2026-39356) in 0.45.2 / 1.0.0-beta.20; Node PG Defense v0.4.0 checks '
                    'raw/identifier calls in lib/js-scan.cjs and enforces offline version floors in lib/advisories.cjs '
                    '(Controls 04, 06, 10, 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing Drizzle ORM typed SQL builder and escaped identifier guardrails. On a near-black '
            'olive seamless tabletop (#10130f), a sleek curved brushed-graphite manifold channels twin parallel clear '
            'optical-glass streams studded with warm-amber (#ffbf83) faceted crystal droplets into precision '
            'cylindrical delimiter sleeves machined from satin silver, with a twin-jaw caliper gate inspecting each '
            'droplet sleeve at the junction; crisp optical caustics, soft studio key and rim light, shallow depth of '
            'field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-290-drizzle-orm.webp',
  'sourceSha256': '70b383aa38a6a519092fab99e29e258ff4d43bc18c8cc7129df63d7d73193ba1',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/drizzle-team/drizzle-orm'},
 {'index': 291,
  'sourceId': 'github:vitaly-t/pg-promise',
  'title': 'pg-promise (vitaly-t/pg-promise)',
  'kind': 'project',
  'label': 'PROMISE QUERY FORMATTER',
  'factualConcept': 'pg-promise supports client-side formatting modifiers (:raw, :value) and patched negative-number '
                    'comment injection (CVE-2025-29744) in 11.5.5; Node PG Defense v0.4.0 detects pg-promise stacks, '
                    'flags raw/value modifiers, and checks lockfiles against 11.5.5 in lib/advisories.cjs (Controls '
                    '04, 06, 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing pg-promise client-side query formatting and parameter substitution guardrails. On a '
            'near-black olive seamless tabletop (#10130f), a brushed-graphite mechanical slide-rule formatter displays '
            'a row of machined silver index slots receiving smooth warm-amber (#ffbf83) cylindrical glass tokens '
            'through precision guide funnels, while an unshielded raw-insertion slot on the side is capped by a '
            'satin-titanium safety cover plate; crisp studio macro lighting, optical glass reflections, shallow depth '
            'of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-291-pg-promise.webp',
  'sourceSha256': '357bc8556c9a795a80300e7f373f91dd14d45df7aaf0ab32be275b5a20c5e5de',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/vitaly-t/pg-promise'},
 {'index': 292,
  'sourceId': 'github:datalanche/node-pg-format',
  'title': 'node-pg-format (datalanche/node-pg-format, archived)',
  'kind': 'project',
  'label': 'ARCHIVED STRING FORMATTER',
  'factualConcept': 'datalanche/node-pg-format (archived in 2022) formats SQL strings client-side including unquoted '
                    '%s; Node PG Defense v0.4.0 flags unquoted %s formatting in Control 06 and surfaces '
                    'archived-package maintenance advisories for pg-format in lib/advisories.cjs (Control 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing an archived legacy SQL string-formatting utility (node-pg-format) placed behind an '
            'archival caution boundary. On a near-black olive seamless tabletop (#10130f), an aged dark-bronze '
            'mechanical stencil wheel rests sealed inside a thick frosted optical-glass vitrine box with '
            'satin-graphite corner clasps, casting a soft muted warm-amber (#ffbf83) glow beneath a calm silver '
            'inspection bar separating the retired instrument from an open foreground path; tactile vintage metal and '
            'frosted glass contrast, moody studio rim lighting, shallow depth of field, centered crop-safe composition '
            'with generous dark olive margins.',
  'output': 'media/cards/card-292-node-pg-format.webp',
  'sourceSha256': '44d9196529b25d276d1d398ebae722474971706fa1d090af29de880f4e9f4c4c',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/datalanche/node-pg-format'},
 {'index': 293,
  'sourceId': 'github:timescale/pgspot',
  'title': 'pgspot (timescale/pgspot)',
  'kind': 'project',
  'label': 'SQL SCRIPT SPOT CHECKER',
  'factualConcept': 'pgspot statically spots security issues in PostgreSQL SQL scripts such as SECURITY DEFINER '
                    'routines missing a pinned SET search_path (PS003); Node PG Defense v0.4.0 implements '
                    'zero-dependency multi-line SECURITY DEFINER routine attribute extraction in lib/sql-scan.cjs '
                    '(Controls 16 and 32).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing pgspot static security scanning of PostgreSQL SQL scripts and SECURITY DEFINER '
            'search_path pinning. On a near-black olive seamless tabletop (#10130f), a precision brushed-graphite '
            'optical inspection loupe mounted on an articulated silver gantry hovers over three stacked translucent '
            'crystal script wafers: two aligned wafers lock cleanly onto twin steel dowel pins while a third '
            'misaligned wafer glowing warm peach-amber (#ffbf83) is highlighted by a focused circular spotlight beam '
            'from the overhead lens; crisp optical refraction, studio rim lighting, shallow depth of field, centered '
            'crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-293-pgspot.webp',
  'sourceSha256': '5ed39608ce73dcf8b38aefb216baf034b19fff17a6728c4c71e1be8ea62faeae',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/timescale/pgspot'},
 {'index': 294,
  'sourceId': 'github:supabase/splinter',
  'title': 'Splinter (supabase/splinter)',
  'kind': 'project',
  'label': 'SCHEMA LINT ADVISOR',
  'factualConcept': 'Supabase Splinter defines PostgreSQL security lints including always-true RLS policies, views '
                    'without security_invoker (0010), mutable function search_path (0011), and extensions in public '
                    '(0014); Node PG Defense v0.4.0 implements offline SQL static checks for these patterns in '
                    'lib/sql-scan.cjs (Controls 16, 19, 32).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing Supabase Splinter PostgreSQL schema security linter checking RLS policies, views, '
            'and public extensions. On a near-black olive seamless tabletop (#10130f), a stepped brushed-graphite '
            'architectural schema model shows layered translucent glass table slabs separated by crisp silver '
            'horizontal divider plates; a slender metallic inspection probe with a warm-amber (#ffbf83) optical tip '
            'tests a gap where one divider plate is missing between two frosted view strata; clean geometric '
            'craftsmanship, soft directional studio light, shallow depth of field, centered crop-safe composition with '
            'generous dark olive margins.',
  'output': 'media/cards/card-294-splinter.webp',
  'sourceSha256': '8ad79cbfd1b3629e185c6e2dfa6d4ed6588e5447b85719510743574996b693d5',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/supabase/splinter'},
 {'index': 295,
  'sourceId': 'github:github/codeql',
  'title': 'CodeQL (github/codeql)',
  'kind': 'project',
  'label': 'SEMANTIC SINK DATAFLOW',
  'factualConcept': 'GitHub CodeQL documents JavaScript SQL-injection and disabled TLS certificate verification '
                    '(rejectUnauthorized: false) query patterns; Node PG Defense v0.4.0 adapts zero-dependency Acorn '
                    'AST checks for TLS verification downgrades and raw SQL sinks in lib/js-scan.cjs (Controls 24 and '
                    '36).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CodeQL static semantic query analysis tracing JavaScript sources to SQL and TLS '
            'sinks. On a near-black olive seamless tabletop (#10130f), an intricate brushed-graphite breadboard holds '
            'a three-dimensional lattice of polished silver nodes linked by fine illuminated warm-amber (#ffbf83) '
            'fiber-optic filaments tracing a single continuous luminous path from a crystal source cube through '
            'intermediate prism relays to a recessed cylindrical sink collector; museum-grade scientific optics still '
            'life, soft rim lighting, shallow depth of field, centered crop-safe composition with generous dark olive '
            'margins.',
  'output': 'media/cards/card-295-codeql.webp',
  'sourceSha256': 'c9d7fa2ac3981a7a8319ec65af491d34307626532418d506feb2561d5461e364',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/github/codeql'},
 {'index': 296,
  'sourceId': 'github:semgrep/semgrep-rules',
  'title': 'Semgrep Rules (semgrep/semgrep-rules)',
  'kind': 'project',
  'label': 'PATTERN RULE TEMPLATES',
  'factualConcept': 'Semgrep community rules catalog Node.js raw SQL sink patterns and NODE_TLS_REJECT_UNAUTHORIZED=0 '
                    'bypass checks; Node PG Defense v0.4.0 implements pure-JS AST and static pattern checks for these '
                    'patterns in lib/js-scan.cjs and lib/controls.cjs (Controls 24 and 36) with zero external '
                    'dependencies.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing Semgrep community static security pattern rules inspecting Node.js code trees. On a '
            'near-black olive seamless tabletop (#10130f), a series of three graduated brushed-silver perforated '
            'stencil plates stand upright along a matte-graphite optical bench; a warm peach-amber (#ffbf83) '
            'collimated light beam passes straight through matching geometric cutouts in the first two crystal rule '
            'templates and stops cleanly against an opaque graphite blocker on the third; crisp shadows and glass '
            'refraction, studio rim lighting, shallow depth of field, centered crop-safe composition with generous '
            'dark olive margins.',
  'output': 'media/cards/card-296-semgrep-rules.webp',
  'sourceSha256': 'b994b4623c727f410e5df53af9a69b12e8f90092ca0230405ca9d9585abc9578',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://github.com/semgrep/semgrep-rules'},
 {'index': 297,
  'sourceId': 'url:https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html',
  'title': 'OWASP Database Security Cheat Sheet',
  'kind': 'article',
  'label': 'DATABASE SECURITY LAYERS',
  'factualConcept': 'The OWASP Database Security Cheat Sheet specifies transport encryption, strong authentication, '
                    'credential separation, and least-privilege DB hardening; Node PG Defense v0.4.0 operationalizes '
                    'these layers across Controls 35, 36, and 37 (lib/js-scan.cjs, lib/config-scan.cjs, '
                    'lib/controls.cjs).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing OWASP Database Security Cheat Sheet layered defense architecture (transport, auth, '
            'least privilege, secrets). On a near-black olive seamless tabletop (#10130f), four concentric nested '
            'octagonal brushed-graphite and frosted-glass architectural rings surround a calm luminous warm-amber '
            '(#ffbf83) core cylinder at the center, each ring stepped cleanly upward with satin-silver calibration '
            'bevels symbolizing defense in depth; minimalist museum photography, soft overhead and rim illumination, '
            'shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-297-owasp-db-security.webp',
  'sourceSha256': 'fcd49813206d0ab0730d518e55fbcb70d1a75e4a02ab51600c05977f64905943',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html'},
 {'index': 298,
  'sourceId': 'url:https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html',
  'title': 'OWASP Transport Layer Security Cheat Sheet',
  'kind': 'article',
  'label': 'CERTIFICATE CHAIN ENFORCEMENT',
  'factualConcept': 'The OWASP TLS Cheat Sheet mandates full certificate chain and hostname verification and forbids '
                    'disabling TLS validation; Node PG Defense v0.4.0 enforces Control 36 across JS AST '
                    '(rejectUnauthorized: false, NODE_TLS_REJECT_UNAUTHORIZED=0), DSNs '
                    '(sslmode=disable/no-verify/uselibpqcompat), and DB configs.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing OWASP Transport Layer Security Cheat Sheet certificate chain and encrypted channel '
            'verification. On a near-black olive seamless tabletop (#10130f), a thick-walled clear borosilicate glass '
            'optical tube bridges two precision machined brushed-graphite bulkhead flanges; inside the sealed glass '
            'conduit, a steady warm peach-amber (#ffbf83) light beam passes through three aligned crystal verification '
            'rings seated flush in titanium mounts; crisp optical clarity, dramatic studio rim lighting, shallow depth '
            'of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-298-owasp-tls.webp',
  'sourceSha256': '701eee48e5d2efb88b167a995f398e3f3727599889a9e39735f44b258096bcd5',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html'},
 {'index': 299,
  'sourceId': 'url:https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html',
  'title': 'OWASP Secrets Management Cheat Sheet',
  'kind': 'article',
  'label': 'EXTERNALIZED SECRET VAULT',
  'factualConcept': 'The OWASP Secrets Management Cheat Sheet directs removing hardcoded credentials from source code '
                    'and container manifests in favor of external secret injection; Node PG Defense v0.4.0 adds '
                    'Control 35 content-free detection of hardcoded PostgreSQL DSNs, literal passwords, and '
                    'compose/Dockerfile secrets.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing OWASP Secrets Management Cheat Sheet separating credentials from source code into '
            'sealed vaults. On a near-black olive seamless tabletop (#10130f), a brushed-graphite sealed vault capsule '
            'with precision knurled silver end-caps encloses a warm glowing peach-amber (#ffbf83) optical crystal core '
            'safely off to the side, while an open clear glass source-code slab rests cleanly empty of embedded '
            'capsules on twin satin titanium brackets in the foreground; crisp glass refraction, soft studio rim '
            'light, shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-299-owasp-secrets.webp',
  'sourceSha256': 'e906bbfd15b28305e58339e5c7a40181db914cfeb92fcc0b30bf7a15c1719674',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html'},
 {'index': 300,
  'sourceId': 'url:https://www.postgresql.org/docs/17/ssl-tcp.html',
  'title': 'PostgreSQL 17 Documentation — 18.9. Secure TCP/IP Connections with SSL',
  'kind': 'article',
  'label': 'VERIFIED TLS TRANSPORT',
  'factualConcept': 'PostgreSQL 17 Section 18.9 defines server SSL configuration (ssl = on) and client '
                    'sslmode=verify-full certificate and hostname verification; Node PG Defense v0.4.0 audits '
                    'postgresql.conf ssl = off and weak client sslmode parameters in Control 36 (lib/config-scan.cjs, '
                    'lib/js-scan.cjs).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing PostgreSQL 17 Secure TCP/IP Connections with SSL (verify-full server identity and '
            'encrypted channel). On a near-black olive seamless tabletop (#10130f), two heavy brushed-graphite coaxial '
            'terminal drums face each other across a precision optical-glass tunnel wrapped in spiral satin-silver '
            'shielding; a focused warm peach-amber (#ffbf83) laser beam travels dead-center through twin crystal '
            'alignment disks confirming exact end-to-end match; museum-grade scientific optics still life, soft key '
            'and rim light, shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-300-pg17-ssl-tcp.webp',
  'sourceSha256': '086bdde5e18d366d7b48f3e3ed515d7afa72f439c759421266dd8f5100f4e5bb',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/docs/17/ssl-tcp.html'},
 {'index': 301,
  'sourceId': 'url:https://www.postgresql.org/docs/17/auth-pg-hba-conf.html',
  'title': 'PostgreSQL 17 Documentation — 20.1. The pg_hba.conf File',
  'kind': 'article',
  'label': 'HOST-BASED AUTH MATRIX',
  'factualConcept': 'PostgreSQL 17 Section 20.1 defines pg_hba.conf hostssl enforcement, CIDR scoping, and '
                    'authentication methods; Node PG Defense v0.4.0 scans pg_hba.conf in lib/config-scan.cjs for '
                    'hostnossl, trust, plaintext password, md5, and wildcard 0.0.0.0/0 or ::/0 entries (Controls 36 '
                    'and 37).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing PostgreSQL 17 pg_hba.conf host-based authentication rules filtering subnets and '
            'authentication methods. On a near-black olive seamless tabletop (#10130f), a stepped brushed-graphite '
            'rule-matrix gate holds five staggered satin-silver mechanical sluice baffles arranged in strict '
            'top-to-bottom priority order; two broad matte dark blocks representing unencrypted wildcard entry are '
            'stopped firmly at the outer lip, while a single narrow translucent warm-amber (#ffbf83) crystal key rod '
            'slides smoothly through the innermost precision aperture; crisp tactile metal craftsmanship, studio rim '
            'light, shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-301-pg17-hba-conf.webp',
  'sourceSha256': '75b8121463d7a9caecfb0e93640e23bead3eb62e4827ad9d686bf7fb83d68019',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/docs/17/auth-pg-hba-conf.html'},
 {'index': 302,
  'sourceId': 'url:https://www.postgresql.org/docs/17/auth-password.html',
  'title': 'PostgreSQL 17 Documentation — 20.5. Password Authentication',
  'kind': 'article',
  'label': 'SCRAM PASSWORD EXCHANGE',
  'factualConcept': 'PostgreSQL 17 Section 20.5 documents SCRAM-SHA-256 password authentication and deprecation of '
                    'legacy MD5 hashes; Node PG Defense v0.4.0 checks postgresql.conf password_encryption = md5 and '
                    'pgbouncer.ini auth_type = md5/trust/any/plain in lib/config-scan.cjs (Control 37).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing PostgreSQL 17 SCRAM-SHA-256 password authentication replacing legacy MD5 hashes. On '
            'a near-black olive seamless tabletop (#10130f), a multi-chamber brushed-graphite optical '
            'challenge-response resonator pairs two synchronized crystal diffraction chambers linked by twin warm '
            'peach-amber (#ffbf83) light fibers, while an older cracked frosted-glass cylindrical dial sits retired '
            'and unlit outside the silver calibration frame; crisp optical caustics, museum-grade scientific '
            'instrument lighting, shallow depth of field, centered crop-safe composition with generous dark olive '
            'margins.',
  'output': 'media/cards/card-302-pg17-auth-password.webp',
  'sourceSha256': 'b0ff1955a6d28220acbf911c5719663c8a8602b506ae5113d9b663e7003548fb',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/docs/17/auth-password.html'},
 {'index': 303,
  'sourceId': 'url:https://www.postgresql.org/docs/17/logicaldecoding-explanation.html',
  'title': 'PostgreSQL 17 Documentation — 47.2. Logical Decoding Concepts',
  'kind': 'article',
  'label': 'LOGICAL DECODING BOUNDARY',
  'factualConcept': 'PostgreSQL 17 Section 47.2 describes logical replication slots, output plugins, and REPLICATION '
                    'privilege boundaries; Node PG Defense v0.4.0 adds Control 38 checks flagging '
                    'pg_create_logical_replication_slot and logical decoding output plugin invocations in SQL/JS '
                    'alongside CVE-2026-6471.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing PostgreSQL 17 Logical Decoding WAL stream replication slots and plugin permission '
            'boundaries. On a near-black olive seamless tabletop (#10130f), a linear brushed-graphite precision '
            'conveyor holds a sequential ribbon of clear glass journal prisms advancing toward a machined silver '
            'decoding collar; a warm-amber (#ffbf83) optical tap splits off a controlled parallel stream through a '
            'locked titanium bayonet ring; refined engineering still life, crisp reflections, soft rim lighting, '
            'shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-303-pg17-logical-decoding.webp',
  'sourceSha256': '02d8104319a9812ff66ab53ff21f60df515ddd4e4c572395e664b9c2f78abf92',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/docs/17/logicaldecoding-explanation.html'},
 {'index': 304,
  'sourceId': 'url:https://node-postgres.com/features/ssl',
  'title': 'node-postgres Documentation — SSL',
  'kind': 'article',
  'label': 'CLIENT SSL VERIFY-FULL',
  'factualConcept': 'The node-postgres SSL guide documents TLS verification options and the pg v9 / '
                    'pg-connection-string v3 shift requiring explicit sslmode=verify-full instead of legacy '
                    'sslmode=require; Node PG Defense v0.4.0 checks client ssl options, uselibpqcompat downgrades, and '
                    'pg-connection-string warnings (Controls 30, 36).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing node-postgres SSL configuration and explicit sslmode=verify-full versus pg v9 '
            'downgrade semantics. On a near-black olive seamless tabletop (#10130f), a brushed-graphite precision '
            'rotary selector switch features a satin-silver detent dial firmly locked into its uppermost glowing '
            'warm-amber (#ffbf83) crystal notch, while three lower matte-dark legacy positions sit mechanically pinned '
            'off with slender silver lockout rods; tactile machined knurling and clear glass highlights, soft studio '
            'rim light, shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-304-node-postgres-ssl.webp',
  'sourceSha256': '9a981dfbb5309998a25bc1476f92296c16a80adbf909765b9bbd341e9e955cb1',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://node-postgres.com/features/ssl'},
 {'index': 305,
  'sourceId': 'url:https://knvd.krcert.or.kr/info/cve',
  'title': 'KISA KNVD (Korea National Vulnerability Database — CVE Portal)',
  'kind': 'article',
  'label': 'NATIONAL CVE CATALOG',
  'factualConcept': 'KISA KNVD indexes live CVE advisories across PostgreSQL, PgBouncer, and Node.js ORM/driver '
                    'ecosystems; Node PG Defense v0.4.0 cross-checks 2025-2026 PostgreSQL, PgBouncer, and Node.js ORM '
                    'CVEs sourced from KNVD/NVD in its deterministic offline baseline lib/advisories.cjs (Controls 30 '
                    'and 38).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing KISA KNVD national cybersecurity vulnerability catalog indexing live CVE '
            'advisories. On a near-black olive seamless tabletop (#10130f), a precision brushed-graphite architectural '
            'card-index cabinet displays neatly arrayed translucent smoked-glass archival fins with fine satin-silver '
            'index tabs; three raised fins near the center illuminate softly in warm peach-amber (#ffbf83) as a sleek '
            'optical reader carriage glides effortlessly along twin steel guide rails; minimalist museum studio '
            'lighting, crisp glass refraction, shallow depth of field, centered crop-safe composition with generous '
            'dark olive margins.',
  'output': 'media/cards/card-305-kisa-knvd.webp',
  'sourceSha256': 'a750adc0dc65a7b4ff5b1c73a8033cfd3c045ad9f0819dba5184f8f9acb46fec',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://knvd.krcert.or.kr/info/cve'},
 {'index': 306,
  'sourceId': 'url:https://www.postgresql.org/support/security/CVE-2025-1094',
  'title': 'PostgreSQL Security Information — CVE-2025-1094 (Quoting API Invalid UTF-8 SQL Injection)',
  'kind': 'article',
  'label': 'INVALID UTF-8 QUOTING GAP',
  'factualConcept': 'CVE-2025-1094 documents incomplete escaping in PostgreSQL quoting APIs on invalid UTF-8 byte '
                    'sequences (patched in PostgreSQL 17.3 and sibling branches); Node PG Defense v0.4.0 cites it '
                    'across Control 06 (string-quoting pitfalls) and Control 30 server version floors.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2025-1094 PostgreSQL quoting API failure on invalid UTF-8 byte sequences. On a '
            'near-black olive seamless tabletop (#10130f), a row of uniform clear glass encoding blocks moves through '
            'a brushed-graphite quoting press with twin satin-silver clamping jaws; one jagged malformed frosted-amber '
            '(#ffbf83) shard attempts to slip past a clamping jaw without triggering the mechanical latch, caught by '
            'an adjacent secondary silver optical validation gauge; dramatic studio rim lighting, sharp crystal '
            'refraction, shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-306-cve-2025-1094.webp',
  'sourceSha256': '509b12381a21241aeb352d29e1678e22a50c77a9a0c7d0f66cc4c62288defbd4',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/support/security/CVE-2025-1094/'},
 {'index': 307,
  'sourceId': 'url:https://www.postgresql.org/support/security/CVE-2025-8714',
  'title': 'PostgreSQL Security Information — CVE-2025-8714 (Untrusted pg_dump Client Code Execution)',
  'kind': 'article',
  'label': 'UNTRUSTED DUMP EXECUTION',
  'factualConcept': 'CVE-2025-8714 shows that untrusted pg_dump outputs can embed psql meta-commands causing arbitrary '
                    'client code execution during restore; Node PG Defense v0.4.0 adds Control 38 checks in '
                    'lib/controls.cjs and lib/sql-scan.cjs detecting \\! and \\unrestrict meta-command lines in '
                    'scanned SQL/source files alongside manual dump-restore verification guidance in docs/controls.md.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2025-8714 untrusted pg_dump backup archive containing executable client '
            'meta-commands. On a near-black olive seamless tabletop (#10130f), an open brushed-graphite cylindrical '
            'archive canister spills a neat stack of clear glass backup discs onto a matte calibration tray, while a '
            'concealed warm peach-amber (#ffbf83) hooked metallic wire buried inside one frosted disc is halted right '
            'before a silver client-terminal receiver slot by a vertical transparent quarantine plate; sharp studio '
            'lighting, crisp glass and metal reflections, shallow depth of field, centered crop-safe composition with '
            'generous dark olive margins.',
  'output': 'media/cards/card-307-cve-2025-8714.webp',
  'sourceSha256': 'ef405aeb1a47eb8743da49d7cb69735fae126e3813ace7a5c05e2394b8b4bfed',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/support/security/CVE-2025-8714/'},
 {'index': 308,
  'sourceId': 'url:https://www.postgresql.org/support/security/CVE-2025-8715',
  'title': 'PostgreSQL Security Information — CVE-2025-8715 (Newlines in Object Names during pg_dump)',
  'kind': 'article',
  'label': 'OBJECT NAME NEWLINE SPLIT',
  'factualConcept': 'CVE-2025-8715 documents newline characters inside PostgreSQL object names escaping SQL comments '
                    'during pg_dump and triggering arbitrary client execution on restore; Node PG Defense v0.4.0 '
                    'detects \\! and \\unrestrict meta-command lines in scanned SQL/source files (Control 38, paired '
                    'with docs/controls.md restore verification guidance) and enforces server patch floors in Control '
                    '30.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2025-8715 newline CRLF injection inside PostgreSQL object names during pg_dump '
            'restore. On a near-black olive seamless tabletop (#10130f), a brushed-graphite precision line-printer '
            'platen holds parallel silver ruler tracks separating uniform crystal object-name bars; a single split bar '
            'fractures diagonally downward across a track boundary with a glowing warm-amber (#ffbf83) seam where a '
            'stepped titanium guardrail intercepts the cross-track intrusion; refined industrial photography, crisp '
            'metallic bevels, shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-308-cve-2025-8715.webp',
  'sourceSha256': '61a9e8aef6bf16455af683f4d3d77d869d5f59dfa8a95457e3315773e798264e',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/support/security/CVE-2025-8715/'},
 {'index': 309,
  'sourceId': 'url:https://www.postgresql.org/support/security/CVE-2026-18408',
  'title': 'PostgreSQL Security Information — CVE-2026-18408 (psql \\unrestrict Restore Bypass)',
  'kind': 'article',
  'label': 'UNRESTRICT GUARD BYPASS',
  'factualConcept': 'CVE-2026-18408 documents bypassing psql \\restrict safeguards via crafted \\unrestrict sequences '
                    'in untrusted pg_dump files (patched in 18.6/17.11); Node PG Defense v0.4.0 detects \\unrestrict '
                    'and \\! meta-command lines in scanned SQL/source files (Control 38, paired with docs/controls.md '
                    'restore guidance) and enforces updated PG floors in lib/advisories.cjs.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-18408 PostgreSQL psql \\unrestrict meta-command bypass during untrusted '
            'dump restoration. On a near-black olive seamless tabletop (#10130f), a precision brushed-graphite '
            'dual-interlock safety gate holds a satin-silver retaining bolt locked across a clear glass restoration '
            'channel; an unauthorized warm-amber (#ffbf83) counter-key probe attempting to lift the latch from inside '
            'the stream is blocked cleanly by a secondary fixed titanium collar ring; crisp optical clarity, dramatic '
            'studio rim light, shallow depth of field, centered crop-safe composition with generous dark olive '
            'margins.',
  'output': 'media/cards/card-309-cve-2026-18408.webp',
  'sourceSha256': '97f527eb339ef471b276ff1dda2a84b341a5adc902f0b0b89b8e0f3201f04276',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/support/security/CVE-2026-18408/'},
 {'index': 310,
  'sourceId': 'url:https://www.postgresql.org/support/security/CVE-2026-6471',
  'title': 'PostgreSQL Security Information — CVE-2026-6471 (Logical Decoding Missing Authorization dlopen)',
  'kind': 'article',
  'label': 'DECODING PLUGIN DLOPEN GATE',
  'factualConcept': 'CVE-2026-6471 reports missing authorization in PostgreSQL logical decoding output plugin loading, '
                    'allowing arbitrary file dlopen execution (patched in 18.6/17.11); Node PG Defense v0.4.0 surfaces '
                    'logical decoding slot/plugin calls in Control 38 and checks server patch baselines in Control 30.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-6471 PostgreSQL logical decoding unauthorized shared-library dlopen '
            'execution. On a near-black olive seamless tabletop (#10130f), a brushed-graphite modular cylindrical '
            'rotor housing has three sealed silver plugin bays; an unverified dark-bronze foreign cartridge glowing '
            'warm peach-amber (#ffbf83) at its insertion rim is physically stopped outside the open bay by a precision '
            'stepped titanium collar flange before it can seat into the spinning core; museum-grade precision '
            'instrument photography, soft rim light, shallow depth of field, centered crop-safe composition with '
            'generous dark olive margins.',
  'output': 'media/cards/card-310-cve-2026-6471.webp',
  'sourceSha256': '0f30386b4774eeba60afd43627577c36e864e22a46933d1acff81e23685f47c7',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/support/security/CVE-2026-6471/'},
 {'index': 311,
  'sourceId': 'url:https://www.postgresql.org/support/security/CVE-2026-15741',
  'title': 'PostgreSQL Security Information — CVE-2026-15741 (EXTRACT() Expression Deparse SQL Injection)',
  'kind': 'article',
  'label': 'EXTRACT DEPARSER INJECTION',
  'factualConcept': 'CVE-2026-15741 documents SQL injection during PostgreSQL deparsing of EXTRACT() expressions '
                    '(patched in 18.6/17.11); Node PG Defense v0.4.0 incorporates this advisory into its deterministic '
                    'Control 30 PostgreSQL server version floor checks in lib/advisories.cjs.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-15741 PostgreSQL EXTRACT expression deparser SQL injection. On a '
            'near-black olive seamless tabletop (#10130f), a precision brushed-graphite optical prism spectrometer '
            'disassembles a clear crystal expression bar into smooth silver output slices; an irregular warm-amber '
            '(#ffbf83) splintered argument wedge lodged inside the entry slit tries to refract a stray beam outside '
            'the calibrated silver exit baffle and is cleanly trapped by a machined titanium beam-stop; museum-grade '
            'studio lighting, crisp glass caustics, shallow depth of field, centered crop-safe composition with '
            'generous dark olive margins.',
  'output': 'media/cards/card-311-cve-2026-15741.webp',
  'sourceSha256': '470b22a1d68c76df0cf4ccf129d7e86caa9fd7088774953bede3004b71481aea',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/support/security/CVE-2026-15741/'},
 {'index': 312,
  'sourceId': 'url:https://www.postgresql.org/support/security/CVE-2026-120154',
  'title': 'PostgreSQL Security Information — CVE-2026-120154 (INSERT ON CONFLICT DO UPDATE RLS Bypass)',
  'kind': 'article',
  'label': 'UPSERT RLS READ BYPASS',
  'factualConcept': 'CVE-2026-120154 documents row-level security bypass reading restricted rows via INSERT ... ON '
                    'CONFLICT DO UPDATE (patched in 18.7/17.12/16.16/15.20/14.25); Node PG Defense v0.4.0 flags ON '
                    'CONFLICT DO UPDATE in SQL migrations (lib/sql-scan.cjs, Control 19) and enforces PG '
                    '18.7/17.12/16.16/15.20/14.25 floors (Control 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-120154 PostgreSQL INSERT ... ON CONFLICT DO UPDATE row-level security read '
            'bypass. On a near-black olive seamless tabletop (#10130f), a brushed-graphite multi-slot row-isolation '
            'tray divides translucent glass tenant compartments with vertical satin-silver security walls; at a center '
            'collision junction where an incoming warm peach-amber (#ffbf83) update peg meets an occupied slot, a '
            'vertical frosted-glass optical blind shields the neighboring hidden tenant cell from side-channel '
            'reflection; clean engineering still life, crisp reflections, shallow depth of field, centered crop-safe '
            'composition with generous dark olive margins.',
  'output': 'media/cards/card-312-cve-2026-120154.webp',
  'sourceSha256': '35ab01708d6e2fdf1b9db9ef9a555eaec5182dc8b0d3da7a48da0aff77966792',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://www.postgresql.org/support/security/CVE-2026-120154/'},
 {'index': 313,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-107350',
  'title': 'CVE-2026-107350 — PgBouncer SCRAM Authentication Bypass via Second StartupMessage',
  'kind': 'article',
  'label': 'PGBOUNCER SCRAM BYPASS',
  'factualConcept': 'CVE-2026-107350 reports SCRAM authentication bypass in PgBouncer 1.17.0-1.26.0 fixed in 1.26.1; '
                    'Node PG Defense v0.4.0 checks Dockerfile/compose PgBouncer image tags against <1.26.1 in '
                    'lib/advisories.cjs (Controls 03 and 30) alongside pgbouncer.ini auth_type and TLS directives in '
                    'lib/config-scan.cjs (Control 37).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-107350 PgBouncer SCRAM authentication bypass via a second StartupMessage. '
            'On a near-black olive seamless tabletop (#10130f), a brushed-graphite rotary airlock chamber between twin '
            'cylindrical titanium manifolds accepts a single clear crystal handshake cylinder inside its sealed '
            'central rotor, while a second unauthorized warm-amber (#ffbf83) startup cylinder pushing against the '
            'outer flap is firmly barred by an interlocked satin-silver ratchet latch; dramatic studio rim lighting, '
            'crisp machined metal and glass contrast, shallow depth of field, centered crop-safe composition with '
            'generous dark olive margins.',
  'output': 'media/cards/card-313-cve-2026-107350.webp',
  'sourceSha256': 'c78f95bbf42d57404e6f0f888084aa15db05b7d74ed962864343acd3be95d1f6',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2026-107350'},
 {'index': 314,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2025-29744',
  'title': 'CVE-2025-29744 — pg-promise Negative-Number Double-Dash SQL Comment Injection',
  'kind': 'article',
  'label': 'DOUBLE-DASH COMMENT SPLIT',
  'factualConcept': 'CVE-2025-29744 documents SQL comment injection in pg-promise <11.5.5 when negative numeric '
                    'parameters substituted next to a minus sign formed a -- comment; Node PG Defense v0.4.0 checks '
                    'package/lockfile versions against pg-promise <11.5.5 in lib/advisories.cjs (Controls 06 and 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2025-29744 pg-promise negative-number double-dash SQL comment injection. On a '
            'near-black olive seamless tabletop (#10130f), a brushed-graphite precision mechanical spacing caliper '
            'sits between two sleek horizontal silver bar tokens resting on a crystal query rail; a slender glowing '
            'warm peach-amber (#ffbf83) glass spacer pin drops cleanly between the twin bars to prevent them from '
            'fusing into a single comment beam; refined scientific macro photography, crisp specular edges, shallow '
            'depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-314-cve-2025-29744.webp',
  'sourceSha256': 'b39efebb3884c03db09ec97332ce4e864556edb5612b5cece604d8fdd663a018',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2025-29744'},
 {'index': 315,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-39356',
  'title': 'CVE-2026-39356 — Drizzle ORM escapeName() SQL Identifier Injection',
  'kind': 'article',
  'label': 'ESCAPENAME DELIMITER BREAK',
  'factualConcept': 'CVE-2026-39356 documents SQL identifier injection in drizzle-orm <0.45.2 and <1.0.0-beta.20 via '
                    'escapeName(); Node PG Defense v0.4.0 flags vulnerable drizzle-orm ranges in package '
                    'manifests/lockfiles via lib/advisories.cjs and dynamic sql.identifier calls in lib/js-scan.cjs '
                    '(Controls 10 and 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-39356 Drizzle ORM escapeName SQL identifier delimiter injection. On a '
            'near-black olive seamless tabletop (#10130f), a pair of thick curved brushed-silver quotation-clamp '
            'brackets tightly encase a polished crystal identifier prism; inside the prism a hidden sharp warm-amber '
            '(#ffbf83) fracture plane attempts to split the clamp open prematurely, held intact by an outer stepped '
            'titanium reinforcement collar; sharp optical glass refraction, soft studio rim light, shallow depth of '
            'field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-315-cve-2026-39356.webp',
  'sourceSha256': 'a2dc4d9a3878f9fe7d9f16c631ae899e401d9bd79de4f906edbc4a9c33d4610e',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2026-39356'},
 {'index': 316,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-30951',
  'title': 'CVE-2026-30951 — Sequelize v6 JSON/JSONB Cast-Type SQL Injection',
  'kind': 'article',
  'label': 'JSONB CAST SPLIT INJECTION',
  'factualConcept': 'CVE-2026-30951 documents SQL injection in Sequelize v6 (<6.37.8) when splitting JSON/JSONB path '
                    ':: type casts; Node PG Defense v0.4.0 checks sequelize 6.x lockfile floors (<6.37.8) in '
                    'lib/advisories.cjs and reviews JSON path handling in Controls 13 and 30.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-30951 Sequelize v6 JSONB double-colon cast-type SQL injection. On a '
            'near-black olive seamless tabletop (#10130f), a translucent smoked-glass nested JSON cube assembly routes '
            'a narrow path beam across twin vertical satin-silver twin-dot divider posts into a precision casting '
            'mold; an oversized warm-amber (#ffbf83) rogue type-cast wedge trying to enter past the twin posts is '
            'arrested cleanly by a chamfered graphite sizing block; museum-grade macro still life, crisp reflections, '
            'shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-316-cve-2026-30951.webp',
  'sourceSha256': 'b832166f296f12f513ecb39df35fdc77700e25a050fc9869609d18cf07e0bff2',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2026-30951'},
 {'index': 317,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-34220',
  'title': 'CVE-2026-34220 — MikroORM SQL Injection via Crafted Raw Query Fragment Objects',
  'kind': 'article',
  'label': 'RAW FRAGMENT OBJECT TRAP',
  'factualConcept': 'CVE-2026-34220 reports SQL injection in MikroORM (<6.6.16 / <7.1.7) through crafted raw query '
                    'fragment objects; Node PG Defense v0.4.0 checks @mikro-orm/core and @mikro-orm/postgresql '
                    'lockfile floors in lib/advisories.cjs (Controls 10, 13, and 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-34220 MikroORM SQL injection via specially crafted raw query fragment '
            'objects. On a near-black olive seamless tabletop (#10130f), a brushed-graphite object-sorting balance '
            'tray weighs three smooth uniform clear glass data spheres on the left pan, while a disguised hollow '
            'frosted sphere cracked open on the right reveals a glowing warm-amber (#ffbf83) jagged raw-fragment core '
            'rejected by a sleek silver optical trap gate; tactile metal and crystal surfaces, dramatic soft studio '
            'rim lighting, shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-317-cve-2026-34220.webp',
  'sourceSha256': 'a20563ca7f4fd5cf455156b0ed305cbc79f864b0f50092fecff3c15e3010544b',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2026-34220'},
 {'index': 318,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-44680',
  'title': 'CVE-2026-44680 — MikroORM/Knex Runtime-Controlled Identifier and JSON Path SQL Injection',
  'kind': 'article',
  'label': 'RUNTIME IDENTIFIER SWITCHYARD',
  'factualConcept': 'CVE-2026-44680 documents SQL injection in MikroORM/Knex from runtime-controlled SQL identifiers '
                    'and JSON path keys; Node PG Defense v0.4.0 checks @mikro-orm/knex >= 6.6.14, @mikro-orm/sql >= '
                    '7.0.14, and combined @mikro-orm/postgresql >= 6.6.16 / 7.1.7 floors in lib/advisories.cjs '
                    '(Controls 10, 13, 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-44680 MikroORM and Knex runtime-controlled SQL identifier and JSON-path '
            'key injection. On a near-black olive seamless tabletop (#10130f), a dual-track brushed-graphite precision '
            'switchyard guides clear crystal path pins along engraved silver key channels; at the central Y-junction, '
            'a protruding warm peach-amber (#ffbf83) runtime-injected barb attempting to jump lanes is sheared cleanly '
            'off by a mirrored titanium guide vane; crisp studio lighting, optical glass caustics, shallow depth of '
            'field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-318-cve-2026-44680.webp',
  'sourceSha256': '2ca9fa40d53e5c7e2b7d74b4d7877b82db4da6ec319dc55de5506fc70f4076ae',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2026-44680'},
 {'index': 319,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-84993',
  'title': 'CVE-2026-84993 — MikroORM SQL Injection via Unvalidated orderBy Sort Direction',
  'kind': 'article',
  'label': 'SORT DIRECTION LOCKOUT',
  'factualConcept': 'CVE-2026-84993 documents SQL injection in MikroORM (<6.6.16 / <7.1.7) via unvalidated orderBy '
                    'sort directions; Node PG Defense v0.4.0 enforces offline MikroORM version floors in '
                    'lib/advisories.cjs and requires strict ASC/DESC allowlists (Controls 10, 13, and 30).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-84993 MikroORM SQL injection via unvalidated orderBy sort direction. On a '
            'near-black olive seamless tabletop (#10130f), a brushed-graphite twin-detent directional toggle lever on '
            'a machined silver pedestal clicks strictly between two calibrated crystal stops (ascending and '
            'descending) glowing calm neutral light, while a rogue third sideways warm-amber (#ffbf83) deflector pin '
            'is locked out by solid titanium end-stops; tactile industrial design photography, soft directional studio '
            'light, shallow depth of field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-319-cve-2026-84993.webp',
  'sourceSha256': 'c2b9edb78985efe9e326d7a7c2513dd4622b57883d0c098d8220698c5c0238d3',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2026-84993'},
 {'index': 320,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2026-104872',
  'title': 'CVE-2026-104872 — OpenTelemetry Knex Instrumentation Database Username Exposure in Spans',
  'kind': 'article',
  'label': 'TELEMETRY CREDENTIAL REDACTION',
  'factualConcept': 'CVE-2026-104872 documents unintended exposure of database usernames inside telemetry span '
                    'attributes by OpenTelemetry Knex instrumentation; Node PG Defense v0.4.0 cites it in Control 27 '
                    '(lib/controls.cjs) which flags @opentelemetry/instrumentation-knex and -pg usage plus unredacted '
                    'error/query logging (logger, console, err.detail/stack/query/message).',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2026-104872 OpenTelemetry database instrumentation leaking DB usernames via '
            'telemetry span attributes. On a near-black olive seamless tabletop (#10130f), a precision '
            'brushed-graphite fiber-optic telemetry tap clamps gently around a clear glass pipeline, drawing a '
            'delicate translucent trace ribbon into an anodized silver recorder prism; a small frosted titanium '
            'redaction shutter blocks a glowing warm peach-amber (#ffbf83) credential glint from passing out into the '
            'side telemetry beam; museum-grade scientific optics photography, soft rim light, shallow depth of field, '
            'centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-320-cve-2026-104872.webp',
  'sourceSha256': '163f5fde014fd3325938b104ebbd1f57b3b8c8a4304f49cd67edd96edb9a4805',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2026-104872'},
 {'index': 321,
  'sourceId': 'url:https://nvd.nist.gov/vuln/detail/CVE-2025-48757',
  'title': 'CVE-2025-48757 — Broken Access Control via Missing or Permissive PostgreSQL RLS Policies',
  'kind': 'article',
  'label': 'MISSING RLS TENANT VAULT',
  'factualConcept': 'CVE-2025-48757 exemplifies unauthorized tenant data access when PostgreSQL tables lack Row-Level '
                    'Security or use always-true policies; Node PG Defense v0.4.0 extends Control 19 '
                    '(lib/sql-scan.cjs) to flag always-true RLS predicates (USING (true)), views missing '
                    'security_invoker, and ON CONFLICT DO UPDATE.',
  'prompt': 'Macro isometric studio product photograph (no text, no letters, no digits, no logos, no icons, no '
            'borders) representing CVE-2025-48757 broken access control from missing or always-true Row-Level Security '
            'policies on PostgreSQL tables. On a near-black olive seamless tabletop (#10130f), an architectural '
            'brushed-graphite grid of six recessed translucent glass tenant vaults shows five sealed compartments '
            'capped by crisp satin-silver row-security lids, while one unguarded front vault left completely wide open '
            'radiates warm peach-amber (#ffbf83) light upward as a precision silver security plate hovers directly '
            'above ready to drop into place; crisp architectural still life, soft studio rim light, shallow depth of '
            'field, centered crop-safe composition with generous dark olive margins.',
  'output': 'media/cards/card-321-cve-2025-48757.webp',
  'sourceSha256': '700a091adfd2b8990e5ee139433d0eb99aff5c2551583e388f09139dcabf8c2b',
  'sourceDimensions': [1264, 848],
  'refUrl': 'https://nvd.nist.gov/vuln/detail/CVE-2025-48757'}]


def read_blob_lines(plugin_root: Path, commit: str, rel_file: str) -> list[str]:
    out = subprocess.check_output(
        ['git', '-C', str(plugin_root), 'show', f'{commit}:{rel_file}'],
        stderr=subprocess.PIPE,
    )
    return out.decode('utf8').splitlines()


def find_unique_line(lines: list[str], url_needle: str, label: str) -> tuple[int, str]:
    matches = [(idx, line) for idx, line in enumerate(lines, 1) if url_needle in line]
    if len(matches) != 1:
        raise ValueError(f'Expected 1 match for {label} ({url_needle}) in {REF_FILE}, found {len(matches)}')
    line_no, text = matches[0]
    return line_no, excerpt_of(text)


def make_evidence(commit: str, line_no: int, excerpt: str) -> dict:
    return {
        'file': REF_FILE,
        'line': line_no,
        'url': f'https://github.com/Technoetic/{PLUGIN}/blob/{commit}/{REF_FILE}#L{line_no}',
        'excerpt': excerpt,
    }


def apply_update(plugin_root: Path, commit: str, apply: bool, public_ref: str) -> dict:
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Expected 40-hex commit SHA')
    resolved = subprocess.check_output(
        ['git', '-C', str(plugin_root), 'rev-parse', '--verify', '--end-of-options', f'{public_ref}^{{commit}}'],
        stderr=subprocess.PIPE,
    ).decode('utf8').strip()
    if resolved != commit:
        raise ValueError(f'Public ref {public_ref} resolves to {resolved}, expected {commit}')

    lines = read_blob_lines(plugin_root, commit, REF_FILE)
    all_urls = re.findall(r'\((https?://[^)\s]+)\)', '\n'.join(lines))
    url_by_cid = {}
    for raw_url in all_urls:
        cid = canonical_key(raw_url)['key']
        if cid in url_by_cid:
            raise ValueError(f'Duplicate canonical URL in {REF_FILE}: {cid}')
        url_by_cid[cid] = raw_url

    reg_path = ROOT / 'data/registry.source.json'
    art_path = ROOT / 'docs/card-artwork-unique-prompts.json'
    registry = json.loads(reg_path.read_text(encoding='utf8'))
    manifest = json.loads(art_path.read_text(encoding='utf8'))

    npd_snap = registry['snapshots'][PLUGIN]
    if (npd_snap['version'], npd_snap['commit']) != (PRIOR_VERSION, PRIOR_COMMIT):
        raise ValueError(f'Expected {PLUGIN} baseline ({PRIOR_VERSION}, {PRIOR_COMMIT}), got ({npd_snap["version"]}, {npd_snap["commit"]})')

    rebound = 0
    # 1. Repin all 46 existing node-pg-defense uses to exact lines at commit
    for src in registry['sources']:
        if not any(u['plugin'] == PLUGIN for u in src['uses']):
            continue
        cid = src['id']
        if cid not in url_by_cid:
            raise ValueError(f'Existing {PLUGIN} source dropped from {REF_FILE}: {cid}')
        line_no, excerpt = find_unique_line(lines, url_by_cid[cid], cid)
        ev = make_evidence(commit, line_no, excerpt)
        for u in src['uses']:
            if u['plugin'] == PLUGIN:
                u['evidence'] = [ev]
                rebound += 1

    # 2. Add the 35 net-new primary sources
    existing_ids = {s['id'] for s in registry['sources']}
    existing_keys = {k for s in registry['sources'] for k in s.get('keys', [s['id']])}
    evidence_by_id = {}
    added = 0
    for spec in NEW_SOURCES:
        ident = canonical_key(spec['url'])
        if ident is None or ident['key'] != spec['id']:
            raise ValueError(f'Canonical key mismatch for {spec["url"]}: {ident}')
        cid = ident['key']
        if cid in existing_ids or cid in existing_keys:
            raise ValueError(f'Source already exists: {cid}')
        if cid not in url_by_cid:
            raise ValueError(f'New source missing from {REF_FILE}: {cid}')
        line_no, excerpt = find_unique_line(lines, url_by_cid[cid], cid)
        ev = make_evidence(commit, line_no, excerpt)
        evidence_by_id[cid] = [ev['url']]
        registry['sources'].append({
            'id': cid,
            'kind': spec['kind'],
            'title': spec['title'],
            'url': spec['url'],
            'year': spec['year'],
            'keys': [cid],
            'aliases': spec['aliases'],
            'tags': spec['tags'],
            'note': spec['note'],
            'uses': [{'plugin': PLUGIN, 'role': 'reference', 'evidence': [ev]}],
        })
        existing_ids.add(cid)
        existing_keys.add(cid)
        added += 1

    # Confirm 100% of docs/references.md URLs (81) are now linked to node-pg-defense
    linked_npd = {s['id'] for s in registry['sources'] if any(u['plugin'] == PLUGIN for u in s['uses'])}
    if linked_npd != set(url_by_cid):
        raise ValueError(f'Mismatch between {REF_FILE} and linked NPD sources: diff={linked_npd ^ set(url_by_cid)}')

    registry['snapshots'][PLUGIN] = {
        'name': PLUGIN_NAME,
        'version': VERSION,
        'commit': commit,
        'url': f'https://github.com/Technoetic/{PLUGIN}/tree/{commit}',
    }
    registry['updatedAt'] = datetime.now(timezone.utc).isoformat()
    audited = merge_sources(registry['sources'])
    validate_catalog({'schemaVersion': 1, 'snapshots': registry['snapshots'], 'sources': audited})
    audited_by_id = {s['id']: s for s in audited}

    # 3. Sync prior artwork evidenceUrls/currentEvidenceUrls ONLY (preserving immutable generation records)
    for asset in manifest['assets']:
        src = audited_by_id.get(asset['sourceId'])
        if src:
            urls = [row['url'] for use in src['uses'] for row in use['evidence']]
            asset['evidenceUrls'] = urls
            asset['currentEvidenceUrls'] = urls

    # 4. Append the 35 newly commissioned card records (card-287..card-321)
    card_digests = {}
    for spec in CARD_SPECS:
        card_path = ROOT / spec['output']
        if not card_path.is_file():
            raise ValueError(f'Missing rendered card image: {card_path}')
        card_bytes = card_path.read_bytes()
        card_sha = hashlib.sha256(card_bytes).hexdigest()
        ev_urls = list(evidence_by_id[spec['sourceId']])
        manifest['assets'].append({
            'index': spec['index'],
            'sourceId': spec['sourceId'],
            'title': spec['title'],
            'kind': spec['kind'],
            'label': spec['label'],
            'factualConcept': spec['factualConcept'],
            'prompt': spec['prompt'],
            'output': spec['output'],
            'sha256': card_sha,
            'bytes': len(card_bytes),
            'dimensions': [960, 640],
            'evidenceUrls': list(ev_urls),
            'generationEvidenceUrls': list(ev_urls),
            'currentEvidenceUrls': list(ev_urls),
            'delivery': {
                'sourceSha256': spec['sourceSha256'],
                'sourceDimensions': list(spec['sourceDimensions']),
                'operation': 'Full-frame Lanczos resize and WebP encoding only; no crop, compositing or semantic edit',
                'tool': 'Pillow 12.3.0 (Python WebP encoder)',
                'quality': 90,
                'compressionLevel': 6,
                'commandTemplate': (
                    "python -c \"from PIL import Image; Image.open('INPUT').convert('RGB')"
                    ".resize((960, 640), Image.Resampling.LANCZOS)"
                    ".save('OUTPUT.webp', format='WEBP', quality=90, method=6)\""
                ),
            },
            'generationReferenceUrls': [spec['refUrl']],
        })
        card_digests[spec['sourceId']] = {'sha256': card_sha, 'bytes': len(card_bytes)}
    manifest['count'] = len(manifest['assets'])

    summary = {
        'apply': apply,
        'commit': commit,
        'version': VERSION,
        'rebound': rebound,
        'added': added,
        'total_npd_sources': len(linked_npd),
        'audited_sources': len(audited),
        'artwork_count': manifest['count'],
    }
    if apply:
        reg_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')
        art_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf8', newline='\n')
        catalog = build(ROOT)
        summary['counts'] = catalog['counts']
        summary['countsByPlugin'] = catalog['countsByPlugin']
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plugin-root', type=Path, required=True)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--public-ref', default=f'refs/tags/{VERSION}')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    result = apply_update(args.plugin_root, args.commit, args.apply, args.public_ref)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
