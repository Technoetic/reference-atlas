"""Turn the many ways people write down one source into one key, and look it up.

The rules live in src/core/identity-rules.mjs, which the web app reads too, and
every step below has its twin in src/core/identity.mjs and src/core/lookup.mjs.
tests/test_lookup.py holds both languages to the same answers. Nothing here
opens a network connection.
"""
import json
import math
from pathlib import Path
import re
import unicodedata
from urllib.parse import quote

CORE = Path(__file__).resolve().parents[1] / 'src/core'


def read_table(name):
    """Read a module whose default export is strict JSON."""
    text = (CORE / name).read_text(encoding='utf-8')
    return json.loads(text[text.index('export default') + len('export default'):].strip().rstrip(';'))


REPOSITORY_LIST = read_table('repositories.mjs')
OWNER = 'Technoetic'
PLUGINS = {row['id'] for row in REPOSITORY_LIST}
# Public GitHub repository name for each plugin id.
REPOSITORIES = {row['id']: row['slug'] for row in REPOSITORY_LIST}


def repository(plugin):
    return REPOSITORIES.get(plugin, plugin)


# What JavaScript means by \s; Python's own set differs in a few characters.
SPACE = '\t\n\x0b\f\r \u00a0\u1680' + ''.join(map(chr, range(0x2000, 0x200b))) + '\u2028\u2029\u202f\u205f\u3000\ufeff'
SPACES = re.compile(f'[{SPACE}]+')
ANY_CASE = re.ASCII | re.IGNORECASE


def _pattern(source):
    """Compile a pattern written for JavaScript, inside and outside of brackets."""
    out, inside, at = [], False, 0
    while at < len(source):
        pair = source[at:at + 2]
        if pair[0] == '\\':
            out.append({'\\s': SPACE if inside else f'[{SPACE}]', '\\S': f'[^{SPACE}]'}.get(pair, pair))
            at += 2
            continue
        inside = pair[0] != ']' and (inside or pair[0] == '[')
        out.append(pair[0])
        at += 1
    return re.compile(''.join(out), ANY_CASE | re.DOTALL)


_TABLE = read_table('identity-rules.mjs')
RULES = {name: [(_pattern(source), result) for source, result in _TABLE[name]] for name in ('unwrap', 'links', 'texts', 'keys', 'editions')}
DROPS = [(_pattern(source), result) for source, result in _TABLE['drops']]
TRACKING = _pattern('|'.join(_TABLE['tracking']))
URL_PARTS = re.compile(r'(https?)://([^/?#]*)([^?#]*)(?:\?([^#]*))?(?:#.*)?', ANY_CASE | re.DOTALL)
AUTHORITY = _pattern(r'[^\s:@\[\]/\\]+(?::\d{1,5})?')
BARE_HOST = _pattern(r'(?:[a-z0-9-]+\.)+[a-z]{2,24}(?::\d{1,5})?/\S*')
BARE_DOI = _pattern(r'(?:doi[: ] ?)?10\.\d{4,9}(?:/|%2f)')
NIST_STATUS = re.compile(r'final|draft|archive|errata.*|(?:[0-9]|i|f|ir)?p(?:r)?d(?:-.*)?|upd[0-9]*|download')
MARKDOWN = _pattern(r'!?\[[^\]]*\]\((https?://[^\s()]+(?:\([^\s()]*\)[^\s()]*)*)(?:\s+"[^"]*")?\)')
SSH = _pattern(r'(?:(?:git\+)?ssh://)?git@([\w.-]+)[:/](.+)')
WWW = _pattern(r'www\.\S+')
# A Korean ending belongs to the noun before it only when that noun is written in ASCII or stands in quotes.
PARTICLES = f"(?:{'|'.join(_TABLE['particles'])})"
LAST_ENDING = re.compile(rf"""(?<=[A-Za-z0-9/)\]>"'”’」』_=-]){PARTICLES}\Z""")
ENDINGS = re.compile(rf"""(?<=[a-z0-9)\]>"'”’」』]){PARTICLES}(?![^\W_])""")
CLOSERS = {')': '(', ']': '[', '}': '{', '>': '<'}
WRAPPERS = ['()', '[]', '<>', '""', "''", '``', '“”', '‘’', '「」', '『』']
KINDS = {'arxiv': ('paper', 'https://arxiv.org/abs/{}'), 'doi': ('paper', 'https://doi.org/{}'),
         'github': ('project', 'https://github.com/{}'), 'cve': ('reference', 'https://www.cve.org/CVERecord?id={}'),
         'ghsa': ('reference', 'https://github.com/advisories/{}'), 'iso': ('reference', 'https://www.iso.org/search.html?q={}')}


def _trim(text):
    return text.strip(SPACE)


def _trim_end(text):
    """Drop sentence punctuation and a closing bracket that was never opened."""
    while text:
        last = text[-1]
        stray = last in CLOSERS and text.count(last) > text.count(CLOSERS[last])
        if not stray and last not in '.,;:!?\'"`*':
            break
        text = text[:-1]
    return text


def _nist(text):
    """800/63/b/4/final, 800-57-part-1/rev-5/final and 800-63b-4.pdf -> 800-63b-4 and the like."""
    text = re.sub(r'\.pdf\Z', '', text.lower()).replace('-part-', 'pt').replace('rev-', 'r')
    text = re.sub(r'[.-](?:draft|ipd|iprd|fpd|[0-9]pd|upd[0-9]+)\Z', '', text)
    parts = [part for part in text.split('/') if part]
    out = parts.pop(0) if parts else ''
    for part in parts:
        if NIST_STATUS.fullmatch(part):
            continue
        if re.fullmatch('[0-9]+', part):
            out += '-' + part
        elif re.fullmatch('[a-z]|(?:pt|r|v)[0-9]+[a-z]?', part):
            out += part
    return out


FILTERS = {'lower': str.lower, 'upper': str.upper, 'pad3': lambda text: text.rjust(3, '0'), 'pad4': lambda text: text.rjust(4, '0'),
           # Google writes www.example-site.org as www-example--site-org.
           'host': lambda text: text.replace('-', '.').replace('..', '-'),
           'package': lambda text: re.sub('[-_.]+', '-', text.lower()), 'doi': lambda text: _trim_end(text.lower()), 'nist': _nist}
UNKNOWN = object()


def _fill(result, match):
    return re.sub(r'\{([0-9])(?:\|(\w+))?\}',
                  lambda slot: FILTERS[slot[2]](match[int(slot[1])] or '') if slot[2] else match[int(slot[1])] or '', result)


def _apply(rows, text):
    for pattern, result in rows:
        match = pattern.fullmatch(text)
        if match:
            return None if result is None else _fill(result, match)
    return UNKNOWN


def _decode(text):
    if re.search('%(?![0-9A-Fa-f]{2})', text):
        return text
    try:
        return re.sub('(?:%[0-9A-Fa-f]{2})+', lambda run: bytes.fromhex(run[0].replace('%', '')).decode('utf-8'), text)
    except UnicodeDecodeError:
        return text


def name_key(value):
    text = ENDINGS.sub(' ', unicodedata.normalize('NFKC', str(value)).lower())
    return ' '.join(''.join(char if unicodedata.category(char)[0] in 'LN' else ' ' for char in text).split())


def _unquote(text):
    for opening, closing in WRAPPERS:
        body = text.rstrip(SPACE + '.,;:!?')
        if len(body) > 2 and body.startswith(opening) and body.endswith(closing):
            text = _trim(body[1:-1])
    return text


def tidy(value):
    """Remove what surrounds an identifier when it is copied out of a page or a sentence."""
    line = _trim(re.sub('[\t\r\n]+', ' ', re.sub('[\u200b-\u200f\u2060\ufeff\u00ad]', '', value)))
    markdown = MARKDOWN.fullmatch(line)
    if markdown:
        return markdown[1]
    text = _unquote(line)
    bare = text.rstrip(SPACE + '.,;:!?')
    noun = LAST_ENDING.sub('', bare)
    return text if noun == bare else _unquote(noun)


def _split_url(text):
    """Split an address by hand so that JavaScript and Python cannot disagree about it."""
    match = URL_PARTS.fullmatch(text)
    if not match or SPACES.search(text) or not AUTHORITY.fullmatch(match[2]):
        return None
    scheme = match[1].lower()
    host = re.sub(r':443\Z' if scheme == 'https' else r':80\Z', '', match[2].lower())
    pairs = [pair for pair in (match[4] or '').split('&') if pair and not TRACKING.fullmatch(pair.split('=')[0])]
    query = '&'.join(sorted(pairs, key=lambda pair: pair.encode('utf-16-be', 'surrogatepass')))
    path = match[3].rstrip('/')
    if any(part in ('.', '..') for part in path.split('/')):
        return None
    return scheme, host, path, '?' + query if query else ''


def _as_url(text):
    ssh = SSH.fullmatch(text)
    if ssh:
        return f'https://{ssh[1]}/{ssh[2]}'
    if re.match(r'(?:git\+)?https?://', text, ANY_CASE):
        return re.sub(r'^git\+', '', text, flags=ANY_CASE)
    if re.match('git://', text, ANY_CASE):
        return 'https' + text[3:]
    if text.startswith('//'):
        return 'https:' + text
    return 'https://' + text if BARE_HOST.fullmatch(text) or WWW.fullmatch(text) else None


def _identity(key, original=None):
    kind, value = key.split(':', 1)
    if kind in KINDS:
        return {'key': key, 'kind': KINDS[kind][0], 'canonicalUrl': KINDS[kind][1].format(value)}
    return {'key': key, 'kind': 'reference', 'canonicalUrl': original if original is not None else value}


def _from_key(key, original=None):
    better = _apply(RULES['keys'], key)
    return _identity(key if better is UNKNOWN or better is None else better, original)


def _from_url(text, depth=0):
    url = _split_url(_trim_end(text))
    if not url:
        return None
    scheme, host, path, query = url
    bare = re.sub(r'^www\.', '', host)
    link = bare + _decode(path) + _decode(query)
    # An archive keeps the address as it was; a redirect escapes it once more.
    for written in (bare + path + query, link) if depth < 3 else ():
        inner = _apply(RULES['unwrap'], written)
        if inner is not UNKNOWN:
            inner = SPACES.sub(lambda run: quote(run[0]), re.sub('^(https?):/+', r'\1://', inner, flags=ANY_CASE))
            return _from_url(inner, depth + 1)
    found = _apply(RULES['links'], link)
    if found is None:
        return None
    clean = f"{scheme}://{host}{path or '/'}{query}"
    return _identity('url:' + clean, clean) if found is UNKNOWN or not found else _from_key(found, clean)


def _named(text):
    key = name_key(text)
    return {'key': 'name:' + key, 'kind': 'research-name', 'canonicalUrl': None} if key else None


def canonical_key(value):
    """The single key for a source, or None when the text cannot name one."""
    if not isinstance(value, str) or not _trim(value) or len(value.encode('utf-16-le', 'surrogatepass')) > 16384:
        return None
    text = tidy(value)
    if not text or any(ord(char) < 32 for char in text) or re.match('(?:javascript|data|file|vbscript):', text, ANY_CASE):
        return None
    if re.match('name:', text, ANY_CASE):
        return _named(text[5:])
    if re.match('url:', text, ANY_CASE):
        return _from_url(text[4:]) if re.match('https?://', text[4:], ANY_CASE) else None
    # Before addresses: math.GT/0309136 looks like one.
    plain = _trim_end(_trim(SPACES.sub(' ', unicodedata.normalize('NFKC', text))))
    found = UNKNOWN if '://' in text else _apply(RULES['texts'], _decode(plain) if BARE_DOI.match(plain) else plain)
    if found is not UNKNOWN:
        return _from_key(found) if found else None
    url = _as_url(text)
    if url:
        return _from_url(url)
    return None if '://' in text else _named(text)


def fold_key(key):
    """What two keys must share to be the same source: no scheme, no www, no letter case."""
    if not key.startswith('url:'):
        return key.lower()
    text = re.sub(r'^https?://(?:www\.)?', '', _decode(key[4:]).lower())
    return 'url:' + re.sub(r'/(?:index\.(?:html?|php))?(?=\?|\Z)', '', text, count=1)


def edition_key(folded):
    """The document behind one edition of it: another version, another language, another file type."""
    base, _, query = folded.partition('?')
    base = re.sub(r'\.(?:html?|md|txt|pdf|php)\Z', '', base)
    found = _apply(RULES['editions'], base)
    if found is UNKNOWN:
        if not base.startswith('url:'):
            return None
        host, slash, path = base[4:].partition('/')
        path = slash + path
        for pattern, result in DROPS:
            path = pattern.sub(lambda match: _fill(result, match), path)
        found = host + path
    return found + ('?' + query if query else '')


# --- looking a source up -----------------------------------------------------

STOP = set('a an and are as at by for from in into is it of on or the to via with'.split())
ORDINARY = _pattern('|'.join(_TABLE['ordinary']))
MOST_ORDINARY = 8
# Addresses and numbers inside a sentence or a citation.
ADDRESS = r"""https?://[^\s<>"'`]+"""
STANDARD = r'\b(?:iso|iec)(?:[/ -](?:iso|iec|ieee|astm|cie|ts|tr|pas|dis|fdis|cd)){0,3}[ :-]{0,2}\d{3,5}(?:-\d{1,4})*(?::\d{4})?\b'
MENTION = _pattern('|'.join([
    ADDRESS, r"""\b10\.\d{4,9}/[^\s"'`]+""", r'\bgithub\.com/[\w.-]+/[\w.-]+', r'\barxiv[: ]*\d{4}\.\d{4,5}', r'\b\d{4}\.\d{4,5}\b',
    r'\brfc[ -]?\d{3,5}\b', r'\bdraft-[a-z0-9]+-[a-z0-9-]+', r'\bfips(?: pub)?[ -]?\d{2,3}(?:-\d)?\b',
    r'\b(?:nist[ -]sp|nist|sp)[ -]?(?:800|1800)-\d+[a-z]?(?:-\d+)?\b(?: part \d\b)?(?: rev\.? ?\d\b)?',
    r'\bcve-\d{4}-\d{4,}', r'\bghsa(?:-[a-z0-9]{4}){3}', STANDARD]))
LABELLED = _pattern(r'(?:(?:url|link|doi|see|source|available|from|via|at|출처|링크|참고|주소|원문)[\s:=]*){0,5}' + ADDRESS)
REPOSITORY = re.compile(r'(?<![\w./-])[\w.-]+/[\w.-]+(?![\w/-])', re.ASCII)
VULNERABILITY = _pattern(r'\bcve-\d{4}-\d{4,}|\bghsa(?:-[a-z0-9]{4}){3}')
STANDARDS = _pattern(STANDARD)
# A name somebody made up, like A-MEM or AgentDojo. A repository called "position" has nothing to do with "Position: ...".
COINED = re.compile(f'(?=[^{SPACE}:]{{4,}}:)[^{SPACE}:]*(?:[^A-Za-z{SPACE}:]|[a-z][A-Z])')
# The catalogue describes what these repositories cite, not the repositories themselves.
CITING = {f'github:{OWNER}/{name}'.lower() for row in REPOSITORY_LIST for name in [row['slug'], *row['former']] if not re.search('[ &]', name)}
MAX_MATCHES = 20
SURE = 890000
SLUG_LIMIT = 90


def _strong(text):
    found = canonical_key(text) if isinstance(text, str) else None
    return fold_key(found['key']) if found and not found['key'].startswith('name:') else None


def _words(key):
    every = key.split(' ')
    return [word for word in every if word not in STOP] or every


def _joined(key):
    """'post quantum' and 'postquantum' are one name; the numbers of '1 10' and '11 0' stay apart."""
    return re.sub('(?<![0-9]) | (?![0-9])', '', key)


def _holds(wanted):
    """A test for joined names: does the text hold this one from the start of a word to the end of one? A PDF breaks words ("Sys- tems")."""
    joined, starts, ends, at = _joined(wanted), [], set(), 0
    for word in wanted.split(' '):
        at += joined.startswith(' ', at)  # Between two numbers the space is still there.
        starts.append(at)
        at += len(word)
        ends.add(at)
    return lambda name: name in joined and any(joined.startswith(name, start) and start + len(name) in ends for start in starts)


def _short_name(title):
    """'A-MEM: Agentic Memory for LLM Agents' is called A-MEM."""
    return name_key(re.split(f':|[{SPACE}][-–—][{SPACE}]', title)[0])


def _related_papers(index, folded):
    """Cards that bear the name of a repository nobody cited, usually the paper it belongs to."""
    repo = re.fullmatch('github:[^/]+/(.+)', folded)
    return [source for source in index.called.get(_joined(name_key(repo[1])), ()) if COINED.match(source['title'])] if repo else []


def _mentions(text):
    """The identifiers a text mentions, each once, in order."""
    keys = {}
    for part in MENTION.findall(text):
        found = canonical_key(part)
        if found and not found['key'].startswith('name:'):
            keys.setdefault(fold_key(found['key']), found['key'])
    return list(keys.values())


def _subjects(text):
    """What a text is about: a vulnerability, or a standard whatever its part and year."""
    standards = [re.match('iso:[0-9]+', _strong(part) or '') for part in STANDARDS.findall(text)]
    return [found.lower() for found in VULNERABILITY.findall(text)] + [found[0] for found in standards if found]


def _relations(folded, text):
    """Looser ties between addresses: a fork, a project page, a package, a publisher's number, a page about the same subject."""
    out = []
    repo = re.fullmatch('github:([^/]+)/(.+)', folded)
    if repo:
        out += [f'pages:{repo[1]}/{repo[2]}', f'project:{repo[2]}']
    pages = re.match(r'url:([a-z0-9-]+)\.github\.io/([^/?]+)', folded)
    if pages:
        out.append(f'pages:{pages[1]}/{pages[2]}')
    packaged = re.match(r'url:(?:npmjs\.com/package|pypi\.org/project)/(?:@([^/]+)/)?([^/?]+)', folded)
    if packaged:
        out.append(f'project:{packaged[2]}')
        if packaged[1]:
            out.append(f'project:{packaged[1]}-{packaged[2]}')
    numbered = re.fullmatch(r'(?:doi:10\.1109/.+\.|url:ieeexplore\.ieee\.org/document/)([0-9]{6,})', folded)
    if numbered:
        out.append(f'ieee:{numbered[1]}')
    article = re.fullmatch(r'(?:doi:10\.1609/([a-z]+)\..+\.|url:ojs\.aaai\.org/index\.php/([a-z]+)/article/(?:view|download)/)([0-9]+)(?:/[0-9]+)?', folded)
    if article:
        out.append(f'aaai:{article[1] or article[2]}/{article[3]}')
    return out + _subjects(text)


class Index:
    """Everything a lookup needs, built once per catalogue."""

    def __init__(self, catalog):
        self.sources = catalog.get('sources') or []
        self.ids, self.strong, self.cited = {}, {}, {}
        self.editions, self.related, self.owners, self.words, self.called = {}, {}, {}, {}, {}
        self.names, self.rows, self.near_rows = [], catalog.get('cited') or [], {}
        for source in self.sources:
            if not source['id'].startswith('name:'):
                self.ids[source['id']] = source
        for source in self.sources:
            for key in [source['id'], *source.get('keys', [])]:
                self._keep(_strong(key), source)
        for source in self.sources:
            for text in [source.get('url'), *source.get('aliases', [])]:
                self._keep(_strong(text), source)
            self._push(self.called, _joined(_short_name(source.get('title') or '')), source)
            names = dict.fromkeys(name_key(text) for text in [source.get('title'), *source.get('aliases', [])] if isinstance(text, str))
            for key in [source['id'], *source.get('keys', [])]:
                folded = _strong(key)
                if not folded:
                    if key.startswith('name:'):
                        names[name_key(key[5:])] = None
                    continue
                edition = edition_key(folded)
                if edition:
                    self._push(self.editions, edition, source)
                for tie in _relations(folded, f"{folded} {source.get('title')}"):
                    self._push(self.related, tie, source)
                repo = re.fullmatch('github:([^/]+)/(.+)', folded)
                if repo:
                    names[name_key(repo[2])] = None
                    self._push(self.owners, repo[1], source)
            for key in names:
                if key:
                    self.names.append({'key': key, 'joined': _joined(key), 'source': source, 'words': list(dict.fromkeys(_words(key)))})
        for at, name in enumerate(self.names):
            for word in name['words']:
                self.words.setdefault(word, []).append(at)
        self.lengths = {}
        for at, word in enumerate(self.words):
            self.lengths.setdefault(len(word), []).append((at, word))
        for name in self.names:
            name['weight'] = sum(self.rarity(word) for word in name['words'])
        for row in self.rows:
            for key in row['keys']:
                folded = _strong(key)
                if folded:
                    self.cited[folded] = row
                for near in [edition_key(folded), *_subjects(folded)] if folded else _subjects(row['title']):
                    if near:
                        self._push(self.near_rows, near, row)
        titles = [text for source in self.sources for text in [source.get('title'), *source.get('aliases', [])] if isinstance(text, str)] + [row['title'] for row in self.rows]
        self.known = {name['key'] for name in self.names} | {name for title in titles for name in (name_key(title), _short_name(title))} - {''}
        self.known |= set(map(_joined, self.known))

    def _keep(self, key, source):
        if key:
            self.strong.setdefault(key, source)

    @staticmethod
    def _push(table, key, source):
        rows = table.setdefault(key, [])
        if not any(row is source for row in rows):
            rows.append(source)

    def near(self, word):
        """Known words one letter away, in the order the catalogue introduced them."""
        if word in self.words:
            return [word]
        size = len(word)
        return [known for _, known in sorted(row for length in (size - 1, size, size + 1) for row in self.lengths.get(length, ())
                                             if almost_same(word, row[1]))]

    def rarity(self, word):
        return math.log((len(self.names) + 1) / (len(self.words.get(word, ())) + 0.5))


_LAST = []


def index_of(catalog):
    if not _LAST or _LAST[0] is not catalog:
        _LAST[:] = [catalog, Index(catalog)]
    return _LAST[1]


def almost_same(a, b):
    """One letter added, dropped, changed or swapped."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1 or min(len(a), len(b)) < 5:
        return False
    start = 0
    while start < len(a) and start < len(b) and a[start] == b[start]:
        start += 1
    end = 0
    while end < min(len(a), len(b)) - start and a[-1 - end] == b[-1 - end]:
        end += 1
    left, right = a[start:len(a) - end], b[start:len(b) - end]
    return len(left) <= 1 and len(right) <= 1 or len(left) == 2 and len(right) == 2 and left == right[::-1]


def _by_name(index, wanted, mentioned=(), floor=0):
    """Cards whose name fits, best first, as (score, card). Cards that the text mentions by number score at least `floor`."""
    best = {}

    def offer(source, raw):
        # Rounded so that the last digits of a logarithm never decide the order.
        score = math.floor(raw * 1e6 + 0.5)
        if score > best.get(id(source), (0, None))[0]:
            best[id(source)] = (score, source)

    padded, joined, holds = f' {wanted} ', _joined(wanted), _holds(wanted)
    listed = list(dict.fromkeys(_words(wanted)))
    wanted_weight = sum(index.rarity(word) for word in listed)
    shared = {}
    for word in listed:
        close = index.near(word)
        hit = dict.fromkeys(at for known in close for at in index.words[known])
        for at in hit:
            shared[at] = shared.get(at, 0) + index.rarity(close[0])
    for at, name in enumerate(index.names):
        key, source = name['key'], name['source']
        known = f' {key} '
        if name['joined'] == joined:
            offer(source, 1)
        elif padded in known and (len(wanted) > 2 or re.search('[^\u0000-\u024f]', wanted)):
            offer(source, 0.95 if known.startswith(padded) else 0.9)
        elif len(key) > 4 and name['weight'] >= 7.5 and holds(name['joined']):
            # Of two names inside one text, the longer one says what the text is about.
            offer(source, 0.85 + 0.04 * min(1, name['weight'] / wanted_weight))
        elif len(wanted) > 4 and wanted in key:
            offer(source, 0.7)
        else:
            overlap = 2 * shared.get(at, 0) / (wanted_weight + name['weight'])
            if overlap >= 0.72 and len(listed) > 1:
                offer(source, overlap * 0.8)
    for source in index.called.get(joined, ()):
        offer(source, 0.95)
    for source in mentioned:
        best[id(source)] = (max(floor, best.get(id(source), (0, None))[0] + 50000), source)
    return sorted(best.values(), key=lambda row: (-row[0], row[1]['title'].encode('utf-16-be', 'surrogatepass')))


def _answer(status, key, basis, matches=(), cited=()):
    unique = []
    for source in matches:
        if not any(row is source for row in unique):
            unique.append(source)
    return {'status': status, 'key': key, 'basis': basis, 'matches': unique[:MAX_MATCHES], 'matchCount': len(unique), 'cited': list(cited)}


def _look_up(index, key, text):
    """What the catalogue holds for one identifier: the same source, another version of it, a related page, or None."""
    folded = fold_key(key)
    if folded in index.strong:
        return _answer('known', key, 'identifier', [index.strong[folded]])
    if folded in index.cited:
        return _answer('cited', key, 'identifier', [], [index.cited[folded]])
    if folded in CITING:
        return _answer('not_found', key, 'citing')
    edition = edition_key(folded)
    page = edition.split('?')[0] if edition else ''
    editions = index.editions.get(edition) or '/' in page and index.editions.get(page)
    if editions:
        return _answer('possible', key, 'version', editions)
    ties = [source for tie in _relations(folded, text) for source in index.related.get(tie, [])]
    owner = re.fullmatch(r'url:github\.com/([^/?]+)', folded)
    if owner:
        ties += index.owners.get(owner[1], [])
    if ties:
        return _answer('possible', key, 'related', ties)
    if edition in index.near_rows:
        return _answer('cited', key, 'version', [], index.near_rows[edition])
    about = [row for found in _subjects(folded) for row in index.near_rows.get(found, [])]
    if about:
        return _answer('cited', key, 'related', [], about)
    papers = _related_papers(index, folded)
    return _answer('possible', key, 'related', papers) if papers else None


def find_matches(catalog, value):
    """status: known, possible, cited (named in a repository but has no card), not_found or invalid."""
    found = canonical_key(value)
    text = tidy(value) if isinstance(value, str) else ''
    index = index_of(catalog)
    if text in index.ids:
        return _answer('known', text, 'identifier', [index.ids[text]])
    if not found:
        return _find_mentioned(index, text)
    key = found['key']
    if key.startswith('name:'):
        return _find_name(index, re.sub('^name:', '', text, flags=ANY_CASE), key)
    # Without a scheme the text may be a name with dots and slashes in it.
    return _look_up(index, key, text) or (_answer('not_found', key, None) if re.match('[a-z+]+:', text, ANY_CASE) else _find_name(index, text, key))


def _find_mentioned(index, text):
    """A text that is no name either: an address with spaces in it, or one with words around it."""
    if re.match(f'https?://[^{SPACE}]+[{SPACE}]', text, ANY_CASE):
        whole = index.strong.get(_strong(re.sub(f'[{SPACE}]', lambda space: quote(space[0]), text)))
        if whole:
            return _answer('known', whole['id'], 'identifier', [whole])
    mentions = _mentions(text)
    return _find_name(index, text, mentions[0]) if mentions else _answer('invalid', None, None)


def _once(rows):
    out = []
    for row in rows:
        if not any(row is other for other in out):
            out.append(row)
    return out


def _bare_names(key):
    """The names left when ordinary words before and after are dropped, as few as possible first: 'the a mem paper' -> 'a mem'."""
    every = key.split(' ')
    kept = [at for at, word in enumerate(every) if not ORDINARY.fullmatch(word)]
    if not kept:
        return
    most, last = min(kept[0], MOST_ORDINARY), min(len(every) - 1 - kept[-1], MOST_ORDINARY)
    for dropped in range(1, most + last + 1):
        for head in range(max(0, dropped - last), min(most, dropped) + 1):
            yield ' '.join(every[head:len(every) - dropped + head])


def _repositories(index, text):
    """'owner/repository' inside a text counts only when the catalogue knows it: 'and/or' looks the same."""
    keys = [_strong(f'github:{pair}') for pair in REPOSITORY.findall(text)]
    return [key for key in keys if key in index.strong or key in index.cited]


def _find_name(index, text, key):
    # "owner/repository" and "example.org" are identifiers only when the catalogue knows them.
    if re.fullmatch(r'[\w.-]+(?:/[\w.-]+)?', text, re.ASCII):
        for guess in (f'github:{text}', f'https://{text}'):
            folded = _strong(guess)
            if folded and (folded in index.strong or folded in index.cited or folded in CITING):
                return _look_up(index, canonical_key(guess)['key'], text)
    answers = [found for found in (_look_up(index, mention, mention) for mention in _mentions(text) + _repositories(index, text)) if found]
    wanted = name_key(text)
    if not answers and _joined(wanted) not in index.known:
        name = next((bare for bare in _bare_names(wanted) if _joined(bare) in index.known), None)
        if name:
            return _find_name(index, name, f'name:{name}')
    mentioned = [source for found in answers if found['status'] == 'known' for source in found['matches']]
    # An address decides. A number ranks above a name inside the text and below a name that is the whole text.
    named = _by_name(index, name_key(LABELLED.sub(' ', text)), mentioned, 1000001 if re.search('https?://', text, ANY_CASE) else SURE)
    cited = [found for found in answers if found['status'] == 'cited']
    # A number in the title of the card found is a part of that name.
    inside = set(map(fold_key, _mentions(named[0][1]['title']))) if named else ()
    rows = [row for found in cited if found['basis'] == 'identifier' and fold_key(found['key']) not in inside for row in found['cited']]
    if rows and not (named and named[0][0] >= SURE):
        return _answer('cited', key, 'mentioned', [], _once(rows))
    if named:
        return _answer('possible', key, 'mentioned' if mentioned else 'name', [source for _, source in named])
    near = [source for found in answers if found['status'] == 'possible' for source in found['matches']]
    if near:
        return _answer('possible', key, 'related', near)
    short = _short_name(text)
    rows = _once([row for found in cited for row in found['cited']]
                 + [row for row in index.rows for name in [name_key(row['title'])]
                    if len(wanted) > 3 and (wanted in name or name == short or _joined(name) == _joined(wanted))])
    return _answer('cited', key, 'name', [], rows) if rows else _answer('not_found', key, None)


def source_slug(key):
    """The folder of a source's own page, as src/core/slug.mjs names it."""
    name = unicodedata.normalize('NFKC', key).lower()
    text = re.sub(r'\.{2,}', '.', re.sub('[^a-z0-9._]+', '-', re.sub(r'^url:https?://(?:www\.)?', '', name))).strip('-.')
    if 0 < len(text) <= SLUG_LIMIT and name.isascii():
        return text
    total = 0x811c9dc5
    for byte in key.encode('utf-8'):
        total = (total ^ byte) * 0x01000193 & 0xffffffff
    digits = ''
    while total:
        total, last = divmod(total, 36)
        digits = '0123456789abcdefghijklmnopqrstuvwxyz'[last] + digits
    return f"{text[:SLUG_LIMIT - 8].rstrip('-.')}-{digits.rjust(7, '0')}"


def is_identifier(text):
    """True when the text is or holds an address or a number, rather than words to search for."""
    found = canonical_key(text)
    if found and not found['key'].startswith('name:'):
        return True
    return bool(re.match('(?:https?:|arxiv:|doi:|github:)', _trim(str(text)), ANY_CASE)) or bool(_mentions(str(text)))
