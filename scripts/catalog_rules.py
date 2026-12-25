"""What a well-formed catalogue looks like.

src/core/validation.mjs holds the browser to the same rules. tests/fixtures/catalog-breaks.json
breaks one valid catalogue in many ways, and both languages must refuse every one of them.
Whether the words in a catalogue are good is a separate question: see content_rules.py.
"""
import json
import re

from reference_identity import OWNER, PLUGINS, canonical_key, read_table, repository

WORDS = read_table('words.mjs')
KINDS = {*WORDS['kinds'], 'research-name'}
ROLES = {'reference', 'background', 'unresolved'}
STATUSES, YEAR_BASES, REASONS = (set(WORDS[name]) for name in ('statuses', 'years', 'reasons'))
VERSION = re.compile(r'v([0-9]+)\.([0-9]+)\.([0-9]+)')
COMMIT = re.compile('[0-9a-f]{40}')
EMPTY = '비어 있습니다'


class CatalogError(ValueError):
    """The message starts with where in the catalogue the problem is. `problems` lists all that were found."""
    problems = ()


def shown(value, length=80):
    """A wrong value as it stands in the file, cut when it is long."""
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= length else text[:length] + '…'


def _is_text(value):
    return isinstance(value, str) and bool(value.strip())


def _are_texts(value):
    return isinstance(value, list) and all(map(_is_text, value))


def _is_count(value):
    return type(value) is int and value > 0


def _one_of(value, names):
    return isinstance(value, str) and value in names


def version_of(text):
    """(1, 2, 3) for 'v1.2.3', or None."""
    match = VERSION.fullmatch(text) if isinstance(text, str) else None
    return tuple(map(int, match.groups())) if match else None


def _pin_problem(entry, plugin, current, pins):
    """What is wrong with one older release, or None."""
    if not isinstance(entry, dict) or not isinstance(current, dict):
        return '지금 판의 기록이 함께 있어야 합니다'
    commit, version = entry.get('commit'), entry.get('version')
    if not (isinstance(commit, str) and COMMIT.fullmatch(commit) and version_of(version)):
        return '커밋과 판 번호가 있어야 합니다'
    if not (version_of(current.get('version')) and version_of(version) < version_of(current['version'])
            and commit != current.get('commit') and (plugin, version) not in pins):
        return f'지금 판보다 옛 판이어야 하고 한 번만 적습니다: {version}'
    if str(entry.get('url', '')).lower() != f'https://github.com/{OWNER}/{repository(plugin)}/tree/{commit}'.lower():
        return f"주소가 커밋과 맞지 않습니다: {shown(entry.get('url'))}"
    return None


def _snapshots(catalog, pins):
    """Problems of the pinned releases. Fills `pins` with {(repository, old version): commit}."""
    snapshots, history = catalog.get('snapshots', {}), catalog.get('historicalSnapshots', {})
    if not isinstance(snapshots, dict) or not isinstance(history, dict):
        yield 'snapshots', '저장소별 묶음이어야 합니다'
        return
    for plugin, row in snapshots.items():
        if not isinstance(row, dict) or not version_of(row.get('version')):
            yield f'snapshots.{plugin}', '판 번호가 있어야 합니다'
    for plugin, entries in history.items():
        if plugin not in PLUGINS or not isinstance(entries, list):
            yield f'historicalSnapshots.{plugin}', '모르는 저장소입니다'
            continue
        for entry in entries:
            problem = _pin_problem(entry, plugin, snapshots.get(plugin), pins)
            if problem:
                yield f'historicalSnapshots.{plugin}', problem
            else:
                pins[plugin, entry['version']] = entry['commit']


def _place_problem(row, plugin, catalog, pins, quoted):
    """What is wrong with one quotation or one place, or None."""
    if not isinstance(row, dict) or not _is_text(row.get('file')):
        return '파일 이름이 없습니다'
    file = row['file']
    if re.search(r'[\\:]|^/', file) or {'.', '..'} & set(file.split('/')):
        return f'쓸 수 없는 파일 이름입니다: {shown(file)}'
    if not _is_count(row.get('line')):
        return f"줄 번호가 아닙니다: {shown(row.get('line'))}"
    if 'lineEnd' in row and not (_is_count(row['lineEnd']) and row['lineEnd'] > row['line']):
        return f"lineEnd는 line보다 커야 합니다: {shown(row['lineEnd'])}"
    if quoted and not _is_text(row.get('excerpt')):
        return f"{file}:{row['line']}의 인용문이 비어 있습니다"
    before, after, url = f'https://github.com/{OWNER}/{repository(plugin)}/blob/', f"/{file}#L{row['line']}", row.get('url')
    if not (isinstance(url, str) and url[:len(before)].lower() == before.lower() and url.endswith(after)):
        return f'주소가 파일과 줄에 맞지 않습니다: {shown(url)}'
    commit = url[len(before):-len(after)]
    if not COMMIT.fullmatch(commit):
        return f'주소에 커밋이 고정되어 있지 않습니다: {shown(url)}'
    current = catalog.get('snapshots', {}).get(plugin)
    if 'historical' in row:
        if not (row['historical'] is True and current and current.get('commit') != commit and _is_text(row.get('version'))
                and pins.get((plugin, row['version'])) == commit):
            return f'기록에 없는 지난 판입니다: {shown(url)}'
    elif current and current.get('commit') != commit:
        return f'지금 판의 커밋이 아닙니다: {shown(url)}'
    return None


def _uses(row, catalog, pins, quoted=True):
    """(field, problem) for the uses of a record, or of a cited row, which has no quotations."""
    if not isinstance(row.get('uses'), list) or not row['uses']:
        yield 'uses', '쓴 저장소가 하나는 있어야 합니다'
        return
    seen = set()
    for use in row['uses']:
        if not (isinstance(use, dict) and _one_of(use.get('plugin'), PLUGINS)) or use['plugin'] in seen:
            yield 'uses', f"모르거나 되풀이된 저장소입니다: {shown(use.get('plugin') if isinstance(use, dict) else use)}"
            continue
        seen.add(use['plugin'])
        where = f"uses[{use['plugin']}]"
        if quoted:
            for field, names in (('role', ROLES), ('status', STATUSES)):
                if not _one_of(use.get(field), names) and (field == 'role' or field in use):
                    yield f'{where}.{field}', EMPTY if use.get(field) == '' else f'쓸 수 없는 값입니다: {shown(use.get(field))}'
            for field in ('purpose', 'caution'):
                if field in use and not _is_text(use[field]):
                    yield f'{where}.{field}', EMPTY
        # The light index the app draws lists from carries the number of quotations instead of the quotations.
        if quoted and 'evidence' not in use and _is_count(use.get('count')):
            continue
        if not isinstance(use.get('evidence'), list) or not use['evidence']:
            yield f'{where}.evidence', '인용한 곳이 하나는 있어야 합니다'
            continue
        for place in use['evidence']:
            problem = _place_problem(place, use['plugin'], catalog, pins, quoted)
            if problem:
                yield f'{where}.evidence', problem


def _keys(row, owner, strong):
    if not _are_texts(row.get('keys')) or not row['keys']:
        yield 'keys', '식별자가 하나는 있어야 합니다'
        return
    for key in row['keys']:
        if owner.startswith('cited ') or not key.startswith('name:'):
            if key in strong:
                yield 'keys', f'이미 {strong[key]}에 있는 식별자입니다: {key}'
            strong.setdefault(key, owner)


def _tags(source, topics):
    tags = source.get('tags')
    if not _are_texts(tags):
        yield 'tags', f'주제 이름의 목록이어야 합니다: {shown(tags)}'
    elif topics:
        for tag in tags:
            if tag not in topics:
                yield 'tags', f'없는 주제입니다: {tag}'
        if not 1 <= len(tags) == len(set(tags)) <= 3:
            yield 'tags', f'서로 다른 주제를 1~3개 적습니다: {shown(tags)}'


def _source(source, topics):
    """(field, problem) for one record, without its keys and uses."""
    title, year, url = source.get('title'), source.get('year'), source.get('url')
    if not _one_of(source.get('kind'), KINDS):
        yield 'kind', f"쓸 수 없는 값입니다: {shown(source.get('kind'))}"
    if not _is_text(title):
        yield 'title', EMPTY
    if year is not None and not (type(year) is int and 1000 <= year <= 3000):
        yield 'year', f'연도가 아닙니다: {shown(year)}'
    if 'yearBasis' in source and (year is None or not _one_of(source['yearBasis'], YEAR_BASES)):
        yield 'yearBasis', f"연도와 함께 {', '.join(sorted(YEAR_BASES))} 가운데 하나를 적습니다: {shown(source['yearBasis'])}"
    yield from _tags(source, topics)
    if not _are_texts(source.get('aliases')):
        yield 'aliases', f"이름의 목록이어야 합니다: {shown(source.get('aliases'))}"
    for field in ('summary', 'firstAuthor'):
        if field in source and not _is_text(source[field]):
            yield field, EMPTY
    if 'authorCount' in source and not _is_count(source['authorCount']):
        yield 'authorCount', f"저자 수가 아닙니다: {shown(source['authorCount'])}"
    if url is not None:
        found = canonical_key(url) if isinstance(url, str) and re.match('https?://', url, re.I) else None
        if not found or not found['canonicalUrl']:
            yield 'url', f'쓸 수 없는 주소입니다: {shown(url)}'


def catalog_problems(catalog):
    """[(record, field, problem)] for everything the app could not show."""
    if not isinstance(catalog, dict) or type(catalog.get('schemaVersion')) is not int or catalog['schemaVersion'] != 1:
        return [('catalog', 'schemaVersion', '1이어야 합니다')]
    if not isinstance(catalog.get('sources'), list) or not isinstance(catalog.get('cited', []), list):
        return [('catalog', 'sources', 'sources와 cited는 목록이어야 합니다')]
    pins, strong, ids = {}, {}, set()
    found = [('catalog', *row) for row in _snapshots(catalog, pins)]
    if found:
        return found  # Every address is judged by the pinned releases.
    listed, renamed = catalog.get('topics', []), catalog.get('tagAliases', {})
    if not isinstance(listed, list) or not all(isinstance(row, dict) and _is_text(row.get('name')) and _is_text(row.get('text')) for row in listed):
        return [('catalog', 'topics', '주제마다 name과 text가 있어야 합니다')]
    topics = {row['name'] for row in listed}
    if len(topics) != len(listed):
        found.append(('catalog', 'topics', '이름이 겹칩니다'))
    if not isinstance(renamed, dict) or not all(_one_of(name, topics) for name in renamed.values()):
        found.append(('catalog', 'tagAliases', '있는 주제로 이어져야 합니다'))
    known = {source.get('id') for source in catalog['sources'] if isinstance(source, dict) and _is_text(source.get('id'))}
    for at, source in enumerate(catalog['sources']):
        if not isinstance(source, dict) or not _is_text(source.get('id')) or source['id'] in ids:
            found.append((f'sources[{at}]', 'id', '없거나 되풀이됩니다'))
            continue
        key = source['id']
        ids.add(key)
        found += [(key, *row) for rows in (_source(source, topics), _keys(source, key, strong), _uses(source, catalog, pins)) for row in rows]
        related = source.get('related', [])
        if not _are_texts(related) or not known.issuperset(related) or key in related:
            found.append((key, 'related', f'다른 카드의 id만 적습니다: {shown(related)}'))
    for row in catalog.get('cited', []):
        if not isinstance(row, dict) or not _are_texts(row.get('keys')) or not row['keys'] or not _is_text(row.get('title')):
            found.append(('cited', 'keys', '식별자와 제목이 있어야 합니다'))
            continue
        where = f"cited {row['keys'][0]}"
        if not _one_of(row.get('reason'), REASONS):
            found.append((where, 'reason', f"쓸 수 없는 까닭입니다: {shown(row.get('reason'))}"))
        if row.get('see') is not None and not _one_of(row['see'], known):
            found.append((where, 'see', f"없는 카드입니다: {shown(row['see'])}"))
        found += [(where, *problem) for rows in (_keys(row, where, strong), _uses(row, catalog, pins, quoted=False)) for problem in rows]
    return found


def validate_catalog(catalog):
    """Return the catalogue, or raise CatalogError when the app could not show it."""
    problems = catalog_problems(catalog)
    if problems:
        error = CatalogError(': '.join(problems[0]))
        error.problems = problems
        raise error
    return catalog
