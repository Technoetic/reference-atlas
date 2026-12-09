"""Recompute the control-49 evidence rows from the pinned v0.15.1 references.md, then rebuild."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = Path('D:/worktrees/npd-v015')
COMMIT = '7bb63f46bcefcaf5109be4b3b80c6113f8f53a38'
REG = ROOT / 'data' / 'registry.source.json'

# table-row label -> source id, matched on a unique fragment of that row
ROUTES = [
    ('49 · PQC 신뢰 앵커·혼합 체인', 'url:https://datatracker.ietf.org/doc/draft-ietf-uta-pqc-app'),
    ('49 · 그룹 핀', 'url:https://www.rfc-editor.org/rfc/rfc10024.html'),
    ('49 · 그룹 증명', 'url:https://nodejs.org/api/tls.html'),
    ('49 · 그룹 증명', 'url:https://www.postgresql.org/docs/current/monitoring-stats.html'),
    ('49 · PQ 인증서 체인(공개 PKI)', 'url:https://googlechrome.github.io/chromerootprogram/cqrp/policy'),
    ('40 · 커스텀 신원 검사', 'url:https://nodejs.org/api/tls.html'),
    ('41 · WebCrypto·키 형식', 'url:https://nodejs.org/api/webcrypto.html'),
    ('42 · AEAD nonce', 'url:https://csrc.nist.gov/pubs/sp/800/38/d/final'),
    ('44 · KMIP 3.0', 'url:https://docs.oasis-open.org/kmip/kmip-profiles/v3.0/kmip-profiles-v3.0.pdf'),
    ('44 · KMIP 3.0', 'url:https://nodejs.org/api/webcrypto.html'),
    ('46 · CBOM', 'url:https://cyclonedx.org/docs/1.6/json'),
    ('46 · 한국 전환', 'url:https://www.ncsc.go.kr/'),
    ('46 · 한국 전환', 'url:https://www.kpqc.or.kr/'),
    ('47 · 상태 서명·에이전트', 'url:https://www.rfc-editor.org/rfc/rfc9802.html'),
    ('47 · 상태 서명·에이전트', 'url:https://csrc.nist.gov/pubs/sp/800/208/final'),
]

lines = subprocess.check_output(
    ['git', '-C', str(PLUGIN), 'show', f'{COMMIT}:docs/references.md']
).decode('utf-8').split('\n')

def clip(text):
    text = ' '.join(text.strip().split())
    return text if len(text) <= 220 else text[:219].rstrip() + '…'

registry = json.loads(REG.read_text(encoding='utf-8'))
by_id = {s['id']: s for s in registry['sources']}
wanted = {}
for label, sid in ROUTES:
    hits = [(i, line) for i, line in enumerate(lines, 1) if line.startswith('|') and label in line]
    if len(hits) != 1:
        raise SystemExit(f'{label}: {len(hits)} rows')
    number, line = hits[0]
    wanted.setdefault(sid, []).append(dict(
        file='docs/references.md', line=number,
        url=f'https://github.com/Technoetic/node-pg-defense/blob/{COMMIT}/docs/references.md#L{number}',
        excerpt=clip(line),
    ))

for source in registry['sources']:
    if source['id'] not in wanted:
        continue
    use = next(u for u in source['uses'] if u['plugin'] == 'node-pg-defense')
    keep = [row for row in use['evidence'] if row['file'] != 'docs/references.md']
    extra = [row for row in wanted[source['id']] if row['url'] not in {r['url'] for r in keep}]
    use['evidence'] = keep + extra

REG.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('sources touched:', len(wanted), 'longest excerpt:', max(len(r['excerpt']) for rows in wanted.values() for r in rows))
