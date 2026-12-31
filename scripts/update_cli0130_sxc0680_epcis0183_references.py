#!/usr/bin/env python3
"""Move three axes to their 2026-12-31 releases, leaving every other pin alone.

- agent-cli-kit (cli-kit) v0.12.2 -> v0.13.0
- semantic-crosscheck v0.67.0 -> v0.68.0
- epcis v0.18.1 -> v0.18.3

The daily job (sync_releases.py) follows all seven repositories at once. This
one-off does the same move for these three axes only: quotations are relocated
in the new documents, what is gone stays as history, and the public files are
rebuilt. New addresses that the releases cite go through the usual worksheet
(`registry.py scan`, fill in, `apply`), which reads the pins this script sets.
Running it again at these versions changes nothing.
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

TARGETS = {
    'agent-cli-kit': {
        'version': 'v0.13.0',
        'commit': '1168a74aa93a5adccc2ed52f008f7d694e6d3bea',
        'url': 'https://github.com/Technoetic/cli-kit/tree/1168a74aa93a5adccc2ed52f008f7d694e6d3bea',
    },
    'semantic-crosscheck': {
        'version': 'v0.68.0',
        'commit': '2c631999bde8449294f77ca316fe976cf8f8e8ab',
        'url': 'https://github.com/Technoetic/semantic-crosscheck/tree/2c631999bde8449294f77ca316fe976cf8f8e8ab',
    },
    'epcis': {
        'version': 'v0.18.3',
        'commit': 'bdd656941ce2c5cc6233d1ae173364df9ec6734b',
        'url': 'https://github.com/Technoetic/epcis-cbv/tree/bdd656941ce2c5cc6233d1ae173364df9ec6734b',
    },
}


def main(root=ROOT):
    registry = read_json(root / registry_tool.REGISTRY)
    documents = Documents()
    changed = deepcopy(registry)
    report = {}
    already = all((registry['snapshots'][plugin]['version'], registry['snapshots'][plugin]['commit'])
                  == (target['version'], target['commit']) for plugin, target in TARGETS.items())
    if already:
        print(json.dumps({'already': {plugin: target['version'] for plugin, target in TARGETS.items()}},
                         ensure_ascii=False))
        return 0
    for plugin, target in TARGETS.items():
        pinned = registry['snapshots'][plugin]
        if (pinned['version'], pinned['commit']) == (target['version'], target['commit']):
            report[plugin] = {'already': target['version']}
            continue
        moved, history = move(changed, plugin, target, documents.at(plugin, target['commit']))
        report[plugin] = {'from': pinned['version'], 'to': target['version'], 'commit': target['commit'],
                          'moved': moved, 'history': history}
    validate_catalog(changed)
    for plugin, target in TARGETS.items():
        if 'already' in report[plugin]:
            continue
        checked, problems = verify(changed, plugin, documents)
        if problems:
            print(json.dumps({'plugin': plugin, 'problems': problems}, ensure_ascii=False))
            return 1
        report[plugin]['verified'] = checked
    registry_tool.save(root, changed)
    catalog, bare = registry_tool.build(root)
    print(json.dumps({
        'axes': report,
        'cards': catalog['counts']['total'],
        'citations': catalog['counts']['citations'],
        'withoutPicture': bare,
    }, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
