"""One-off corrections: split the shared '49 · 그룹 핀' row between RFC 10024 and PostgreSQL ssl_groups."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = Path('D:/worktrees/npd-v015')
COMMIT = '7bb63f46bcefcaf5109be4b3b80c6113f8f53a38'
REG = ROOT / 'data' / 'registry.source.json'

lines = subprocess.check_output(['git', '-C', str(PLUGIN), 'show', f'{COMMIT}:docs/references.md']).decode('utf-8').split('\n')

def clip(t):
    t = ' '.join(t.strip().split())
    return t if len(t) <= 220 else t[:219].rstrip() + '…'

registry = json.loads(REG.read_text(encoding='utf-8'))

def evidence_row(label):
    hits = [(i, line) for i, line in enumerate(lines, 1) if line.startswith('|') and label in line]
    if len(hits) != 1:
        raise SystemExit(f'{label}: {len(hits)}')
    n, line = hits[0]
    return dict(file='docs/references.md', line=n,
                url=f'https://github.com/Technoetic/node-pg-defense/blob/{COMMIT}/docs/references.md#L{n}',
                excerpt=clip(line))

fixed = []
for source in registry['sources']:
    if source['id'] == 'url:https://www.postgresql.org/docs/18/runtime-config-connection.html':
        use = next(u for u in source['uses'] if u['plugin'] == 'node-pg-defense')
        use['evidence'] = [evidence_row('PostgreSQL 18 — ssl_groups')]
        fixed.append(source['id'])
    if source['id'] == 'url:https://www.rfc-editor.org/rfc/rfc10024.html':
        use = next(u for u in source['uses'] if u['plugin'] == 'node-pg-defense')
        use['evidence'] = [evidence_row('49 · 그룹 핀')]
        fixed.append(source['id'])

REG.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('fixed', fixed)
