"""Find the addresses and numbers a repository's own documents mention, and those the catalogue does not know yet."""
import json
from pathlib import Path
import re

from reference_identity import canonical_key, fold_key, index_of

ROOT = Path(__file__).resolve().parents[1]
# Korean particles follow a number without a space, and \b sees no end of a word there: "RFC 9846과".
ADDRESS = re.compile(r"""https?://[^\s<>`"'\]\[()|\\]+(?:\([^\s()]*\)[^\s<>`"'\]\[()|\\]*)*"""
                     r"""|(?<![A-Za-z0-9_])arxiv:\s*\d{4}\.\d{4,5}(?:v\d+)?|(?<![A-Za-z0-9_/.])10\.\d{4,9}/[^\s`\],"'<>|\\]+"""
                     r"""|(?<![A-Za-z0-9_])(?:RFC[\s-]?\d{3,5}|CVE-\d{4}-\d{4,}|GHSA(?:-[23456789cfghjmpqrvwx]{4}){3})(?![A-Za-z0-9_])""", re.I)
# Tests, copies made for other tools and third-party code: not what the repository itself says.
ASIDE = ('tests/', 'antigravity/', 'plugins/', 'vendor/')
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


def mentions(files):
    """{key: [(file, line, text as written), ...]} for everything that could be a source."""
    found = {}
    for file, lines in sorted(files.items()):
        if not is_document(file):
            continue
        for number, line in enumerate(lines, 1):
            for match in ADDRESS.finditer(line):
                raw = _clean(match.group())
                identity = canonical_key(raw)
                if identity and not identity['key'].startswith('name:') and not NOT_SOURCES.fullmatch(fold_key(identity['key'])):
                    found.setdefault(identity['key'], []).append((file, number, raw))
    return found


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
