"""Whether the registry serves a reader, beyond being well formed.

catalog_rules.py asks if the app can show a record. These rules ask if the record is worth
showing: every card explained in plain Korean, publisher facts that agree with each other,
one card per source, and quotations that stand in the cited document.
"""
import re

from addresses import mentions, unregistered
from catalog_rules import COMMIT
from quotes import cut_inside, normalize, unmarked_cut
from reference_identity import canonical_key, fold_key, index_of, name_key
from spans import locate

# Words that readers of earlier versions did not understand, and signs that Markdown would swallow.
UNCLEAR = re.compile('영수증|위생|엣지|티어|거버넌스|하네스|클린룸|저희|우리 |[~`]|TODO|예시 글')
PRIVATE = re.compile(r'\b[A-Za-z]:[\\/](?!/)|/(?:Users|home)/|[\w.+-]+@[\w-]+\.[a-z]{2,}', re.I)
KOREAN = re.compile('[가-힣]')
SUMMARY, PURPOSE = range(15, 91), range(20, 181)


def _sentence(text, where, sizes):
    if not text or not text.strip():
        yield where, 'is empty'
        return
    if not KOREAN.search(text):
        yield where, 'is not Korean'
    if len(text) not in sizes:
        yield where, f'has {len(text)} characters, not {sizes[0]} to {sizes[-1]}'
    unclear = UNCLEAR.search(text)
    if unclear:
        yield where, f'uses {unclear[0].strip()!r}'
    if text != normalize(text):
        yield where, 'has stray spaces'


def _texts(source):
    yield from _sentence(source.get('summary'), 'summary', SUMMARY)
    if (source.get('summary') or '').endswith(('.', '다', '요')):
        yield 'summary', 'is a sentence, not a phrase'
    for use in source['uses']:
        where = f"purpose of {use['plugin']}"
        yield from _sentence(use.get('purpose'), where, PURPOSE)
        for name in ('purpose', 'caution'):
            if use.get(name) and not use[name].endswith('니다.'):
                yield where.replace('purpose', name), 'does not end in 니다.'
        if 'status' not in use:
            yield where, 'has no status'


def _facts(source):
    title, year, keys = source['title'], source.get('year'), source['keys']
    if title != normalize(title) or re.search(r'<[a-z/]|\\[a-z]+\{|\$[^$]+\$|\*\*|(?:…|\.\.\.)$', title):
        yield 'title', 'holds markup or is cut off'
    if (year is None) != ('yearBasis' not in source):
        yield 'year', 'needs a yearBasis, and a yearBasis needs a year'
    first = re.match(r'arxiv:(\d\d)\d\d\.', source['id'])
    if first and year != 2000 + int(first[1]):
        yield 'year', 'differs from the arXiv number, which counts from the first version'
    kinds = {'arxiv': {'paper'}, 'github': {'project', 'format'}}.get(source['id'].split(':')[0])
    if any(key.startswith('doi:10.17487/rfc') for key in keys):
        kinds = {'format'}
    if kinds and source['kind'] not in kinds:
        yield 'kind', f"should be {' or '.join(sorted(kinds))}"
    names = [name_key(name) for name in [title, *source['aliases']]]
    if len(names) != len(set(names)):
        yield 'aliases', 'repeat the title or each other'
    for name in source['aliases']:
        found = canonical_key(name)
        if found and not found['key'].startswith('name:'):
            yield 'aliases', f"{name} is an address or a number, which belongs in keys as {found['key']}"


def _identity(source, index):
    """The id and the address are among the keys, and every key is in its usual form and leads here."""
    keys = {fold_key(key) for key in source['keys']}
    for text in filter(None, [source['id'], source.get('url')]):
        found = canonical_key(text)
        if found and not found['key'].startswith('name:') and fold_key(found['key']) not in keys:
            yield 'keys', f"{found['key']} is missing"
    for key in source['keys']:
        found = canonical_key(key)
        if not key.startswith('name:') and (not found or found['key'] != key):
            yield 'keys', f"{key} should be written {found and found['key']}"
        elif not key.startswith('name:') and index.strong.get(fold_key(key)) is not source:
            yield 'keys', f'{key} leads to another card'


def record_problems(registry):
    """[(record, field, problem)] for everything that can be judged without the documents."""
    index, found, seen = index_of(registry), [], {}
    pairs = {(source['id'], other) for source in registry['sources'] for other in source.get('related', [])}
    for source in registry['sources']:
        rules = [_facts(source), _identity(source, index)]
        if source['kind'] != 'research-name':
            rules.append(_texts(source))
        found += [(source['id'], *problem) for rule in rules for problem in rule]
        found += [(source['id'], 'related', f'{other} does not point back') for one, other in sorted(pairs) if one == source['id'] and (other, one) not in pairs]
        for use in source['uses']:
            places = [row['url'] for row in use['evidence']]
            if len(places) != len(set(places)):
                found.append((source['id'], f"evidence of {use['plugin']}", 'quotes one line twice'))
        for name in (source['title'], source.get('summary'), *source['aliases'], *(use.get('purpose') for use in source['uses'])):
            if name and PRIVATE.search(name):
                found.append((source['id'], 'text', 'holds a local path or a mail address'))
        same = seen.setdefault(name_key(source['title']), source)
        if same is not source and not {same['id'], source['id']} <= {name for pair in pairs for name in pair}:
            found.append((source['id'], 'title', f"is also the title of {same['id']}"))
    for row in registry.get('cited', []):
        found += [(row['keys'][0], 'keys', f'{key} is not in its usual form') for key in row['keys'] if (canonical_key(key) or {}).get('key') != key]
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
                    found.append((source['id'], place, f'the quotation stands at {where}' if where else 'the quotation is not in the document'))
                elif where[0] == where[1] and unmarked_cut(row['excerpt'], lines[where[0] - 1]):
                    found.append((source['id'], place, 'the quotation is cut without …'))
                elif cut_inside(row['excerpt'], ' '.join(lines[where[0] - 1:where[1]])):
                    found.append((source['id'], place, 'the quotation is cut inside a link or a code span'))
    for entry in registry.get('cited', []):
        keys = [fold_key(key) for key in entry['keys']]
        for use in entry['uses']:
            for row in use['evidence']:
                if not row.get('historical') and not any((row['file'], row['line']) in written[use['plugin']].get(key, ()) for key in keys):
                    found.append((entry['keys'][0], f"{row['file']}:{row['line']}", 'the address is not on this line'))
    for plugin, files in pinned.items():
        found += [(row['key'], f"{plugin} {row['file']}:{row['line']}", 'has no card, no cited row and no exclusion' if row['reason'] == 'unregistered' else 'has a card without a use by this repository')
                  for row in unregistered(registry, plugin, files)]
    return found
