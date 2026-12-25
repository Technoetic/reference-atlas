#!/usr/bin/env python3
"""출처 대장(data/registry.source.json)을 고치고, 거기서 나오는 공개 파일을 다시 만듭니다.

새 자료를 넣는 순서
  1. scan --out sheet.json    저장소 문서의 주소와 번호, 코드에 적힌 번호 가운데 대장에 없는 것마다 초안 카드를 만듭니다.
                              제목·연도·저자는 발행처 기록에서, 인용문은 문서에서 가져옵니다.
  2. sheet.json의 빈칸을 채웁니다. summary(무엇인지)·tags(주제)·purpose(어디에 썼는지)·status(어떻게 썼는지).
     쓸 수 있는 값은 작업표 위쪽에 적혀 있습니다.
     카드로 둘 자료가 아니면 reason만, 이미 있는 카드와 같은 자료면 see에 그 카드의 id만 적습니다.
  3. apply sheet.json         규칙에 맞는지 확인하고 대장에 넣은 뒤 공개 파일을 다시 만듭니다.
                              작업표를 만든 뒤에 새 릴리스가 나왔으면 인용문을 그 판으로 옮깁니다.
  4. render_cards.py          그림이 없는 카드가 있으면 이 명령으로 그림을 넣습니다(docs/art-studio.md).

이미 있는 카드를 고칠 때는 open ID…으로 작업표를 만들어 같은 순서를 따릅니다. ID 자리에는 주소나 번호를 적어도 됩니다.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys

import build_catalog
from addresses import mentions, unregistered
from build_catalog import ROOT, read_json, write_json
from catalog_rules import WORDS, CatalogError, catalog_problems, shown
from content_rules import document_problems, record_problems
from documents import Documents, blob
from metadata import Asker, differences, official, same_title, twins
from reference_identity import canonical_key, fold_key, index_of, name_key
import release_history
import render_cards
from spans import cite
from sync_releases import find_quotation

REGISTRY, GONE = 'data/registry.source.json', 'data/excluded-sources.json'
FIELDS = ('id', 'kind', 'title', 'url', 'year', 'yearBasis', 'firstAuthor', 'authorCount', 'summary', 'tags', 'keys', 'aliases', 'related', 'uses')
OPTIONAL = {'yearBasis', 'firstAuthor', 'authorCount', 'related'}
FACTS = ('title', 'url', 'year', 'firstAuthor', 'authorCount', 'kind', 'keys')
KIND = {'arxiv': 'paper', 'doi': 'paper', 'github': 'project', 'iso': 'format'}
QUOTATIONS = 3
ASKED, MOST_ASKED = ('title', 'url', 'year', 'yearBasis', 'firstAuthor', 'authorCount', 'keys'), 60


def find(registry, text):
    """The record with this id, address or number."""
    records = {source['id']: source for source in registry['sources']}
    known = canonical_key(text)
    record = records.get(text) or known and index_of(registry).strong.get(fold_key(known['key']))
    if not record:
        raise CatalogError(f'없는 이름입니다: {text}')
    return record


def _quotations(plugin, commit, files, places):
    """The first quotations of a source, one per file: reference lists first, release notes last."""
    rows, seen = [], set()
    for file, line, raw in sorted(places, key=lambda at: ('references' not in at[0], 'releases/' in at[0], at[:2])):
        if file in seen or len(rows) == QUOTATIONS:
            continue
        seen.add(file)
        first, last, excerpt = cite(files[file], line, file, [raw])
        rows.append({'file': file, 'line': first, 'url': blob(plugin, commit, file, first), 'excerpt': excerpt, **({'lineEnd': last} if last > first else {})})
    return rows


def _draft(raw, index, get):
    """A record with the publisher's facts and blanks for what only a reader can say."""
    found = canonical_key(raw)
    facts = official(raw, get) or {'kind': KIND.get(found['key'].split(':')[0], 'article'), 'title': '', 'year': None}
    keys = [found['key']]
    if facts['kind'] == 'paper' and facts['title']:
        keys += [key for key, title in twins(keys, get) if same_title(title, facts['title'])]
    known = [index.strong[fold_key(key)]['id'] for key in keys if fold_key(key) in index.strong]
    return {'id': found['key'], 'url': found['canonicalUrl'], **facts, 'summary': '', 'tags': [], 'keys': keys, 'aliases': [], 'uses': [], 'see': known[0] if known else ''}


def scan(registry, documents, get):
    """Draft cards for the addresses in the documents that still need a decision."""
    index, cards, drafted = index_of(registry), {}, {}
    for plugin, pin in registry['snapshots'].items():
        files = documents.at(plugin, pin['commit'])
        places = mentions(files)
        for row in unregistered(registry, plugin, files):
            known = index.strong.get(fold_key(row['key']))
            key = known['id'] if known else drafted.get(fold_key(row['key']), row['key'])
            if key not in cards:
                cards[key] = deepcopy(known) if known else _draft(row['raw'], index, get)
                drafted.update((fold_key(other), key) for other in cards[key]['keys'])
            uses = cards[key]['uses']
            if all(use['plugin'] != plugin for use in uses):
                uses.append({'plugin': plugin, 'role': 'reference', 'status': '', 'purpose': '', 'evidence': []})
            use = next(use for use in uses if use['plugin'] == plugin)
            use['evidence'] += _quotations(plugin, pin['commit'], files, places[row['key']])
    return list(cards.values())


def sheet(registry, cards):
    """A worksheet: the cards to fill in, with every value that may be used."""
    return {'topics': {row['name']: row['text'] for row in registry['topics']},
            'statuses': {name: f"{row['label']} - {row['text']}" for name, row in WORDS['statuses'].items()},
            'reasons': {name: text for name, text in WORDS['reasons'].items() if name not in ('gone', 'named')},
            'cards': [{**card, 'reason': '', 'see': card.get('see', '')} for card in cards]}


def read_sheet(path):
    """The cards of a worksheet. Raises CatalogError with the name of the file and the place."""
    try:
        cards = json.loads(path.read_text(encoding='utf-8-sig'))['cards']
    except json.JSONDecodeError as error:
        raise CatalogError(f'{path} {error.lineno}행 {error.colno}칸: JSON 문법에 맞지 않습니다 ({error.msg})') from error
    except UnicodeDecodeError as error:
        raise CatalogError(f'{path}: UTF-8로 저장해야 합니다') from error
    except (KeyError, TypeError) as error:
        raise CatalogError(f'{path}: cards 목록이 없습니다') from error
    if not isinstance(cards, list) or not all(isinstance(card, dict) and isinstance(card.get('id'), str) for card in cards):
        raise CatalogError(f'{path}: cards의 항목마다 id가 있어야 합니다')
    return cards


def bring_up(registry, cards, documents):
    """Move the quotations of an older sheet to the releases the registry stands at now. Returns how many moved."""
    moved = 0
    for card in cards:
        for use in card.get('uses') or []:
            pin = registry['snapshots'].get(use.get('plugin'))
            for row in use.get('evidence') or [] if pin else []:
                if row.get('historical') or f"/blob/{pin['commit']}/" in str(row.get('url')):
                    continue
                place = find_quotation(documents.at(use['plugin'], pin['commit']), row)
                if place:
                    row.pop('lineEnd', None)
                    row.update(file=place[0], line=place[1], url=blob(use['plugin'], pin['commit'], *place[:2]), **({'lineEnd': place[2]} if place[2] > place[1] else {}))
                    moved += 1
    return moved


def sheet_problems(registry, cards):
    """[(card, field, problem)] for what a sheet says and the registry could not keep."""
    ids, rows = {source['id'] for source in registry['sources']}, []
    joined = {card['id'] for card in cards if card.get('see') and not card.get('reason')}
    for card in cards:
        key, reason, see = card['id'], card.get('reason'), card.get('see')
        rows += [(key, name, f'모르는 칸입니다: {shown(card[name])}') for name in sorted(set(card) - {*FIELDS, 'reason', 'see'})]
        shapeless = [name for name in ('keys', 'aliases', 'uses') if not isinstance(card.get(name), list)]
        rows += [(key, name, f'목록이어야 합니다: {shown(card.get(name))}') for name in shapeless]
        written = [name for name in ('summary', 'tags') if card.get(name)]
        written += [f"uses[{use['plugin']}].{name}" for use in ([] if 'uses' in shapeless else card['uses']) for name in ('status', 'purpose') if use.get(name)]
        if reason and key in ids:
            rows.append((key, 'reason', f'이미 카드가 있는 자료입니다: {reason}'))
        elif reason and written:
            rows.append((key, 'reason', f"카드의 글도 적혀 있습니다({', '.join(written)}). 둘 가운데 하나를 지웁니다: {reason}"))
        if see and (see == key or see not in ids | {other['id'] for other in cards} - joined):
            rows.append((key, 'see', f'이어 붙일 카드가 없습니다: {see}'))
    return rows


def _cited(card, reason, see):
    """The row for an address that gets no card of its own."""
    uses = [{'plugin': use['plugin'], 'evidence': [{name: value for name, value in row.items() if name != 'excerpt'} for row in use['evidence']]} for use in card['uses']]
    return {'keys': card['keys'], 'title': card['title'] or card['url'], 'reason': reason, 'see': see, 'uses': uses}


def _join(record, card):
    """One source with two addresses: the record takes the keys, names and quotations of the card."""
    record['keys'] = list(dict.fromkeys([*record['keys'], *card['keys'], canonical_key(card['id'])['key']]))
    names = [name for name in (card['title'], *card['aliases']) if name and name_key(name) != name_key(record['title'])]
    record['aliases'] = list({name_key(name): name for name in [*names, *record['aliases']]}.values())
    for use in card['uses']:
        mine = next((row for row in record['uses'] if row['plugin'] == use['plugin']), None)
        if mine:
            mine.update({name: use[name] for name in ('status', 'purpose', 'caution') if use.get(name)})
            mine['evidence'] = list({row['url']: row for row in [*mine['evidence'], *use['evidence']]}.values())
        else:
            record['uses'].append(use)


def merge(registry, cards):
    """The registry with these cards in it. Whether they are fit to be shown is for problems_of() to say."""
    result = deepcopy(registry)
    records = {source['id']: source for source in result['sources']}
    # A card that joins another one comes last, because that one may be new, too.
    for card in sorted(deepcopy(cards), key=lambda card: bool(card.get('see') and not card.get('reason'))):
        key, reason, see = card['id'], card.pop('reason', None), card.pop('see', None)
        if reason:
            result['cited'].append(_cited(card, reason, see or None))
        elif see:
            records.pop(key, None)
            _join(records[see], card)
            for record in records.values():
                if key in record.get('related', []):
                    record['related'] = [see if other == key else other for other in record['related']]
        else:
            optional = OPTIONAL | {'summary'} if card.get('kind') == 'research-name' else OPTIONAL  # Nobody explains a bare name.
            records[key] = {name: card.get(name) for name in FIELDS if name not in optional or card.get(name)}
    result['sources'] = list(records.values())
    return result


def changes(before, after):
    """[(card, field, old, new)] for the facts and statuses of the cards that were there already."""
    rows, now = [], {source['id']: source for source in after['sources']}
    for old in before['sources']:
        new = now.get(old['id'], old)
        rows += [(old['id'], name, old.get(name), new.get(name)) for name in FACTS if old.get(name) != new.get(name)]
        was, is_now = ({use['plugin']: use.get('status') for use in source['uses']} for source in (old, new))
        rows += [(old['id'], f'uses[{plugin}].status', was.get(plugin), is_now.get(plugin)) for plugin in {**was, **is_now} if was.get(plugin) != is_now.get(plugin)]
    return rows


def save(root, registry, gone=None):
    """Write the registry, and the list of lost pages if it is given. Whatever could stop build() stops here, before any file changes."""
    release_history.commits(root)
    build_catalog.publish(registry, build_catalog.exclusions(gone or read_json(root / GONE)))
    if gone:
        write_json(root / GONE, gone)
    write_json(root / REGISTRY, {**registry, 'updatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds')})


def build(root=ROOT):
    """Everything that is made from the registry: (the public catalogue, the cards without a picture)."""
    release_history.commits(root)
    catalog = build_catalog.build(root)
    release_history.write(root)
    render_cards.write_index(root)
    pictured = {cover['source'] for cover in read_json(root / render_cards.ROWS)['covers']}
    return catalog, [source['id'] for source in catalog['sources'] if source['id'] not in pictured]


def problems_of(registry, documents=None, history=False):
    """Every problem of every record once: [(record, field, problem)]."""
    rows = catalog_problems(registry)
    try:
        rows += record_problems(registry) + (document_problems(registry, documents, history) if documents else [])
    except (AttributeError, KeyError, TypeError):
        if not rows:  # Otherwise the list already names the record that nobody can read further.
            raise
    return list(dict.fromkeys(rows))


def set_gone(registry, entries, key, code):
    """Take a card down because its original address answers 404 or 410, or put it back (code None)."""
    record = find(registry, key)
    key = record['id']
    kept = [entry for entry in entries if entry['id'] != key]
    if not code:
        return kept
    today = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    return [*kept, {'id': key, 'url': record['url'], 'title': record['title'], 'reason': f'http-{code}', 'checkedAt': today,
                    'checks': [f'{today}: the original address answered HTTP {code}']}]


def _print_rows(rows):
    """One heading per card, one line per field."""
    for key in dict.fromkeys(row[0] for row in rows):
        print(f'  {key}', *(f'    {field}: {text}' for other, field, text in rows if other == key), sep='\n', flush=True)


def _step(old, new):
    return ' → '.join('(없음)' if value in (None, []) else ', '.join(value) if isinstance(value, list) else str(value) for value in (old, new))


def changed_since(root, ref, cards):
    """The cards that are new or say other facts than the registry at this revision of git."""
    done = subprocess.run(['git', '-C', str(root), 'show', '--end-of-options', f'{ref}:{REGISTRY}'], capture_output=True)
    if done.returncode:
        raise CatalogError(f"git에서 이 판의 대장을 읽지 못했습니다: {ref} ({done.stderr.decode('utf-8', 'replace').strip()})")
    before = {source['id']: source for source in json.loads(done.stdout)['sources']}
    return [card for card in cards if any(card.get(name) != before.get(card['id'], {}).get(name) for name in ASKED)]


def _facts_of(registry, args, root):
    """The cards that `check --facts` asks about."""
    cards = [find(registry, text) for text in args.facts] or [source for source in registry['sources'] if source['kind'] != 'research-name']
    if not args.since:
        return cards
    # A record behind a number answers. Many pages do not, so they come last.
    cards = sorted(changed_since(root, args.since, cards), key=lambda card: all(key.startswith(('url:', 'name:')) for key in [card['id'], *card['keys']]))
    if len(cards) > MOST_ASKED:
        print(f'{args.since} 뒤에 바뀐 카드 {len(cards)}장 가운데 {MOST_ASKED}장만 묻습니다. 나머지 {len(cards) - MOST_ASKED}장은 묻지 않았습니다.')
    return cards[:MOST_ASKED]


def _print_facts(cards, get):
    """Ask the publishers again and print where a card differs from them."""
    different, silent = 0, []
    for card in cards:
        rows = differences(card, get)
        if rows is None:
            silent.append(card['id'])
        elif rows:
            different += 1
            _print_rows([(card['id'], field, f'빠진 번호 {theirs}' if field == 'keys' else _step(ours, theirs)) for field, ours, theirs in rows])
    print(f'발행처에 물은 카드 {len(cards)}장: 다른 것 {different}장(대장 → 발행처), 확인하지 못함 {len(silent)}장', *silent, sep='\n  ')
    if get.unanswered:
        print('답하지 않은 곳:', ', '.join(f'{host} {count}번' for host, count in get.unanswered.most_common()))


def _print_problems(rows):
    _print_rows(rows)
    print(f'고칠 것 {len(rows)}건' if rows else '문제가 없습니다.')


def _print_built(root):
    catalog, bare = build(root)
    print(release_history.basis(root))
    print(f"카드 {catalog['counts']['total']}장, 인용 {catalog['counts']['citations']}곳으로 공개 파일을 만들었습니다.")
    if bare:
        print(f'그림이 없는 카드 {len(bare)}장 (docs/art-studio.md):', *bare, sep='\n  ')


def _write_sheet(path, registry, cards):
    text = json.dumps(sheet(registry, cards), ensure_ascii=False, indent=2) + '\n'
    if path:
        path.write_text(text, encoding='utf-8', newline='\n')
        print(f'{path}에 카드 {len(cards)}장을 적었습니다.')
    else:
        print(text, end='')


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True, metavar='명령')
    where = argparse.ArgumentParser(add_help=False)
    where.add_argument('--checkouts', type=Path, metavar='폴더', help='저장소 문서를 이 폴더의 복제본에서 읽습니다(없으면 GitHub에서 받습니다)')
    out = argparse.ArgumentParser(add_help=False)
    out.add_argument('--out', type=Path, metavar='파일', help='작업표를 이 파일에 적습니다')
    commands.add_parser('scan', parents=[where, out], help='대장에 없는 주소와 번호의 초안 카드를 만듭니다')
    commands.add_parser('open', parents=[out], help='이미 있는 카드를 작업표로 꺼냅니다').add_argument('ids', nargs='+', metavar='ID')
    commands.add_parser('apply', parents=[where], help='작업표를 대장에 넣고 공개 파일을 만듭니다').add_argument('sheet', type=Path, metavar='파일')
    check = commands.add_parser('check', parents=[where], help='대장이 규칙에 맞는지 봅니다')
    check.add_argument('--quotations', action='store_true', help='인용문을 저장소 문서와도 대조합니다')
    check.add_argument('--history', action='store_true', help='지난 판의 인용문까지 대조합니다')
    check.add_argument('--facts', nargs='*', metavar='ID', help='제목·연도·저자·번호를 발행처에 다시 물어 다른 것만 보여 줍니다(ID가 없으면 모든 카드). 다른 것이 있어도 실패로 끝나지 않습니다')
    check.add_argument('--since', metavar='판', help=f'--facts로 묻는 카드를 이 git 판(예: origin/main) 뒤에 새로 넣거나 사실을 고친 것으로 줄입니다(많아도 {MOST_ASKED}장)')
    commands.add_parser('build', help='대장에서 공개 파일을 다시 만듭니다')
    gone = commands.add_parser('gone', help='원본 주소가 없어진 카드를 내립니다')
    gone.add_argument('id', metavar='ID')
    gone.add_argument('code', type=int, choices=(404, 410), help='원본 주소가 돌려준 답')
    commands.add_parser('back', help='내렸던 카드를 되돌립니다').add_argument('id', metavar='ID')
    args = parser.parse_args(argv)
    if args.command == 'check' and args.since and args.facts is None:
        check.error('--since는 --facts와 함께 씁니다')
    return args


def run(args, root, get):
    registry = read_json(root / REGISTRY)
    if args.command == 'scan':
        _write_sheet(args.out, registry, scan(registry, Documents(args.checkouts), get))
    elif args.command == 'open':
        _write_sheet(args.out, registry, [find(registry, text) for text in args.ids])
    elif args.command == 'apply':
        cards = read_sheet(args.sheet)
        moved = bring_up(registry, cards, Documents(args.checkouts))
        rows = sheet_problems(registry, cards)
        unfit = {key for key, field, _ in rows if field in ('keys', 'aliases', 'uses', 'reason', 'see')}
        merged = merge(registry, [card for card in cards if card['id'] not in unfit])
        rows += problems_of(merged)
        if rows:
            _print_problems(rows)
            return 1
        changed = changes(registry, merged)
        if moved:
            print(f'작업표의 인용문 {moved}곳을 새 릴리스의 줄로 옮겼습니다.')
        if changed:
            print('이미 있던 카드에서 바뀐 것')
            _print_rows([(key, field, _step(old, new)) for key, field, old, new in changed])
        led = [(row['title'], find(merged, row['see'])['title']) for row in merged['cited'] if row.get('see') and row not in registry.get('cited', [])]
        if led:
            print('카드 없이 나온 곳만 적고 다른 카드로 잇는 것', *(f'  {title} → {card}' for title, card in led), sep='\n')
        save(root, merged)
        _print_built(root)
    elif args.command == 'check':
        reads = args.quotations or args.history
        rows = problems_of(registry, Documents(args.checkouts) if reads else None, args.history)
        _print_problems(rows)
        if args.facts is not None:
            _print_facts(_facts_of(registry, args, root), get)
        return 1 if rows else 0
    elif args.command == 'build':
        _print_built(root)
    else:
        excluded = read_json(root / GONE)
        excluded['sources'] = set_gone(registry, excluded['sources'], args.id, getattr(args, 'code', None))
        save(root, registry, excluded)
        _print_built(root)
    return 0


def main(argv=None, root=ROOT, get=None):
    if not sys.stdout.isatty() and hasattr(sys.stdout, 'reconfigure'):
        # Windows would otherwise write its old code page into pipes and files.
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        return run(parse(argv), root, get or Asker())
    except KeyError as error:
        print(f'없는 이름입니다: {error}', file=sys.stderr)
    except (CatalogError, OSError, ValueError) as error:
        print(f'멈췄습니다: {error}', file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
