"""What the publisher of a source says about it: title, year, authors and sometimes a better address.

Citations often shorten or misquote a title, so a card takes these facts from arXiv, Crossref,
DataCite, the RFC editor, the W3C or GitHub, and only then from the page itself.
"""
from collections import Counter
from http.client import HTTPException
import html
import json
import os
import re
import ssl
import time
from urllib.error import URLError
from urllib.parse import quote, urljoin, urlsplit

from check_links import GONE, REFUSALS, PublicHTTPS, destination, pause_of
from reference_identity import canonical_key, fold_key, name_key

LIMIT, SECONDS, REDIRECTS = 4 << 20, 40, 5
# What a host that refuses, stumbles or answers something else can raise.
TROUBLE = (OSError, HTTPException, ValueError, KeyError, IndexError, TypeError)
MARKUP = [
    (r'\\(?:textsc|textbf|textit|emph|texttt|text|mathrm|mathcal|mathbb|mathsf|bf|it|tt|sc)\s*\{([^{}]*)\}', r'\1'),
    (r'\$\^?\{?\\?(?:circ|deg)\}?\$', '°'), (r'\\alpha', 'α'), (r'\\beta', 'β'), (r'\\tau', 'τ'), (r'\\(?:var)?epsilon', 'ε'),
    (r'\\lambda', 'λ'), (r'\\sigma', 'σ'), (r'\\(?:to|rightarrow)\b', '→'), (r'\\times', '×'), (r'\\ell', 'ℓ'),
    (r'\\([%&_$#])', r'\1'), (r"``|''", '"'), (r'\$([^$]*)\$', r'\1'), (r'\{([^{}]*)\}', r'\1'),
]


def fetch(url, accept='*/*'):
    """GET one public page. An address in a document, or a redirect, must not lead into the local network."""
    for _ in range(REDIRECTS + 1):
        host, target = destination(url)
        headers = {'User-Agent': 'ReferenceAtlas/3 (+https://github.com/Technoetic/reference-atlas)', 'Accept': accept}
        if host == 'api.github.com' and os.environ.get('GH_TOKEN'):
            headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
        connection = PublicHTTPS(host, timeout=SECONDS, context=ssl.create_default_context())
        try:
            connection.request('GET', target, headers=headers)
            with connection.getresponse() as response:
                if response.status == 200:
                    return response.read(LIMIT).decode('utf-8', 'replace')
                if response.status not in (301, 302, 303, 307, 308) or not response.getheader('Location'):
                    raise Refused(url, response.status)
                url = urljoin(url, response.getheader('Location'))
        finally:
            connection.close()
    raise URLError(f'more than {REDIRECTS} redirects')


class Refused(OSError):
    """A page that answered with something else than its text."""

    def __init__(self, url, code):
        super().__init__(f'HTTP {code}: {url}')
        self.code = code


class Asker:
    """fetch() for many questions in a row: a pause for every host, each page once, and no more questions
    for a host that refused several times in a row. `unanswered` counts what nobody answered."""

    def __init__(self, get=fetch, clock=time):
        self._get, self._clock = get, clock
        self._pages, self._earliest, self._refused, self.unanswered = {}, {}, Counter(), Counter()

    def _once(self, host, url, accept):
        self._clock.sleep(max(0, self._earliest.get(host, 0) - self._clock.monotonic()))
        try:
            page = self._get(url, accept)
        except TROUBLE as error:
            code = getattr(error, 'code', None)
            self._refused[host] = 0 if code in GONE else self._refused[host] + 1
            if code != 429 or self._refused[host] >= REFUSALS:
                raise
        else:
            self._refused[host] = 0
            return page
        finally:
            self._earliest[host] = self._clock.monotonic() + pause_of(host) * (1 + 9 * self._refused[host])

    def __call__(self, url, accept='*/*'):
        host = urlsplit(url).hostname
        while url not in self._pages:
            try:
                if self._refused[host] >= REFUSALS:
                    raise URLError(f'{host} refused {REFUSALS} times in a row')
                page = self._once(host, url, accept)
            except TROUBLE as error:
                if getattr(error, 'code', None) not in GONE:
                    self.unanswered[host] += 1
                raise
            if page is not None:
                self._pages[url] = page
        return self._pages[url]


def clean(text):
    """A title as a reader would write it: no HTML, no TeX commands, one line."""
    text = html.unescape(re.sub(r'<[^<>]+>', '', text or ''))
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


def _cve(number, get):
    """The title of the official record. A few records have none, and the page of the number shows only the name of the site."""
    record = json.loads(get(f'https://cveawg.mitre.org/api/cve/{number}'))
    title = record['containers']['cna'].get('title')
    return title and _facts('article', f'{number} — {title}', record['cveMetadata']['datePublished'][:4], 'published')


def _elements(text, name):
    """(start, inner text, end) of each element. A pattern for a whole element would read a page without
    closing tags to its end once for every opening tag."""
    opening, closing, at = re.compile(rf'<{name}\b', re.I), re.compile(f'</{name}>', re.I), 0
    while (start := opening.search(text, at)) and (head := text.find('>', start.end())) >= 0 and (end := closing.search(text, head)):
        yield start.start(), text[head + 1:end.start()], end.end()
        at = end.end()


def _page(url, get):
    page, parts, at = get(re.sub('^http:', 'https:', url), 'text/html'), [], 0
    # A drawing inside the page has a title of its own.
    for start, _, end in _elements(page, 'svg'):
        parts.append(page[at:start])
        at = end
    text = ''.join([*parts, page[at:]])
    title = next((inner for _, inner, _ in _elements(text, 'title')), '')
    date = re.search(r'(?:datePublished"\s*:\s*"|article:published_time"\s+content=")(\d{4})', text)
    return _facts('article', title, date and date[1], 'published')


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
    elif scheme in ('arxiv', 'github', 'cve'):
        askers = [lambda: {'arxiv': _arxiv, 'github': _github, 'cve': _cve}[scheme](value, get)]
    else:
        askers = ([lambda: _w3c(w3c[1].lower(), get)] if w3c else []) + [lambda: _page(found['canonicalUrl'], get)]
    for ask in askers:
        try:
            facts = ask()
        except TROUBLE:
            continue
        if facts and facts['title']:
            return facts
    return None


# --- one paper, two official numbers --------------------------------------------

def _journal(number, get):
    """(title of the record, the DOI that the authors wrote into their arXiv record)"""
    page = get(f'https://arxiv.org/abs/{number}', 'text/html')
    return _arxiv(number, get)['title'], re.findall('<meta name="citation_doi" content="([^"]+)"', page)


def _semantic_scholar(name, get):
    row = json.loads(get(f'https://api.semanticscholar.org/graph/v1/paper/{quote(name, safe=":/")}?fields=title,externalIds'))
    return clean(row['title']), [f'{scheme}:{row["externalIds"][name]}' for scheme, name in (('arxiv', 'ArXiv'), ('doi', 'DOI')) if row['externalIds'].get(name)]


def _openalex(doi, get):
    """Only the arXiv numbers: OpenAlex joins wrong records now and then."""
    row = json.loads(get(f'https://api.openalex.org/works/doi:{quote(doi, safe="/")}?select=title,locations'))
    return clean(row['title']), re.findall(r'https?://arxiv\.org/abs/[\w./-]+', ' '.join(place.get('landing_page_url') or '' for place in row['locations']))


def twins(keys, get=fetch):
    """[(number, title)]: the DOI of a paper that is known by its arXiv number, or the other way round.

    The title tells the caller whether it is the same paper. It is what the publisher of that number says or,
    while the publisher does not answer, what the record says that names the number.
    """
    schemes, found = {key.partition(':')[0] for key in keys}, {}
    for key in keys:
        scheme, _, number = key.partition(':')
        askers = []
        if scheme == 'arxiv' and 'doi' not in schemes:
            askers = [lambda: _journal(number, get), lambda: _semantic_scholar(f'ARXIV:{number}', get)]
        elif scheme == 'doi' and 'arxiv' not in schemes:
            askers = [lambda: _semantic_scholar(f'DOI:{number}', get), lambda: _openalex(number, get)]
        for ask in askers:
            try:
                title, numbers = ask()
            except TROUBLE:
                continue
            for known in filter(None, map(canonical_key, numbers)):
                found.setdefault(known['key'], title)
    own = set(map(fold_key, keys))
    return [(key, (official(key, get) or {'title': title})['title']) for key, title in found.items() if fold_key(key) not in own]


def same_title(one, other):
    """Equal once case and punctuation are dropped."""
    return name_key(one) == name_key(other)


# --- what a card says and what its publisher says -------------------------------

def _names_page(source, title):
    """A page adds the name of its site and a card the number of a standard, and a card may hold the title as another name."""
    ours, theirs = (set(name_key(text).split()) for text in (source['title'], title))
    return ours <= theirs or theirs <= ours or any(same_title(name, title) for name in source['aliases'])


def differences(source, get=fetch):
    """[(field, the card's value, the publisher's value)], or None when nobody answers."""
    # A page or a paper may name its repository too, and the title and the year are not there.
    kinds = ('arxiv:', 'doi:', 'github:') if source['kind'] == 'project' else ('arxiv:', 'doi:')
    numbers = [key for key in [source['id'], *source['keys']] if key.startswith(kinds)]
    facts = official(numbers[0] if numbers else source['url'], get)
    if not facts:
        return None
    rows, page = [], facts['kind'] == 'article'
    if not (_names_page(source, facts['title']) if page or source['kind'] in ('article', 'format') else same_title(source['title'], facts['title'])):
        rows.append(('title', source['title'], facts['title']))
    if facts['year'] and facts['yearBasis'] == source.get('yearBasis', '' if page else facts['yearBasis']) and facts['year'] != source.get('year'):
        rows.append(('year', source.get('year'), facts['year']))
    if facts.get('firstAuthor') and not same_title(facts['firstAuthor'], source.get('firstAuthor') or ''):
        rows.append(('firstAuthor', source.get('firstAuthor'), facts['firstAuthor']))
    if facts.get('authorCount', source.get('authorCount')) != source.get('authorCount'):
        rows.append(('authorCount', source.get('authorCount'), facts['authorCount']))
    if 'url' in facts and fold_key(canonical_key(facts['url'])['key']) != fold_key(canonical_key(source['url'])['key']):
        rows.append(('url', source['url'], facts['url']))
    if source['kind'] == 'paper':
        rows += [('keys', None, key if same_title(title, source['title']) else f'{key} (제목이 다름: {title})') for key, title in twins(source['keys'], get)]
    return rows
