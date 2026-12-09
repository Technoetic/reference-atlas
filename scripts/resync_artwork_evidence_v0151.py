"""Re-derive manifest artworks' evidence URLs from their source uses.

The v0.15.1 update repinned every node-pg-defense citation (127 rows moved), so a sourced
artwork can point at a newer row than its recorded URLs. Rewrite each asset's evidence lists
from the catalog's current uses, preserving the recorded order per source.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'data' / 'catalog.json'
ARTWORK = ROOT / 'docs' / 'card-artwork-unique-prompts.json'

catalog = json.loads(CATALOG.read_text(encoding='utf-8'))
artwork = json.loads(ARTWORK.read_text(encoding='utf-8'))
by_id = {s['id']: s for s in catalog['sources']}
changed = 0
for asset in artwork['assets']:
    source = by_id.get(asset['sourceId'])
    if source is None:
        continue
    urls = [row['url'] for use in source['uses'] for row in use['evidence']]
    if not urls:
        continue
    for field in ('evidenceUrls', 'currentEvidenceUrls'):
        if field in asset and asset[field] != urls:
            asset[field] = urls
            changed += 1
ARTWORK.write_text(json.dumps(artwork, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('fields rewritten:', changed)
