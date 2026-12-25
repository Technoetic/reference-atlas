"""Find the sentence a cited line belongs to when a document wraps one sentence over several lines."""
import re

from quotes import ELLIPSIS, matches, normalize, quote, visible

ENDS = re.compile(r'[.!?。](?:["\'”’)\]*_`]+|\([^()]*\))*\s*$')
FENCE = re.compile(r'^\s*(```|~~~)')
STARTS_BLOCK = re.compile(r'^\s*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|>\s*[-*+]\s|\||<|(?:-{3,}|\*{3,}|={3,})\s*$)')
COMMENT = re.compile(r'^\s*(#(?!!)|//+|--(?!-)|\*(?!/)|;+)\s?')
PROSE = ('.md', '.txt', '.rst')
REACH = 6
ROOM = 320


def _plain(line, prose):
    return re.sub(r'^\s*>\s?', '', line) if prose else COMMENT.sub('', line)


def _docstring(lines, at):
    """Inside a Python docstring the lines read like prose."""
    return sum(line.count('"""') + line.count("'''") for line in lines[:at]) % 2 == 1


def _is_prose(lines, at, name):
    return name.lower().endswith(PROSE) or (name.endswith('.py') and _docstring(lines, at))


def _continues(before, after, prose):
    """True when the second line carries on the block the first one started."""
    if not _plain(before, prose).strip() or not _plain(after, prose).strip():
        return False
    if prose:
        return not STARTS_BLOCK.match(after) and not before.lstrip().startswith(('|', '#')) \
            and not FENCE.match(before) and not FENCE.match(after) and '"""' not in after
    left, right = COMMENT.match(before), COMMENT.match(after)
    if left and right:
        return left.group(1)[0] == right.group(1)[0] and not re.match(r'\s*(?:[-*]\s|\d+[.)]\s|@)', _plain(after, prose))
    return False


def _joined(lines, first, last, prose):
    return normalize(' '.join([lines[first], *(_plain(line, prose) for line in lines[first + 1:last + 1])]))


def _to_sentence_end(lines, last, prose, reach):
    """The line where the sentence running past `last` stops, or None when it does not stop nearby."""
    for at in range(last, min(last + reach, len(lines))):
        if ENDS.search(lines[at]):
            return at
        if at + 1 >= len(lines) or not _continues(lines[at], lines[at + 1], prose):
            return at
    return None


def sentence(lines, at, name):
    """Return (first line, last line, text) of the sentence around zero-based line `at`.

    A following sentence comes along while there is room, because these documents
    often name the source first and say what it was used for next.
    """
    prose = _is_prose(lines, at, name)
    first = last = at
    while at - first < REACH and first > 0 and _continues(lines[first - 1], lines[first], prose) and not ENDS.search(lines[first - 1]):
        first -= 1
    opened = first > 0 and _continues(lines[first - 1], lines[first], prose) and not ENDS.search(lines[first - 1])
    end = _to_sentence_end(lines, last, prose, REACH)
    closed = end is not None
    last = end if closed else min(last + REACH - 1, len(lines) - 1)

    while closed and last + 1 < len(lines) and _continues(lines[last], lines[last + 1], prose):
        end = _to_sentence_end(lines, last + 1, prose, REACH)
        if end is None or end - at > REACH or visible(_joined(lines, first, end, prose)) > ROOM:
            break
        last = end
    body = _joined(lines, first, last, prose)
    return first, last, (f'{ELLIPSIS} ' if opened else '') + body + ('' if closed else f' {ELLIPSIS}')


def _opens(line, opening):
    """True when the quotation can begin on this line, wholly or with its first words at the line's end."""
    text = normalize(line)
    if opening[:24] in text:
        return True
    start = text.find(opening.split(' ')[0])
    return start >= 0 and opening.startswith(text[start:])


def _touched(lines, first, last, excerpt, name):
    """The fewest lines between zero-based first and last that still hold the quotation, counted from one."""
    prose = _is_prose(lines, first, name)
    while last > first and matches(excerpt, _joined(lines, first, last - 1, prose)):
        last -= 1
    while first < last and matches(excerpt, _joined(lines, first + 1, last, prose)):
        first += 1
    return first + 1, last + 1


def locate(lines, excerpt, name, near=1):
    """Where the quotation stands in these lines: (first line, last line) nearest to `near`, or None."""
    opening = next(filter(None, (piece.strip() for piece in excerpt.split(ELLIPSIS))), '')
    starts = [i for i, line in enumerate(lines) if opening and _opens(line, opening)]
    for start in sorted(starts, key=lambda i: abs(i + 1 - near)):
        for at in range(start, min(start + 2 * REACH + 1, len(lines))):
            first, last, text = sentence(lines, at, name)
            if first > start:
                break
            if matches(excerpt, text):
                return _touched(lines, first, last, excerpt, name)
        if matches(excerpt, lines[start]):
            return start + 1, start + 1
    return None


def cite(lines, line, name, needles=(), budget=300):
    """The quotation for one-based `line`: (first line, last line, excerpt)."""
    first, last, text = sentence(lines, line - 1, name)
    excerpt = quote(text, needles, budget)
    return (*_touched(lines, first, last, excerpt, name), excerpt)
