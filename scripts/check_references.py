#!/usr/bin/env python3
"""Ask whether sources are already in the Reference Atlas.

Give titles, web addresses, arXiv numbers, DOIs, GitHub addresses, RFC, ISO or CVE numbers.
Nothing you ask about is sent anywhere; --published downloads the public catalogue only.

Exit codes: 0 answered, 2 the catalogue could not be read, 3 a source is already known
(with --fail-on-known), 4 at least one input could not be understood.
"""
import argparse
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from catalog_rules import validate_catalog
from reference_identity import find_matches, read_table, source_slug

SITE = 'https://technoetic.github.io/reference-atlas/'
OWN_CATALOG = Path(__file__).resolve().parents[1] / 'data/catalog.json'
CATALOG_LIMIT, INPUT_LIMIT, MOST_INPUTS = 8 << 20, 2 << 20, 1000
WORDS = read_table('words.mjs')
ANSWERS = {
    'known': '이미 참고한 자료',
    'possible': '비슷한 자료가 있음 - 같은 것인지 확인 필요',
    'cited': '카드는 없지만 저장소 문서에 나옴',
    'not_found': '이 목록에 없음',
    'invalid': '알아볼 수 없는 입력',
}
# What to do after "not found", which depends on what was asked.
ADVICE = {
    'name': '이름만 견주었습니다. 번호나 주소로 다시 묻고, 주제는 사이트에서 찾아보세요.',
    'number': '같은 자료가 다른 번호로 등록돼 있을 수 있습니다. 제목으로도 물어보세요.',
    'citing': '이 목록이 다루는 저장소 자신의 주소입니다.',
}
NO_CATALOG = '이 사본에는 목록 파일이 없습니다. --published를 붙이거나 --catalog로 파일을 주세요.'
NOTICE = ('not_found는 이 목록에 없다는 뜻일 뿐, 새로운 자료라는 증거가 아닙니다. '
          'possible은 이름이나 주소가 비슷한 자료이니 같은 것인지 직접 확인해야 합니다.')


def read_file(path, limit):
    if path.stat().st_size > limit:
        raise ValueError(f'{path.name} is too large')
    return path.read_text(encoding='utf-8-sig')


def download(attempts=2):
    """The catalogue the public site serves now."""
    for left in reversed(range(attempts)):
        request = Request(f'{SITE}data/catalog.json?_at={time.time_ns()}', headers={'Cache-Control': 'no-cache', 'User-Agent': 'ReferenceAtlas/3'})
        try:
            with urlopen(request, timeout=30) as response:
                raw = response.read(CATALOG_LIMIT + 1)
            break
        except OSError as error:
            if isinstance(error, HTTPError):
                error.close()
            if not left or isinstance(error, HTTPError) and error.code < 500:
                raise
            time.sleep(1)
    if len(raw) > CATALOG_LIMIT:
        raise ValueError('the published catalogue is too large')
    return raw.decode('utf-8-sig')


def load(args):
    if args.published:
        return download()
    if not args.catalog and not OWN_CATALOG.exists():
        raise ValueError(NO_CATALOG)
    return read_file(args.catalog or OWN_CATALOG, CATALOG_LIMIT)


def answer(catalog, text):
    """What the web app answers, plus the address of each source's own page."""
    found = find_matches(catalog, text)
    matches = [{**source, 'page': f"{SITE}s/{source_slug(source['id'])}/"} for source in found['matches']]
    if found['status'] == 'possible':
        # Up to twenty candidates: say how often each one is quoted instead of quoting it.
        for source in matches:
            source['uses'] = [{**{name: value for name, value in use.items() if name != 'evidence'}, 'count': len(use['evidence'])} for use in source['uses']]
    return {'input': text, **found, 'matches': matches}


def advice(result):
    if result['basis'] == 'citing':
        return ADVICE['citing']
    return ADVICE['name' if result['key'].startswith('name:') else 'number']


def as_text(result):
    lines = [f"[{result['status']}] {ANSWERS[result['status']]}: {result['input']}"]
    if result['status'] == 'not_found':
        lines.append(f'  {advice(result)}')
    for source in result['matches']:
        year = f" ({source['year']})" if source.get('year') else ''
        lines += [f"  {source['title']}{year}", f"    {source.get('summary', '')}", f"    원문 {source.get('url') or '-'}", f"    카드 {source['page']}"]
        for use in source['uses']:
            status = WORDS['statuses'].get(use.get('status'), {}).get('label', '참조')
            lines.append(f"    {use['plugin']} [{status}] {use.get('purpose', '')}".rstrip())
    if result['matchCount'] > len(result['matches']):
        lines.append(f"  이 밖에 {result['matchCount'] - len(result['matches'])}건")
    for row in result['cited']:
        lines.append(f"  {row['title']} - {WORDS['reasons'].get(row['reason'], '')}")
        if row.get('see'):
            lines.append(f"    이어지는 카드 {SITE}s/{source_slug(row['see'])}/")
        # GitHub jumps to a line only in the plain view of a document.
        lines += [f"    {place['url'].replace('#', '?plain=1#')}" for use in row['uses'] for place in use['evidence'][:3]]
    return '\n'.join(lines)


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    where = parser.add_mutually_exclusive_group()
    where.add_argument('--catalog', type=Path, help='catalogue file (default: this checkout)')
    where.add_argument('--published', action='store_true', help='ask the catalogue the public site serves now')
    parser.add_argument('--url', action='append', default=[], metavar='TEXT', help='address, number or title to look up; repeatable')
    parser.add_argument('--input', type=Path, metavar='FILE', help='UTF-8 file with one candidate per line')
    parser.add_argument('--json', action='store_true', help='print JSON')
    parser.add_argument('--ascii', action='store_true', help='escape every character outside ASCII in the JSON')
    parser.add_argument('--fail-on-known', action='store_true', help='exit with 3 when a source is already known')
    return parser.parse_args(argv)


def main(argv=None):
    args = parse(argv)
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty() and hasattr(stream, 'reconfigure'):
            # Windows would otherwise write its old code page into pipes and files.
            stream.reconfigure(encoding='utf-8', errors='backslashreplace')
    try:
        texts = args.url + ([line.strip() for line in read_file(args.input, INPUT_LIMIT).splitlines() if line.strip()] if args.input else [])
        if not 0 < len(texts) <= MOST_INPUTS:
            raise ValueError(f'give between 1 and {MOST_INPUTS} candidates with --url or --input')
        catalog = validate_catalog(json.loads(load(args)))
    except (OSError, ValueError) as error:
        print(json.dumps({'status': 'error', 'message': str(error)}, ensure_ascii=args.ascii) if args.json else f'멈췄습니다: {error}', file=sys.stderr)
        return 2
    results = [answer(catalog, text) for text in texts]
    if args.json:
        print(json.dumps({'schemaVersion': 1, 'catalogUpdatedAt': catalog.get('updatedAt'), 'snapshots': {name: row['version'] for name, row in catalog.get('snapshots', {}).items()},
                          'results': results, 'notice': NOTICE}, ensure_ascii=args.ascii))
    else:
        print('\n\n'.join([*map(as_text, results), NOTICE]))
    statuses = {result['status'] for result in results}
    if args.fail_on_known and 'known' in statuses:
        return 3
    return 4 if 'invalid' in statuses else 0


if __name__ == '__main__':
    raise SystemExit(main())
