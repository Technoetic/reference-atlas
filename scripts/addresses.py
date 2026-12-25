"""Find the addresses and numbers a repository mentions, and those the catalogue does not know yet."""
import json
from pathlib import Path
import re

from reference_identity import canonical_key, fold_key, index_of

ROOT = Path(__file__).resolve().parents[1]
# Korean particles follow a number without a space, and \b sees no end of a word there: "RFC 9846과".
_ENDING = r'[^\s<>`"\'\]\[()|\\]'
_NUMBERS = r'RFC[\s-]?\d{3,5}|CVE-\d{4}-\d{4,}|GHSA(?:-[23456789cfghjmpqrvwx]{4}){3}'
_STANDARD = r'(?:ISO|IEC)(?:[/ -](?:ISO|IEC|IEEE|ASTM|CIE|TS|TR|PAS|DIS|FDIS)){0,3}[ -]?\d{3,5}(?:-\d{1,4})*(?::\d{4})?'
_NIST = r'(?:NIST )?(?:FIPS(?: PUB)?[ -]?\d{2,3}(?:-\d)?|SP[ -]?(?:500|800|1800)-\d+[A-Z]?(?:-\d+)?(?:r\d)?|CSWP[ -]?\d+)|NIST ?IR[ -]?\d{4}[A-Z]?'
# Five digits after the point from 2015 on, four before; 2412.1 and 12.5 are only numbers.
_ARXIV = r'(?:(?:1[5-9]|[2-9]\d)(?:0[1-9]|1[0-2])\.\d{5}|(?:0[7-9]|1[0-4])(?:0[1-9]|1[0-2])\.\d{4})(?:v\d+)?'
_OLD_ARXIV = r'(?:astro-ph|cond-mat|gr-qc|hep-(?:ex|lat|ph|th)|math-ph|nucl-(?:ex|th)|quant-ph|physics|math|cs|q-bio|nlin|stat)(?:\.[A-Z]{2})?/\d{7}'
_HOSTS = 'com|org|net|io|dev|ai|gov|edu|int|info|app|co|cloud|tech|eu|uk|de|fr|nl|ch|jp|kr'
_NUMBER = rf'(?<![A-Za-z0-9_])(?:{_NUMBERS}|{_NIST}|{_STANDARD})(?![A-Za-z0-9_])'
NUMBER = re.compile(_NUMBER, re.I)
ADDRESS = re.compile('|'.join([
    rf'https?://{_ENDING}+(?:\([^\s()]*\){_ENDING}*)*',
    rf'(?<![\w@/.:%$~-])(?:[a-z0-9-]+\.)+(?:{_HOSTS})/{_ENDING}+',
    r'(?<![A-Za-z0-9_])arxiv:\s*\d{4}\.\d{4,5}(?:v\d+)?',
    rf'(?<![\w./:$€₩-]){_ARXIV}(?![A-Za-z0-9_%]|[.,-]\d)',
    rf'(?<![\w./-]){_OLD_ARXIV}(?!\d)',
    r"""(?<![A-Za-z0-9_/.])10\.\d{4,9}/[^\s`\],"'<>|\\]+""",
    _NUMBER]), re.I)
# Tests, copies made for other tools and third-party code: not what the repository itself says.
ASIDE = ('tests/', 'antigravity/', 'plugins/', 'vendor/')
# Code keeps such copies, and what it generates, in any folder.
CODE_ASIDE = re.compile(r'(?:^|/)(?:tests?|fixtures|antigravity|plugins|vendor|dist)/|\.test\.\w+$', re.I)
PUNCTUATION = '.,:;*_~!?'


def _exclusions(path=ROOT / 'data/not-sources.json'):
    rows = json.loads(path.read_text(encoding='utf-8'))['rules']
    return re.compile('|'.join(f"(?:{row['pattern']})" for row in rows))


NOT_SOURCES = _exclusions()


def _clean(raw):
    # Korean particles follow an address without a space: "10.1000/x)를", "page.html에".
    raw = re.sub(r'(?<=[A-Za-z0-9)])[가-힣]+\Z', '', raw.rstrip(PUNCTUATION)).rstrip(PUNCTUATION)
    return raw.rstrip(')') if raw.count(')') > raw.count('(') else raw


def is_document(file):
    return file.lower().endswith('.md') and not file.startswith(ASIDE)


def _is_code(file):
    return not file.lower().endswith('.md') and not CODE_ASIDE.search(file)


def _found(files, wanted, pattern):
    found = {}
    for file in sorted(filter(wanted, files)):
        for number, line in enumerate(files[file], 1):
            for match in pattern.finditer(line):
                raw = _clean(match.group())
                identity = canonical_key(raw)
                if identity and not identity['key'].startswith('name:') and not NOT_SOURCES.fullmatch(fold_key(identity['key'])):
                    found.setdefault(identity['key'], []).append((file, number, raw))
    return found


def mentions(files):
    """{key: [(file, line, text as written), ...]} for everything that could be a source.

    An address in code is one that the program opens. A number there tells what the code follows, and
    counts when no document names it.
    """
    return {**_found(files, _is_code, NUMBER), **_found(files, is_document, ADDRESS)}


def unregistered(registry, plugin, files):
    """Mentions that need a decision: no card and no `cited` row, or a card without a use in this repository."""
    index, out = index_of(registry), []
    for key, places in mentions(files).items():
        folded = fold_key(key)
        source = index.strong.get(folded)
        if folded in index.cited or source and any(use['plugin'] == plugin for use in source['uses']):
            continue
        file, line, raw = places[0]
        out.append({'key': key, 'raw': raw, 'file': file, 'line': line, 'reason': 'new_use' if source else 'unregistered'})
    return out
