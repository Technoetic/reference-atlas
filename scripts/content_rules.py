"""Whether the registry serves a reader, beyond being well formed.

catalog_rules.py asks if the app can show a record. These rules ask if the record is worth
showing: every card explained in plain Korean, publisher facts that agree with each other,
one card per source, and quotations that stand in the cited document.
"""
import re

from addresses import mentions, unregistered
from catalog_rules import COMMIT, EMPTY, shown
from quotes import cut_inside, normalize, unmarked_cut
from reference_identity import canonical_key, fold_key, index_of, name_key
from spans import locate

# Words that readers of earlier versions did not understand, and signs that Markdown would swallow.
UNCLEAR = re.compile('영수증|위생|엣지|티어|거버넌스|하네스|클린룸|저희|우리 |[~`]|TODO|예시 글')
PRIVATE = re.compile(r'\b[A-Za-z]:[\\/](?!/)|/(?:Users|home)/|[\w.+-]+@[\w-]+\.[a-z]{2,}', re.I)
KOREAN = re.compile('[가-힣]')
SUMMARY, PURPOSE = range(15, 91), range(20, 181)
# Words that stand in so many names and addresses that having them in common means nothing.
EVERYWHERE = frozenset('url name doi arxiv github gitlab http https www com org net gov html docs doc api the and for with your from '
                       'security official news blog guide manual page pages reference documentation library software'.split())


def _sentence(text, where, sizes):
    if not text or not text.strip():
        yield where, EMPTY
        return
    if not KOREAN.search(text):
        yield where, f'한국어가 아닙니다: {shown(text)}'
    if len(text) not in sizes:
        yield where, f'{len(text)}자입니다. {sizes[0]}~{sizes[-1]}자로 적습니다: {shown(text)}'
    unclear = UNCLEAR.search(text)
    if unclear:
        yield where, f'쓰지 않는 말이나 기호가 있습니다: {shown(unclear[0].strip())}'
    if text != normalize(text):
        yield where, f'빈칸이 남거나 겹칩니다: {shown(text)}'


def _texts(source):
    yield from _sentence(source.get('summary'), 'summary', SUMMARY)
    if (source.get('summary') or '').endswith(('.', '다', '요')):
        yield 'summary', f"문장이 아니라 명사로 끝나는 구로 적습니다: {shown(source['summary'])}"
    for use in source['uses']:
        where = f"uses[{use['plugin']}]"
        yield from _sentence(use.get('purpose'), f'{where}.purpose', PURPOSE)
        for name in ('purpose', 'caution'):
            if use.get(name) and not use[name].endswith('니다.'):
                yield f'{where}.{name}', f'"니다."로 끝나야 합니다: {shown(use[name])}'
        if 'status' not in use:
            yield f'{where}.status', EMPTY


def _facts(source):
    title, year, keys = source['title'], source.get('year'), source['keys']
    if title != normalize(title) or re.search(r'<[a-z/]|\\[a-z]+\{|\$[^$]+\$|\*\*|(?:…|\.\.\.)$', title):
        yield 'title', f'꾸밈 기호나 빈칸이 있거나 잘렸습니다: {shown(title)}'
    if (year is None) != ('yearBasis' not in source):
        yield 'year', f"year와 yearBasis는 함께 적습니다: {shown(year)}, {shown(source.get('yearBasis'))}"
    first = re.match(r'arxiv:(\d\d)\d\d\.', source['id'])
    if first and year != 2000 + int(first[1]):
        yield 'year', f'arXiv 번호의 연도(첫 판)와 다릅니다: {shown(year)}'
    kinds = {'arxiv': {'paper'}, 'github': {'project', 'format'}}.get(source['id'].split(':')[0])
    if any(key.startswith('doi:10.17487/rfc') for key in keys):
        kinds = {'format'}
    if kinds and source['kind'] not in kinds:
        yield 'kind', f"{' 또는 '.join(sorted(kinds))}이어야 합니다: {shown(source['kind'])}"
    names = [name_key(name) for name in [title, *source['aliases']]]
    if len(names) != len(set(names)):
        yield 'aliases', f"제목이나 다른 이름과 겹칩니다: {shown(source['aliases'])}"
    for name in source['aliases']:
        found = canonical_key(name)
        if found and not found['key'].startswith('name:'):
            yield 'aliases', f"주소나 번호는 keys에 {found['key']}로 적습니다: {name}"


def _identity(source, index):
    """The id and the address are among the keys, and every key is in its usual form and leads here."""
    keys = {fold_key(key) for key in source['keys']}
    for text in filter(None, [source['id'], source.get('url')]):
        found = canonical_key(text)
        if found and not found['key'].startswith('name:') and fold_key(found['key']) not in keys:
            yield 'keys', f"{found['key']}가 빠졌습니다"
    for key in source['keys']:
        found = canonical_key(key)
        if not key.startswith('name:') and (not found or found['key'] != key):
            yield 'keys', f"{found['key'] if found else '주소나 번호'}로 적습니다: {key}"
        elif not key.startswith('name:') and index.strong.get(fold_key(key)) is not source:
            yield 'keys', f'다른 카드로 이어지는 식별자입니다: {key}'


def _words(*texts):
    return {word for word in re.findall(r'[^\W_]{3,}', ' '.join(texts).lower()) if not word.isdigit()} - EVERYWHERE


def _lines(uses):
    return {(use['plugin'], row['file'], line) for use in uses for row in use['evidence'] for line in range(row['line'], row.get('lineEnd', row['line']) + 1)}


def _belongs(row, card):
    """A page without a card has a word of its name or address in common with the card it leads to, or the same line cites both."""
    return bool(_words(row['title'], *row['keys']) & _words(card['title'], card['url'], *card['keys'], *card['aliases']) or _lines(row['uses']) & _lines(card['uses']))


def record_problems(registry):
    """[(record, field, problem)] for everything that can be judged without the documents."""
    index, found, seen = index_of(registry), [], {}
    pairs = {(source['id'], other) for source in registry['sources'] for other in source.get('related', [])}
    for source in registry['sources']:
        rules = [_facts(source), _identity(source, index)]
        if source['kind'] != 'research-name':
            rules.append(_texts(source))
        found += [(source['id'], *problem) for rule in rules for problem in rule]
        found += [(source['id'], 'related', f'그 카드의 related에 이 카드가 없습니다: {other}') for one, other in sorted(pairs) if one == source['id'] and (other, one) not in pairs]
        for use in source['uses']:
            places = [row['url'] for row in use['evidence']]
            if len(places) != len(set(places)):
                found.append((source['id'], f"uses[{use['plugin']}].evidence", '같은 줄을 두 번 인용했습니다'))
        for name in (source['title'], source.get('summary'), *source['aliases'], *(use.get('purpose') for use in source['uses'])):
            if name and PRIVATE.search(name):
                found.append((source['id'], 'text', f'컴퓨터의 경로나 메일 주소가 들어 있습니다: {shown(name)}'))
        same = seen.setdefault(name_key(source['title']), source)
        if same is not source and not {same['id'], source['id']} <= {name for pair in pairs for name in pair}:
            found.append((source['id'], 'title', f"{same['id']}와 제목이 같습니다. 같은 자료이면 see에 그 id를 적고, 다른 자료이면 related로 서로 잇습니다: {source['title']}"))
    cards = {source['id']: source for source in registry['sources']}
    for row in registry.get('cited', []):
        found += [(row['keys'][0], 'keys', f'정해진 꼴이 아닙니다: {key}') for key in row['keys'] if (canonical_key(key) or {}).get('key') != key]
        # The number of a vulnerability says nothing about the project it is in.
        if row.get('see') and row['reason'] not in ('vulnerability', 'corrected') and not _belongs(row, cards[row['see']]):
            found.append((row['keys'][0], 'see', f"{row['title']}와 이 카드를 잇는 말도 같은 줄도 없습니다. 맞는 카드인지 확인하십시오: {row['see']}"))
    return found


def _commit(row):
    return re.search(f'/blob/({COMMIT.pattern})/', row['url'])[1]


def document_problems(registry, documents, history=False):
    """[(record, field, problem)] after reading the cited documents again.

    Old versions are left to the nightly run unless `history` is set: they cannot change.
    """
    found = []
    pinned = {plugin: documents.at(plugin, pin['commit']) for plugin, pin in registry['snapshots'].items()}
    written = {plugin: {fold_key(key): {(file, line) for file, line, _ in places} for key, places in mentions(files).items()} for plugin, files in pinned.items()}
    for source in registry['sources']:
        for use in source['uses']:
            for row in use['evidence']:
                if row.get('historical') and not history:
                    continue
                files = documents.at(use['plugin'], _commit(row)) if row.get('historical') else pinned[use['plugin']]
                lines, place = files.get(row['file'], []), f"{row['file']}:{row['line']}"
                where = locate(lines, row['excerpt'], row['file'], near=row['line'])
                if where != (row['line'], row.get('lineEnd', row['line'])):
                    found.append((source['id'], place, f"인용문이 {'~'.join(map(str, dict.fromkeys(where)))}행에 있습니다" if where else '인용문이 문서에 없습니다'))
                elif where[0] == where[1] and unmarked_cut(row['excerpt'], lines[where[0] - 1]):
                    found.append((source['id'], place, '자른 자리에 …가 없습니다'))
                elif cut_inside(row['excerpt'], ' '.join(lines[where[0] - 1:where[1]])):
                    found.append((source['id'], place, '링크나 코드 가운데에서 잘렸습니다'))
    for entry in registry.get('cited', []):
        keys = [fold_key(key) for key in entry['keys']]
        for use in entry['uses']:
            for row in use['evidence']:
                lines = range(row['line'], row.get('lineEnd', row['line']) + 1)
                if not row.get('historical') and not any((row['file'], line) in written[use['plugin']].get(key, ()) for key in keys for line in lines):
                    found.append((entry['keys'][0], f"{row['file']}:{row['line']}", '이 줄에 그 주소가 없습니다'))
    for plugin, files in pinned.items():
        found += [(row['key'], f"{plugin} {row['file']}:{row['line']}", '카드도, cited 행도, 뺀 까닭도 없습니다' if row['reason'] == 'unregistered' else '카드에 이 저장소의 쓰임이 없습니다')
                  for row in unregistered(registry, plugin, files)]
    return found
