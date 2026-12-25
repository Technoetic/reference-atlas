#!/usr/bin/env python3
"""Write status.json: which release of each repository the catalogue covers and which one is newest."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from catalog_rules import version_of
from documents import latest

ROOT = Path(__file__).resolve().parents[1]


def compare(snapshots, latest):
    """One row per repository that answered."""
    rows = {}
    for plugin, pin in snapshots.items():
        try:
            newest = latest(plugin)['version']
            rows[plugin] = {'pinned': pin['version'], 'latest': newest, 'behind': version_of(newest) > version_of(pin['version'])}
        except Exception as error:
            # Only the class: the text of an error can hold a path or a header.
            print(f'{plugin}: {type(error).__name__}')
    return rows


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    catalog = json.loads((root / 'data/catalog.json').read_text(encoding='utf-8'))
    rows = compare(catalog['snapshots'], latest)
    if not rows:
        return 1
    status = {'checkedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'repositories': rows}
    args.out.write_text(json.dumps(status, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f"{len(rows)} of {len(catalog['snapshots'])} repositories answered")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
