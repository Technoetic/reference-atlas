#!/usr/bin/env python3
"""Follow the newest release of every cited repository and keep each quotation at its place.

Without options this only reports. --apply also writes the registry and the two
public files made from it. Every repository is handled on its own, so trouble in
one never holds back the others.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import tempfile
from urllib.error import HTTPError
from urllib.parse import urlsplit

from addresses import mentions, unregistered
from build_catalog import ROOT, build
from catalog_rules import CatalogError, validate_catalog, version_of
from documents import Documents, blob, latest
from reference_identity import fold_key
from spans import locate

REGISTRY = 'data/registry.source.json'
PUBLISHED = [REGISTRY, 'data/catalog.json', 'data/catalog.csv']
EXIT = {'current': 0, 'updated': 0, 'attention': 3, 'error': 1}


def now():
    return datetime.now(timezone.utc).isoformat()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def failure(error):
    """What may be said in public about an error: never its text, which can hold a path or a header."""
    row = {'kind': 'failed', 'error': type(error).__name__}
    if isinstance(error, HTTPError):
        host = urlsplit(error.url or '').hostname
        row.update(httpStatus=error.code, service='GitHub API' if host == 'api.github.com' else 'GitHub 보관 파일')
    return row


# --- checking what is stored ---------------------------------------------------

def _uses(records, plugin):
    return [(record, use) for record in records for use in record['uses'] if use['plugin'] == plugin]


def _commit(row):
    return row['url'].split('/blob/')[1].split('/')[0]


def verify(registry, plugin, documents):
    """Look up every quotation at its own commit: (number checked, problems)."""
    by_commit, checked, problems = {}, 0, []
    for record, use in _uses(registry['sources'], plugin):
        for row in use['evidence']:
            by_commit.setdefault(_commit(row), []).append((record['id'], row))
    for commit, rows in by_commit.items():
        try:
            files = documents.at(plugin, commit)
        except Exception as error:
            problems.append(failure(error))
            continue
        checked += len(rows)
        for key, row in rows:
            place = locate(files.get(row['file'], []), row['excerpt'], row['file'], near=row['line'])
            if place != (row['line'], row.get('lineEnd', row['line'])):
                problems.append({'kind': 'quotation_missing', 'id': key, 'url': row['url']})
    return checked, problems


# --- moving one repository to a newer release ----------------------------------

def find_quotation(files, row):
    """(file, first line, last line) of the quotation in the new files, or None."""
    name = row['file']
    place = locate(files.get(name, []), row['excerpt'], name, near=row['line'])
    if place:
        return name, *place
    elsewhere = []
    for other, lines in files.items():
        place = other != name and locate(lines, row['excerpt'], other, near=row['line'])
        if place:
            elsewhere.append((other, *place))
    return elsewhere[0] if len(elsewhere) == 1 else None


def find_mention(places, row, keys):
    """The same for a row that has no quotation, only the keys it stands for."""
    found = [(file, line) for key in keys for file, line, *_ in places.get(fold_key(key), [])]
    if not found:
        return None
    file, line = min(found, key=lambda at: (at[0] != row['file'], abs(at[1] - row['line']) if at[0] == row['file'] else 0, at))
    return file, line, line


def _move_rows(use, find, pinned, target):
    """Move the current rows of one use; what is gone stays behind as history. Returns (moved, history)."""
    moved, history, kept = 0, 0, []
    for row in use['evidence']:
        place = None if row.get('historical') else find(row)
        if place:
            file, first, last = place
            row.update(file=file, line=first, url=blob(use['plugin'], target['commit'], file, first))
            row.pop('lineEnd', None)
            if last > first:
                row['lineEnd'] = last
            moved += 1
        elif not row.get('historical'):
            row.update(historical=True, version=pinned['version'])
            history += 1
        if all(row['url'] != other['url'] for other in kept):
            kept.append(row)
    use['evidence'] = kept
    return moved, history


def move(registry, plugin, target, files):
    """Change `registry` so that the repository stands at `target`. Returns (moved, history)."""
    pinned = registry['snapshots'][plugin]
    old = {field: pinned[field] for field in ('version', 'commit', 'url')}
    counts = []
    for _, use in _uses(registry['sources'], plugin):
        counts.append(_move_rows(use, lambda row: find_quotation(files, row), old, target))
    places = {}
    for key, found in mentions(files).items():
        places.setdefault(fold_key(key), []).extend(found)
    for entry in registry.get('cited', []):
        use = next((use for use in entry['uses'] if use['plugin'] == plugin), None)
        if use:
            counts.append(_move_rows(use, lambda row: find_mention(places, row, entry['keys']), old, target))
            continue
        # Nobody has to write anything about these addresses, so another repository joins by itself.
        found = find_mention(places, {'file': '', 'line': 0}, entry['keys'])
        if found:
            entry['uses'].append({'plugin': plugin, 'evidence': [{'file': found[0], 'line': found[1], 'url': blob(plugin, target['commit'], *found[:2])}]})
    moved, history = (sum(column) for column in zip(*counts, (0, 0)))
    if history:
        kept = registry.setdefault('historicalSnapshots', {}).setdefault(plugin, [])
        if all(row['version'] != old['version'] for row in kept):
            kept.append(old)
    pinned.update(target)
    return moved, history


# --- the whole run -------------------------------------------------------------

def _follow(registry, plugin, documents, latest):
    """(registry, moved, history, problems) after looking for a newer release of one repository."""
    pinned = registry['snapshots'][plugin]
    try:
        target = latest(plugin)
        if (target['version'], target['commit']) == (pinned['version'], pinned['commit']):
            return registry, 0, 0, []
        if version_of(target['version']) <= version_of(pinned['version']):
            return registry, 0, 0, [{'kind': 'retag_or_rollback', 'version': target['version'], 'commit': target['commit']}]
        changed = deepcopy(registry)
        moved, history = move(changed, plugin, target, documents.at(plugin, target['commit']))
        validate_catalog(changed)
        return changed, moved, history, []
    except CatalogError as error:
        return registry, 0, 0, [{'kind': 'invalid', 'id': error.problems[0][0] if error.problems else '', 'version': target['version'], 'detail': str(error)}]
    except Exception as error:
        return registry, 0, 0, [failure(error)]


def plan(registry, documents, latest):
    """Return (new registry, report) and leave the given registry as it is."""
    result, repositories, strangers = deepcopy(registry), {}, []
    checked = missing = answered = 0
    for plugin, before in registry['snapshots'].items():
        count, problems = verify(registry, plugin, documents)
        lost = sum(row['kind'] == 'quotation_missing' for row in problems)
        checked, missing = checked + count, missing + lost
        result, moved, history, more = _follow(result, plugin, documents, latest)
        after = result['snapshots'][plugin]
        try:
            files = documents.at(plugin, after['commit'])
            strangers += [{'plugin': plugin, **row, 'url': blob(plugin, after['commit'], row['file'], row['line'])}
                          for row in unregistered(result, plugin, files)]
            answered += 1
        except Exception as error:
            more.append(failure(error))
        repositories[plugin] = {'from': before['version'], 'to': after['version'], 'commit': after['commit'],
                                'moved': moved, 'history': history, 'verified': count - lost,
                                'problems': problems + [row for row in more if row not in problems]}
    changed = any(row['from'] != row['to'] for row in repositories.values())
    if not answered:
        status = 'error'
    elif strangers or any(row['problems'] for row in repositories.values()):
        status = 'attention'
    else:
        status = 'updated' if changed else 'current'
    return result, {'schemaVersion': 1, 'checkedAt': now(), 'status': status, 'changed': changed, 'repositories': repositories,
                    'unregistered': strangers, 'quotations': {'checked': checked, 'missing': missing}}


def publish(root, registry, original):
    """Replace the registry and both files made from it together, or leave all three as they were."""
    for name in ['data', *PUBLISHED]:
        if (root / name).is_symlink():
            raise ValueError('linked destination')
    # Next to the data, because a file can only be replaced in one step on the same drive.
    with tempfile.TemporaryDirectory(dir=root, prefix='.sync-') as folder:
        new, old = Path(folder) / 'new', Path(folder) / 'old'
        for copy in (new, old):
            shutil.copytree(root / 'data', copy / 'data')
        (new / REGISTRY).write_bytes(encode({**registry, 'updatedAt': now()}))
        build(new)
        if (root / REGISTRY).read_bytes() != original:
            raise ValueError('registry changed meanwhile')
        replaced = []
        try:
            for name in PUBLISHED:
                (new / name).replace(root / name)
                replaced.append(name)
        except BaseException:
            for name in replaced:
                (old / name).replace(root / name)
            raise


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='write the three data files')
    parser.add_argument('--report', type=Path, help='also write the report to this file')
    parser.add_argument('--checkouts', type=Path, help='read the repositories from the clones in this folder')
    args = parser.parse_args(argv)
    report = {'schemaVersion': 1, 'checkedAt': now(), 'repositories': {}, 'unregistered': [], 'quotations': {'checked': 0, 'missing': 0}}
    try:
        original = (root / REGISTRY).read_bytes()
        registry, report = plan(json.loads(original), Documents(args.checkouts), latest)
        if args.apply and report['changed']:
            publish(root, registry, original)
    except Exception as error:
        report.update(status='error', changed=False, error=failure(error))
    # Escaped, because a Korean Windows console cannot print every character.
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_bytes(encode(report))
    return EXIT[report['status']]


if __name__ == '__main__':
    raise SystemExit(main())
