#!/usr/bin/env python3
"""Make src/core/release-index.mjs, the list of what each update brought to the catalogue.

Nobody keeps this list by hand. It compares the versions of data/catalog.json that git holds, newest
first, with one row for every step that changed a pinned release or the set of cards. The library page
shows the rows and filters by them (?release=...), and a card takes its "added on" date from the newest
row that lists it.

The steps
  - The file in the working copy comes first, committed or not, so that the list can go into the
    same commit as the data. After that commit the first two versions are equal and nothing changes.
  - Commits made on a branch since it left origin/main are passed over, because a merge makes one
    step of them. CI makes the list again from the merged commit and stops when the file differs.

The rows
  - A card is followed by the source it stands for, not by its id. A card that got another id was not
    added again, and when two cards became one, one was removed.
  - `added` names cards of today only, because the page links to them.
  - `total` counts the cards of that time. It is part of a row's address (releaseId in
    src/core/catalog.mjs), so counting it differently would break links people have shared.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
from functools import cache
import json
from pathlib import Path
import subprocess
import sys

from reference_identity import REPOSITORY_LIST, canonical_key, fold_key, index_of

ROOT = Path(__file__).resolve().parents[1]
CATALOG, LIST = 'data/catalog.json', 'src/core/release-index.mjs'
ROWS = 16
KOREA = timezone(timedelta(hours=9))
FORMER = {name: row['id'] for row in REPOSITORY_LIST for name in row['former']}
NEEDED = ('갱신 이력을 셀 git 이력이 없습니다. 이력을 모두 받은 복제본에서 다시 하십시오. '
          '얕은 복제본은 git fetch --unshallow로 마저 받고, 내려받은 ZIP에는 이력이 없습니다.')


def _git(root, *words):
    done = subprocess.run(['git', '-C', str(root), *words], capture_output=True)
    if done.returncode:
        raise ValueError(f"{NEEDED} (git {words[0]}: {done.stderr.decode('utf-8', 'replace').strip()})")
    return done.stdout


def _published(root):
    """The newest commit of origin/main that this work is built on."""
    try:
        return _git(root, 'merge-base', 'HEAD', 'origin/main').decode().strip()
    except ValueError:
        return 'HEAD'


def basis(root=ROOT):
    """One Korean line that says which commit the list was counted from, and warns when origin/main looks old."""
    commit = _published(root)
    if commit == 'HEAD':
        return '갱신 이력: origin/main을 찾지 못해 이 가지의 커밋을 하나씩 셌습니다. git fetch origin 뒤에 다시 만드십시오.'
    # Only GitHub writes these messages, when a pull request is merged into main.
    merged = _git(root, 'log', '-1', '--format=%h', '--grep=^Merge pull request #', '--grep=(#[0-9][0-9]*)$', 'origin/main..HEAD').decode().strip()
    late = f' 이 가지에는 origin/main보다 새로운 main의 커밋 {merged}이 있습니다. git fetch origin 뒤에 다시 만드십시오.' if merged else ''
    return f'갱신 이력을 main의 커밋 {commit[:7]}부터 셌습니다.{late}'


def commits(root=ROOT):
    """The published commits that changed the catalogue, newest first. A shallow clone would make a short list look whole."""
    if _git(root, 'rev-parse', '--is-shallow-repository').strip() == b'true':
        raise ValueError(NEEDED)
    found = _git(root, 'rev-list', '--first-parent', _published(root), '--', CATALOG).decode().split()
    if not found:
        raise ValueError(NEEDED)
    return found


def snapshots(root=ROOT):
    """The catalogue in the working copy, then the published ones, newest first."""
    yield json.loads((root / CATALOG).read_text(encoding='utf-8'))
    for commit in commits(root):
        yield json.loads(_git(root, 'show', f'{commit}:{CATALOG}'))


def _today(catalog):
    """A function from any id a card ever had to the card's id now. An id without a card stays itself."""
    own = {key: source['id'] for source in catalog['sources'] for key in [source['id'], *source['keys']]}
    strong = index_of(catalog).strong

    @cache
    def card(old):
        found = canonical_key(old)
        source = strong.get(fold_key(found['key'])) if found else None
        return own.get(old) or (source['id'] if source else old)
    return card


def _cards(snapshot, card):
    """{card of today: how many cards of the snapshot it stands for}"""
    return Counter(card(source['id']) for source in snapshot['sources'] if source['kind'] != 'research-name')


def _versions(snapshot):
    return {FORMER.get(plugin, plugin): pin['version'] for plugin, pin in snapshot['snapshots'].items()}


def _day(moment):
    at = datetime.fromisoformat(moment.replace('Z', '+00:00'))
    if at.tzinfo is None:
        raise ValueError('the date of a snapshot needs a timezone')
    return at.astimezone(KOREA).date().isoformat()


def changes(snapshots, limit=ROWS):
    """The newest rows, from snapshots given newest first."""
    snapshots = iter(snapshots)
    after = next(snapshots)
    card = _today(after)
    today, rows = set(_cards(after, card)), []
    for before in snapshots:
        new, old, was = _cards(after, card), _cards(before, card), _versions(before)
        versions = {plugin: [was.get(plugin), version] for plugin, version in _versions(after).items() if version != was.get(plugin)}
        if versions or new != old:
            rows.append({'date': _day(after['updatedAt']), 'versions': versions,
                         'added': sorted(key for key in new if key not in old and key in today),
                         'removed': (old - new).total(), 'total': new.total()})
        if len(rows) == limit:
            break
        after = before
    return rows


def write(root=ROOT):
    rows = changes(snapshots(root))
    if not rows:
        raise ValueError(NEEDED)
    text = json.dumps(rows, ensure_ascii=False, indent=2)
    (root / LIST).write_text(f'// Generated by scripts/release_history.py from public snapshots.\nexport const releases = {text};\n',
                             encoding='utf-8', newline='\n')
    return rows


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    written = write()
    print(basis())
    print(f"{len(written)} rows, {written[0]['total']} cards in the newest")
