"""What the publisher of a source says about it: title, year, authors and sometimes a better address.

Citations often shorten or misquote a title, so a card takes these facts from arXiv, Crossref,
DataCite, the RFC editor, the W3C or GitHub, and only then from the page itself.
"""
import html
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen

from reference_identity import canonical_key

LIMIT = 4 << 20
MARKUP = [
    (r'\\(?:textsc|textbf|textit|emph|texttt|text|mathrm|mathcal|mathbb|mathsf|bf|it|tt|sc)\s*\{([^{}]*)\}', r'\1'),
    (r'\$\^?\{?\\?(?:circ|deg)\}?\$', '°'), (r'\\alpha', 'α'), (r'\\beta', 'β'), (r'\\tau', 'τ'), (r'\\(?:var)?epsilon', 'ε'),
    (r'\\lambda', 'λ'), (r'\\sigma', 'σ'), (r'\\(?:to|rightarrow)\b', '→'), (r'\\times', '×'), (r'\\ell', 'ℓ'),
    (r'\\([%&_$#])', r'\1'), (r"``|''", '"'), (r'\$([^$]*)\$', r'\1'), (r'\{([^{}]*)\}', r'\1'),
]


def fetch(url, accept='*/*'):
    headers = {'User-Agent': 'ReferenceAtlas/3 (+https://github.com/Technoetic/reference-atlas)', 'Accept': accept}
    if urlsplit(url).hostname == 'api.github.com' and os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return response.read(LIMIT).decode('utf-8', 'replace')


def clean(text):
    """A title as a reader would write it: no HTML, no TeX commands, one line."""
    text = html.unescape(re.sub(r'<[^>]+>', '', text or ''))
    for pattern, new in MARKUP:
        text = re.sub(pattern, new, text)
    return ' '.join(text.split()).rstrip('.')


def _facts(kind, title, year=None, basis=None, authors=()):
    names = [clean(name) for name in authors if name and name.strip()]
    facts = {'kind': kind, 'title': clean(title), 'year': int(year) if year else None}
    if year:
        facts['yearBasis'] = basis
    if names:
        facts.update(firstAuthor=names[0], authorCount=len(names))
    return facts


def _given_first(name):
    """"Lovelace, Ada" as a reader would say it."""
    return ' '.join(reversed(name.split(', ', 1)))


def _arxiv(number, get):
    page = get(f'https://arxiv.org/abs/{number}', 'text/html')
    title, date, authors = (re.findall(f'<meta name="citation_{name}" content="([^"]*)"', page) for name in ('title', 'date', 'author'))
    # The page writes "Family, Given" and dates the first version.
    return _facts('paper', title[0], date[0][:4], 'first-version', map(_given_first, authors))


def _crossref(doi, get):
    row = json.loads(get('https://api.crossref.org/works/' + quote(doi, safe='')))['message']
    title, more = clean((row.get('title') or [''])[0]), clean((row.get('subtitle') or [''])[0])
    if more and more.lower() not in title.lower():
        title += f': {more}'
    year = ((row.get('published') or {}).get('date-parts') or [[None]])[0][0]
    authors = [' '.join(filter(None, [who.get('given'), who.get('family') or who.get('name')])) for who in row.get('author') or []]
    return _facts('paper', title, year, 'published', authors)


def _datacite(doi, get):
    row = json.loads(get('https://api.datacite.org/dois/' + quote(doi, safe='')))['data']['attributes']
    kind = 'project' if (row.get('types') or {}).get('resourceTypeGeneral') == 'Software' else 'paper'
    authors = [who['name'] if who.get('nameType') == 'Organizational' else _given_first(who['name']) for who in row.get('creators') or []]
    return _facts(kind, row['titles'][0]['title'], row.get('publicationYear'), 'published', authors)


def _rfc(number, get):
    row = json.loads(get(f'https://www.rfc-editor.org/rfc/rfc{number}.json'))
    authors = [re.sub(r',\s*Ed\.?$', '', name) for name in row['authors']]
    facts = _facts('format', f"RFC {number}: {clean(row['title'])}", re.search(r'\d{4}', row['pub_date'])[0], 'published', authors)
    return {**facts, 'url': f'https://www.rfc-editor.org/info/rfc{number}'}


def _w3c(name, get):
    record = f'https://api.w3.org/specifications/{name}'
    return _facts('format', json.loads(get(record))['title'], json.loads(get(record + '/versions/latest'))['date'][:4], 'published')


def _github(name, get):
    row = json.loads(get(f'https://api.github.com/repos/{name}', 'application/vnd.github+json'))
    return {**_facts('project', row['full_name'], row['created_at'][:4], 'created'), 'url': row['html_url']}


def _page(url, get):
    text = get(url, 'text/html')
    title = re.search(r'<title[^>]*>(.*?)</title>', text, re.I | re.S)
    date = re.search(r'(?:datePublished"\s*:\s*"|article:published_time"\s+content=")(\d{4})', text)
    return _facts('article', title[1] if title else '', date and date[1], 'published')


def official(address, get=fetch):
    """The publisher's facts for one address or number, or None when nobody answers with a title."""
    found = canonical_key(address)
    if not found or found['key'].startswith('name:'):
        return None
    scheme, _, value = found['key'].partition(':')
    rfc = re.fullmatch(r'10\.17487/rfc(\d+)', value)
    w3c = re.fullmatch(r'https://(?:www\.)?w3\.org/tr/([\w-]+)', value, re.I)
    if rfc:
        askers = [lambda: _rfc(rfc[1], get)]
    elif scheme == 'doi':
        askers = [lambda: _crossref(value, get), lambda: _datacite(value, get)]
    elif scheme in ('arxiv', 'github'):
        askers = [lambda: {'arxiv': _arxiv, 'github': _github}[scheme](value, get)]
    else:
        askers = ([lambda: _w3c(w3c[1].lower(), get)] if w3c else []) + [lambda: _page(found['canonicalUrl'], get)]
    for ask in askers:
        try:
            facts = ask()
        except (HTTPError, URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError):
            continue
        if facts and facts['title']:
            return facts
    return None
