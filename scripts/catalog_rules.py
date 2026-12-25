"""What a well-formed catalogue looks like.

src/core/validation.mjs holds the browser to the same rules. tests/fixtures/catalog-breaks.json
breaks one valid catalogue in many ways, and both languages must refuse every one of them.
Whether the words in a catalogue are good is a separate question: see content_rules.py.
"""
import re

from reference_identity import OWNER, PLUGINS, canonical_key, read_table, repository

WORDS = read_table('words.mjs')
KINDS = {*WORDS['kinds'], 'research-name'}
ROLES = {'reference', 'background', 'unresolved'}
STATUSES, YEAR_BASES, REASONS = (set(WORDS[name]) for name in ('statuses', 'years', 'reasons'))
VERSION = re.compile(r'v([0-9]+)\.([0-9]+)\.([0-9]+)')
COMMIT = re.compile('[0-9a-f]{40}')


class CatalogError(ValueError):
    """The message starts with where in the catalogue the problem is."""


def _need(fine, where, problem):
    if not fine:
        raise CatalogError(f'{where}: {problem}')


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


def _historical_pins(catalog):
    snapshots, history = catalog.get('snapshots', {}), catalog.get('historicalSnapshots', {})
    _need(isinstance(snapshots, dict) and isinstance(history, dict), 'snapshots', 'must be objects')
    for plugin, row in snapshots.items():
        _need(isinstance(row, dict) and version_of(row.get('version')), f'snapshots.{plugin}', 'needs a version')
    pins = {}
    for plugin, entries in history.items():
        _need(plugin in PLUGINS and isinstance(entries, list), f'historicalSnapshots.{plugin}', 'unknown repository')
        current = snapshots.get(plugin)
        for entry in entries:
            where = f'historicalSnapshots.{plugin}'
            _need(isinstance(entry, dict) and isinstance(current, dict), where, 'needs a current snapshot beside it')
            commit, version = entry.get('commit'), entry.get('version')
            _need(isinstance(commit, str) and COMMIT.fullmatch(commit) and version_of(version), where, 'needs a commit and a version')
            _need(version_of(current.get('version')) and version_of(version) < version_of(current['version'])
                  and commit != current.get('commit') and (plugin, version) not in pins, where, 'must be older than the current snapshot')
            _need(str(entry.get('url', '')).lower() == f'https://github.com/{OWNER}/{repository(plugin)}/tree/{commit}'.lower(), where, 'wrong address')
            pins[plugin, version] = commit
    return pins


def _evidence(row, plugin, where, catalog, pins, quoted):
    _need(isinstance(row, dict) and _is_text(row.get('file')), where, 'needs a file')
    file = row['file']
    _need(not re.search(r'[\\:]|^/', file) and not {'.', '..'} & set(file.split('/')), where, 'unsafe file')
    _need(_is_count(row.get('line')), where, 'needs a line number')
    _need('lineEnd' not in row or _is_count(row['lineEnd']) and row['lineEnd'] > row['line'], where, 'lineEnd must follow line')
    _need(not quoted or _is_text(row.get('excerpt')), where, 'needs a quotation')
    before, after = f'https://github.com/{OWNER}/{repository(plugin)}/blob/', f"/{file}#L{row['line']}"
    url = row.get('url')
    _need(isinstance(url, str) and url[:len(before)].lower() == before.lower() and url.endswith(after), where, 'address does not match file and line')
    commit = url[len(before):-len(after)]
    _need(COMMIT.fullmatch(commit), where, 'address must pin a commit')
    current = catalog.get('snapshots', {}).get(plugin)
    if 'historical' in row:
        _need(row['historical'] is True and current and current.get('commit') != commit
              and pins.get((plugin, row.get('version'))) == commit, where, 'unknown historical snapshot')
    else:
        _need(not current or current.get('commit') == commit, where, 'differs from the current snapshot')


def _uses(row, where, catalog, pins, quoted=True):
    _need(isinstance(row.get('uses'), list) and row['uses'], where, 'needs a use')
    seen = set()
    for use in row['uses']:
        _need(isinstance(use, dict) and _one_of(use.get('plugin'), PLUGINS) and use['plugin'] not in seen, where, 'unknown or repeated repository')
        seen.add(use['plugin'])
        if quoted:
            _need(_one_of(use.get('role'), ROLES) and ('status' not in use or _one_of(use['status'], STATUSES)), where, 'unknown role or status')
            _need(all(_is_text(use[field]) for field in ('purpose', 'caution') if field in use), where, 'empty purpose or caution')
        # The light index the app draws lists from carries the number of quotations instead of the quotations.
        if quoted and 'evidence' not in use and _is_count(use.get('count')):
            continue
        _need(isinstance(use.get('evidence'), list) and use['evidence'], where, 'needs evidence')
        for line in use['evidence']:
            _evidence(line, use['plugin'], f"{where} {use['plugin']}", catalog, pins, quoted)


def _source(source, where, topics, strong):
    _need(_one_of(source.get('kind'), KINDS) and _is_text(source.get('title')), where, 'unknown kind or empty title')
    year = source.get('year')
    _need(year is None or type(year) is int and 1000 <= year <= 3000, where, 'impossible year')
    _need('yearBasis' not in source or year is not None and _one_of(source['yearBasis'], YEAR_BASES), where, 'unknown yearBasis')
    _need(_are_texts(source.get('tags')) and _are_texts(source.get('aliases')), where, 'tags and aliases must be lists of words')
    _need(not topics or 1 <= len(source['tags']) == len(set(source['tags'])) <= 3 and topics.issuperset(source['tags']), where, 'needs one to three known topics')
    _need(all(_is_text(source[field]) for field in ('summary', 'firstAuthor') if field in source), where, 'empty summary or author')
    _need('authorCount' not in source or _is_count(source['authorCount']), where, 'impossible number of authors')
    url = source.get('url')
    if url is not None:
        found = canonical_key(url) if isinstance(url, str) and re.match('https?://', url, re.I) else None
        _need(found and found['canonicalUrl'], where, 'unusable address')
    _need(_are_texts(source.get('keys')) and source['keys'], where, 'needs a key')
    for key in source['keys']:
        if not key.startswith('name:'):
            _need(key not in strong, where, f'{key} already belongs to {strong.get(key)}')
            strong[key] = source['id']


def validate_catalog(catalog):
    """Return the catalogue, or raise CatalogError at the first thing the app could not show."""
    _need(isinstance(catalog, dict) and type(catalog.get('schemaVersion')) is int and catalog['schemaVersion'] == 1, 'catalog', 'schemaVersion must be 1')
    _need(isinstance(catalog.get('sources'), list), 'catalog', 'sources must be a list')
    pins = _historical_pins(catalog)
    listed = catalog.get('topics', [])
    _need(isinstance(listed, list) and all(isinstance(row, dict) and _is_text(row.get('name')) and _is_text(row.get('text')) for row in listed), 'topics', 'need a name and a text')
    topics = {row['name'] for row in listed}
    _need(len(topics) == len(listed), 'topics', 'repeated name')
    renamed = catalog.get('tagAliases', {})
    _need(isinstance(renamed, dict) and all(_one_of(name, topics) for name in renamed.values()), 'tagAliases', 'must lead to a topic')
    ids, strong = set(), {}
    for at, source in enumerate(catalog['sources']):
        _need(isinstance(source, dict) and _is_text(source.get('id')) and source['id'] not in ids, f'sources[{at}]', 'missing or repeated id')
        ids.add(source['id'])
        _source(source, source['id'], topics, strong)
        _uses(source, source['id'], catalog, pins)
    for source in catalog['sources']:
        related = source.get('related', [])
        _need(_are_texts(related) and ids.issuperset(related) and source['id'] not in related, source['id'], 'related must name other cards')
    rows = catalog.get('cited', [])
    _need(isinstance(rows, list), 'cited', 'must be a list')
    for row in rows:
        _need(isinstance(row, dict) and _are_texts(row.get('keys')) and row['keys'] and _is_text(row.get('title')), 'cited', 'needs keys and a title')
        where = f"cited {row['keys'][0]}"
        _need(_one_of(row.get('reason'), REASONS) and (row.get('see') is None or _one_of(row['see'], ids)), where, 'unknown reason or card')
        for key in row['keys']:
            _need(key not in strong, where, f'{key} already belongs to {strong.get(key)}')
            strong[key] = where
        _uses(row, where, catalog, pins, quoted=False)
    return catalog
