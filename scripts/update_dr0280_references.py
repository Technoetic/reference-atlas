#!/usr/bin/env python3
"""Move only the decision-router axis to v0.28.0, leaving every other pin alone.

The daily job (sync_releases.py) follows all six repositories at once. This
one-off does the same move for decision-router alone, so a release bundle can
land without dragging the other axes with it: quotations are relocated in the
v0.28.0 documents, what is gone stays as history, and the public files are
rebuilt. New addresses that v0.28.0 cites are not registered here; they go
through the usual worksheet (`registry.py scan`, fill in, `apply`), which
reads the pin this script sets. Running it again at v0.28.0 changes nothing.
"""
import json
import sys
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import registry as registry_tool
from build_catalog import ROOT, read_json
from catalog_rules import validate_catalog
from documents import Documents
from sync_releases import move, verify

PLUGIN = 'decision-router'
TARGET = {
    'version': 'v0.28.0',
    'commit': '250a82e830f4dc587dd9da5cec6663816d2add5f',
    'url': 'https://github.com/Technoetic/decision-router/tree/250a82e830f4dc587dd9da5cec6663816d2add5f',
}


def main(root=ROOT):
    registry = read_json(root / registry_tool.REGISTRY)
    pinned = registry['snapshots'][PLUGIN]
    if (pinned['version'], pinned['commit']) == (TARGET['version'], TARGET['commit']):
        print(json.dumps({'plugin': PLUGIN, 'already': TARGET['version']}, ensure_ascii=False))
        return 0
    documents = Documents()
    changed = deepcopy(registry)
    moved, history = move(changed, PLUGIN, TARGET, documents.at(PLUGIN, TARGET['commit']))
    validate_catalog(changed)
    checked, problems = verify(changed, PLUGIN, documents)
    if problems:
        print(json.dumps({'plugin': PLUGIN, 'problems': problems}, ensure_ascii=False))
        return 1
    registry_tool.save(root, changed)
    catalog, bare = registry_tool.build(root)
    print(json.dumps({
        'plugin': PLUGIN,
        'from': pinned['version'],
        'to': TARGET['version'],
        'commit': TARGET['commit'],
        'moved': moved,
        'history': history,
        'verified': checked,
        'cards': catalog['counts']['total'],
        'citations': catalog['counts']['citations'],
        'withoutPicture': bare,
    }, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
