#!/usr/bin/env python3
"""출처 대장(data/registry.source.json)을 고치고, 거기서 나오는 공개 파일을 다시 만듭니다.

새 자료를 넣는 순서
  1. scan --out sheet.json    저장소 문서에는 있는데 대장에 없는 주소마다 초안 카드를 만듭니다.
                              제목·연도·저자는 발행처 기록에서, 인용문은 문서에서 가져옵니다.
  2. sheet.json의 빈칸을 채웁니다. summary(무엇인지)·tags(주제)·purpose(어디에 썼는지)·status(어떻게 썼는지).
     쓸 수 있는 값은 작업표 위쪽에 적혀 있습니다.
     카드로 둘 자료가 아니면 reason만, 이미 있는 카드와 같은 자료면 see에 그 카드의 id만 적습니다.
  3. apply sheet.json         규칙에 맞는지 확인하고 대장에 넣은 뒤 공개 파일을 다시 만듭니다.
  4. render_cards.py          그림이 없는 카드가 있으면 이 명령으로 그림을 넣습니다(docs/art-studio.md).

이미 있는 카드를 고칠 때는 open ID…으로 작업표를 만들어 같은 순서를 따릅니다.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys

import build_catalog
from addresses import mentions, unregistered
from build_catalog import ROOT, read_json, write_json
from catalog_rules import WORDS, CatalogError, validate_catalog
from content_rules import document_problems, record_problems
from documents import Documents, blob
from metadata import official
from reference_identity import canonical_key, fold_key, index_of, name_key
import release_history
import render_cards
from spans import cite

REGISTRY, GONE = 'data/registry.source.json', 'data/excluded-sources.json'
FIELDS = ('id', 'kind', 'title', 'url', 'year', 'yearBasis', 'firstAuthor', 'authorCount', 'summary', 'tags', 'keys', 'aliases', 'related', 'uses')
OPTIONAL = {'yearBasis', 'firstAuthor', 'authorCount', 'related'}
KIND = {'arxiv': 'paper', 'doi': 'paper', 'github': 'project'}
QUOTATIONS = 3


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


def _draft(raw, ask):
    """A record with the publisher's facts and blanks for what only a reader can say."""
    found = canonical_key(raw)
    facts = ask(raw) or {'kind': KIND.get(found['key'].split(':')[0], 'article'), 'title': '', 'year': None}
    return {'id': found['key'], 'url': found['canonicalUrl'], **facts, 'summary': '', 'tags': [], 'keys': [found['key']], 'aliases': [], 'uses': []}


def scan(registry, documents, ask=official):
    """Draft cards for the addresses in the documents that still need a decision."""
    index, cards = index_of(registry), {}
    for plugin, pin in registry['snapshots'].items():
        files = documents.at(plugin, pin['commit'])
        places = mentions(files)
        for row in unregistered(registry, plugin, files):
            known = index.strong.get(fold_key(row['key']))
            key = known['id'] if known else row['key']
            if key not in cards:
                cards[key] = deepcopy(known) if known else _draft(row['raw'], ask)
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
            'cards': [{**card, 'reason': '', 'see': ''} for card in cards]}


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
    """The registry with these cards in it. Raises CatalogError at a card nobody could show."""
    result = deepcopy(registry)
    records = {source['id']: source for source in result['sources']}
    for card in deepcopy(cards):
        key, reason, see = card['id'], card.pop('reason', None), card.pop('see', None)
        if set(card) - {*FIELDS}:
            raise CatalogError(f"{key}: unknown field {', '.join(sorted(set(card) - {*FIELDS}))}")
        if reason and key in records:
            raise CatalogError(f'{key}: already has a card, so it cannot become a cited row')
        if reason:
            result['cited'].append(_cited(card, reason, see or None))
        elif see:
            records.pop(key, None)
            _join(records[see], card)
            for record in records.values():
                if key in record.get('related', []):
                    record['related'] = [see if other == key else other for other in record['related']]
        else:
            records[key] = {name: card.get(name) for name in FIELDS if name not in OPTIONAL or card.get(name)}
    result['sources'] = list(records.values())
    return validate_catalog(result)


def save(root, registry):
    write_json(root / REGISTRY, {**registry, 'updatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds')})


def build(root=ROOT):
    """Everything that is made from the registry: (the public catalogue, the cards without a picture)."""
    catalog = build_catalog.build(root)
    release_history.write(root)
    render_cards.write_index(root)
    pictured = {cover['source'] for cover in read_json(root / render_cards.ROWS)['covers']}
    return catalog, [source['id'] for source in catalog['sources'] if source['id'] not in pictured]


def problems_of(registry, documents=None, history=False):
    rows = record_problems(registry)
    return rows + (document_problems(registry, documents, history) if documents else [])


def set_gone(registry, entries, key, code):
    """Take a card down because its original address answers 404 or 410, or put it back (code None)."""
    record = next((source for source in registry['sources'] if source['id'] == key), None)
    if not record:
        raise CatalogError(f'{key}: is not in the registry')
    kept = [entry for entry in entries if entry['id'] != key]
    if not code:
        return kept
    today = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    return [*kept, {'id': key, 'url': record['url'], 'title': record['title'], 'reason': f'http-{code}', 'checkedAt': today,
                    'checks': [f'{today}: the original address answered HTTP {code}']}]


def _print_problems(rows):
    for key, field, problem in rows:
        print(f'  {key}\n    {field}: {problem}')
    print(f'고칠 것 {len(rows)}건' if rows else '문제가 없습니다.')


def _print_built(root):
    catalog, bare = build(root)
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
    commands.add_parser('scan', parents=[where, out], help='대장에 없는 주소의 초안 카드를 만듭니다')
    commands.add_parser('open', parents=[out], help='이미 있는 카드를 작업표로 꺼냅니다').add_argument('ids', nargs='+', metavar='ID')
    commands.add_parser('apply', help='작업표를 대장에 넣고 공개 파일을 만듭니다').add_argument('sheet', type=Path, metavar='파일')
    check = commands.add_parser('check', parents=[where], help='대장이 규칙에 맞는지 봅니다')
    check.add_argument('--quotations', action='store_true', help='인용문을 저장소 문서와도 대조합니다')
    check.add_argument('--history', action='store_true', help='지난 판의 인용문까지 대조합니다')
    commands.add_parser('build', help='대장에서 공개 파일을 다시 만듭니다')
    gone = commands.add_parser('gone', help='원본 주소가 없어진 카드를 내립니다')
    gone.add_argument('id', metavar='ID')
    gone.add_argument('code', type=int, choices=(404, 410), help='원본 주소가 돌려준 답')
    commands.add_parser('back', help='내렸던 카드를 되돌립니다').add_argument('id', metavar='ID')
    return parser.parse_args(argv)


def run(args, root, ask):
    registry = read_json(root / REGISTRY)
    if args.command == 'scan':
        _write_sheet(args.out, registry, scan(registry, Documents(args.checkouts), ask))
    elif args.command == 'open':
        records = {source['id']: source for source in registry['sources']}
        _write_sheet(args.out, registry, [records[key] for key in args.ids])
    elif args.command == 'apply':
        merged = merge(registry, read_json(args.sheet)['cards'])
        rows = problems_of(merged)
        if rows:
            _print_problems(rows)
            return 1
        save(root, merged)
        _print_built(root)
    elif args.command == 'check':
        reads = args.quotations or args.history
        rows = problems_of(validate_catalog(registry), Documents(args.checkouts) if reads else None, args.history)
        _print_problems(rows)
        return 1 if rows else 0
    elif args.command == 'build':
        _print_built(root)
    else:
        excluded = read_json(root / GONE)
        excluded['sources'] = set_gone(registry, excluded['sources'], args.id, getattr(args, 'code', None))
        write_json(root / GONE, excluded)
        save(root, registry)
        _print_built(root)
    return 0


def main(argv=None, root=ROOT, ask=official):
    if not sys.stdout.isatty() and hasattr(sys.stdout, 'reconfigure'):
        # Windows would otherwise write its old code page into pipes and files.
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        return run(parse(argv), root, ask)
    except KeyError as error:
        print(f'없는 이름입니다: {error}', file=sys.stderr)
    except (CatalogError, OSError, ValueError) as error:
        print(f'멈췄습니다: {error}', file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
