"""Make the published catalogue, data/catalog.json and data/catalog.csv, from data/registry.source.json.

The registry keeps every record. A record leaves the public cards when its original address
answers 404 or 410, or when only a name is known; it then appears as a `cited` row, so that a
lookup still says where the name or address was seen.
"""
import csv
import io
import json
from pathlib import Path
import re

from catalog_rules import CatalogError, validate_catalog

ROOT = Path(__file__).resolve().parents[1]
GONE = {'http-404', 'http-410'}
PUBLIC_KINDS = ('paper', 'project', 'article', 'format')
COLUMNS = ('id', 'kind', 'title', 'year_hint', 'source_url', 'plugins', 'roles', 'evidence_urls',
           'summary', 'topics', 'statuses', 'purposes', 'year_basis', 'first_author', 'authors')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def exclusions(gone):
    """{id: entry} for the records whose original address is gone, from what data/excluded-sources.json holds."""
    for entry in gone['sources']:
        if entry.get('reason') not in GONE or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(entry.get('checkedAt'))):
            raise CatalogError(f"{entry.get('id')}: 내린 까닭(http-404, http-410)과 날짜가 있어야 합니다")
    return {entry['id']: entry for entry in gone['sources']}


def _without_card(source, reason):
    """The `cited` row for a record that has no public card. A name keeps the number that others would ask for."""
    keys = [key for key in dict.fromkeys([source['id'], *source['keys']]) if reason == 'named' or not key.startswith('name:')]
    uses = [{'plugin': use['plugin'], 'evidence': [{name: value for name, value in row.items() if name != 'excerpt'} for row in use['evidence']]}
            for use in source['uses']]
    return {'keys': keys, 'title': source['title'], 'reason': reason, 'see': None, 'uses': uses}


def count(sources, plugin=None):
    """Cards per kind, cards used by more than one repository, and quotations (of one repository, if given)."""
    mine = [source for source in sources if plugin is None or any(use['plugin'] == plugin for use in source['uses'])]
    result = {kind: sum(source['kind'] == kind for source in mine) for kind in PUBLIC_KINDS}
    result['total'] = len(mine)
    result['shared'] = sum(len(source['uses']) > 1 for source in mine)
    result['citations'] = sum(len(use['evidence']) for source in mine for use in source['uses'] if plugin in (None, use['plugin']))
    return result


def publish(registry, gone):
    """The public catalogue of a registry. `gone` is what exclusions() returns."""
    validate_catalog(registry)
    records = {source['id']: source for source in registry['sources']}
    for key, entry in gone.items():
        if key not in records or (entry.get('url'), entry.get('title')) != (records[key]['url'], records[key]['title']):
            raise CatalogError(f'{key}: 내린 카드의 주소나 제목이 대장과 다릅니다(registry.py back으로 되돌려 고친 뒤 다시 내리십시오)')
    named = {key for key, source in records.items() if source['kind'] == 'research-name'}
    hidden = named | set(gone)
    sources = []
    for source in sorted(registry['sources'], key=lambda source: (source['kind'], source['title'].lower(), source['id'])):
        if source['id'] not in hidden:
            related = [key for key in source.get('related', []) if key not in hidden]
            sources.append({name: related if name == 'related' else value for name, value in source.items() if name != 'related' or related})
    cited = [{**row, 'see': None if row.get('see') in hidden else row.get('see')} for row in registry.get('cited', [])]
    cited += [_without_card(records[key], 'named' if key in named else 'gone') for key in sorted(hidden)]
    catalog = {name: value for name, value in registry.items() if name not in ('sources', 'cited')}
    catalog['counts'] = count(sources)
    catalog['countsByPlugin'] = {plugin: count(sources, plugin) for plugin in registry['snapshots']}
    return validate_catalog({**catalog, 'cited': cited, 'sources': sources})


def _cell(value):
    """Spreadsheets run a cell that starts like a formula; an apostrophe keeps it text."""
    text = '' if value is None else str(value)
    return "'" + text if re.match(r'[=+\-@\t\r]', text) else text


def to_csv(catalog):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(COLUMNS)
    for source in catalog['sources']:
        uses = source['uses']
        writer.writerow(map(_cell, (
            source['id'], source['kind'], source['title'], source.get('year'), source.get('url'),
            '; '.join(use['plugin'] for use in uses), '; '.join(use['role'] for use in uses),
            '; '.join(row['url'] for use in uses for row in use['evidence']),
            source.get('summary'), '; '.join(source['tags']), '; '.join(use.get('status', '') for use in uses),
            ' | '.join(f"{use['plugin']}: {use['purpose']}" for use in uses if use.get('purpose')),
            source.get('yearBasis'), source.get('firstAuthor'), source.get('authorCount'))))
    return stream.getvalue()


def build(root=ROOT):
    catalog = publish(read_json(root / 'data/registry.source.json'), exclusions(read_json(root / 'data/excluded-sources.json')))
    write_json(root / 'data/catalog.json', catalog)
    (root / 'data/catalog.csv').write_text(to_csv(catalog), encoding='utf-8-sig', newline='')
    return catalog


if __name__ == '__main__':
    built = build()
    print(json.dumps({'counts': built['counts'], 'cited': len(built['cited']), 'countsByPlugin': built['countsByPlugin']}, ensure_ascii=False))
