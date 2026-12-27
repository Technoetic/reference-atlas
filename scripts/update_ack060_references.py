#!/usr/bin/env python3
"""Move only the agent-cli-kit axis to v0.6.0, leaving every other pin alone.

The daily job (sync_releases.py) follows all seven repositories at once. This
one-off does the same move for agent-cli-kit alone, so a release bundle can
land without dragging the other axes with it: quotations are relocated in the
v0.6.0 documents, what is gone stays as history, and the public files are
rebuilt. New addresses that v0.4.0–v0.6.0 cite are not registered here; they
go through the usual worksheet (`registry.py scan`, fill in, `apply`), which
reads the pin this script sets. Running it again at v0.6.0 changes nothing.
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

PLUGIN = 'agent-cli-kit'
TARGET = {
    'version': 'v0.6.0',
    'commit': '349d69276e39c45bb88c904913455a939cfb0ab8',
    'url': 'https://github.com/Technoetic/agent-cli-kit/tree/349d69276e39c45bb88c904913455a939cfb0ab8',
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
