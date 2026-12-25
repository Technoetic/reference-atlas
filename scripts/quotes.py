"""Cut one source line to a short, verbatim quotation and check such a quotation against its line."""
import re

BUDGET = 260
ELLIPSIS = '…'
CUT = re.compile(rf'(?:^|\s){ELLIPSIS}(?:\s|$)')
LINK = re.compile(r'!?\[((?:[^\[\]]|\[[^\]]*\])*)\]\((?:[^()\s]|\([^()]*\))*(?:\s+"[^"]*")?\)')
# Never cut inside one of these, nor inside a word: a list such as "[A](…)·[B](…)" is one word.
UNIT = re.compile(LINK.pattern + r'|`[^`]+`')
ATOM = re.compile(rf'(?:{UNIT.pattern}|[^\s|])+|\s+|\|')
SENTENCE = re.compile(r'(?<=[.!?。])\s+(?=\S)')


def normalize(text):
    return ' '.join(text.split())


def visible(text):
    """Length a reader sees once Markdown links are reduced to their labels."""
    return len(LINK.sub(lambda match: match.group(1), text))


def _spans(text, pattern):
    """What stands between the matches. A link or a code span stays whole: "[Who said that? …](…)", "`a | b`"."""
    units, start = [match.span() for match in UNIT.finditer(text)], 0
    for match in pattern.finditer(text):
        if not any(first < match.start() < last for first, last in units):
            yield start, match.start()
            start = match.end()
    yield start, len(text)


def _window(text, focus, budget):
    """Grow a run of whole atoms around the focus position until the budget is spent."""
    atoms = [match.span() for match in ATOM.finditer(text)]
    centre = next((i for i, (a, b) in enumerate(atoms) if a <= focus < b), 0)
    left = right = centre
    used = visible(text[slice(*atoms[centre])])
    grow_right = True
    while left > 0 or right < len(atoms) - 1:
        # Two steps right for one step left: the reason usually follows the citation.
        if (grow_right and right < len(atoms) - 1) or left == 0:
            size = visible(text[slice(*atoms[right + 1])])
            if used + size > budget:
                break
            right += 1
        else:
            size = visible(text[slice(*atoms[left - 1])])
            if used + size > budget:
                break
            left -= 1
        used += size
        grow_right = not grow_right or left == 0
    return atoms[left][0], atoms[right][1]


def _piece(text, start, end, focus, budget):
    """Prefer whole sentences around the focus; fall back to whole words."""
    part = text[start:end]
    if visible(part) <= budget:
        return start, end
    spans = [(a + start, b + start) for a, b in _spans(part, SENTENCE)]
    home = next(i for i, (a, b) in enumerate(spans) if a <= focus <= b)
    first = last = home
    if visible(text[slice(*spans[home])]) > budget:
        a, b = _window(part, focus - start, budget)
        return a + start, b + start
    while last + 1 < len(spans) and visible(text[spans[first][0]:spans[last + 1][1]]) <= budget:
        last += 1
    while first > 0 and visible(text[spans[first - 1][0]:spans[last][1]]) <= budget:
        first -= 1
    return spans[first][0], spans[last][1]


def quote(line, needles=(), budget=BUDGET):
    """Return the line itself when it is short, otherwise marked pieces around the citation.

    A table row keeps the cell that names the source and the longest later cell,
    because that is where these documents say what the source was used for.
    """
    text = normalize(line)
    if visible(text) <= budget:
        return text
    lowered = text.lower()
    found = [lowered.find(needle.lower()) for needle in needles if needle]
    focus = min((position for position in found if position >= 0), default=0)
    cells = []
    if text.startswith('|') and text.count('|') > 2:
        cells = [(a, b) for a, b in _spans(text, re.compile(r'(?<!\\)\|')) if text[a:b].strip()]
    if cells:
        home = next((i for i, (a, b) in enumerate(cells) if a <= focus <= b), 0)
        rest = [i for i in range(home + 1, len(cells))]
        chosen = [_piece(text, *cells[home], max(focus, cells[home][0]), budget // 2 if rest else budget)]
        if rest:
            other = max(rest, key=lambda i: visible(text[slice(*cells[i])]))
            left = budget - visible(text[slice(*chosen[0])])
            chosen.append(_piece(text, *cells[other], cells[other][0], left))
    else:
        chosen = [_piece(text, 0, len(text), focus, budget)]
    out, before = '', 0
    for start, end in chosen:
        while start < end and text[start] in ' |':
            start += 1
        while end > start and text[end - 1] in ' |':
            end -= 1
        gap = text[before:start].strip(' |')
        if gap or (before and start > before):
            out += (' ' if out else '') + ELLIPSIS + ' '
        out += text[start:end]
        before = end
    if text[before:].strip(' |'):
        out += ' ' + ELLIPSIS
    return out


def _places(pieces, line):
    """(start, end) of each piece in the line, in order. None when one of them is not there."""
    text, position, places = normalize(line), 0, []
    for piece in filter(None, (piece.strip() for piece in pieces)):
        start = text.find(piece, position)
        if start < 0:
            return None
        position = start + len(piece)
        places.append((start, position))
    return places


def matches(excerpt, line):
    """True when every piece between ellipses occurs in the line, in order."""
    return bool(_places(normalize(excerpt).split(ELLIPSIS), line))


def cut_inside(excerpt, line):
    """True when the quotation was cut in the middle of a link or a code span."""
    units = [match.span() for match in UNIT.finditer(normalize(line))]
    places = _places(CUT.split(normalize(excerpt)), line) or []
    return any(first < edge < last for place in places for edge in place for first, last in units)


def unmarked_cut(excerpt, line):
    """True when the quotation stops or starts inside the line without saying so."""
    text, quoted = normalize(line).strip(' |'), normalize(excerpt).strip(' |')
    pieces = [piece.strip() for piece in quoted.split(ELLIPSIS)]
    if not pieces[0] and not pieces[-1]:
        return False
    starts = text.startswith(pieces[0]) if pieces[0] else True
    ends = text.endswith(pieces[-1]) if pieces[-1] else True
    return not (starts and ends)
