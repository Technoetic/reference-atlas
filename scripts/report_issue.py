#!/usr/bin/env python3
"""Keep one GitHub issue that tells a person what the unattended checks found.

The release check and the link check run at different times, so each owns one section of the
issue and leaves the other as it was. Nobody is notified while nothing changes.
Needs GH_TOKEN and GITHUB_REPOSITORY, except with --dry-run.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import sys
from typing import NamedTuple
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

LABEL = 'atlas-audit'
MARKER = '<!-- atlas-audit -->'
TITLE = '자동 점검: 사람이 확인할 것이 있습니다'
ATLAS = 'https://technoetic.github.io/reference-atlas/'
REPOSITORY = 'https://github.com/Technoetic/reference-atlas'
TOOL = 'python -X utf8 scripts/registry.py'
CHANGE = f'`{TOOL} apply sheet.json`'
HEADINGS = {'releases': '릴리스와 인용문', 'links': '자료 주소'}
TIME = '점검 시각: '
SHOWN, SHOWN_ADDRESSES, SHOWN_NEW = 20, 40, 10
# A link to one of these leaves a "mentioned" note in the other repository.
CROSS_REFERENCE = re.compile(r'https?://(?:www\.)?github\.com/[^/]+/[^/]+/(?:issues|pull|discussions|commit)/', re.I)


class Row(NamedTuple):
    key: str  # what makes this the same finding tomorrow
    text: str
    group: str = ''


class Block(NamedTuple):
    title: str
    todo: str
    rows: list
    shown: int = SHOWN


# --- text that came from documents or addresses -------------------------------

def code(text, length=160):
    """Foreign text as a code span: no mention, issue number, HTML or image works inside one."""
    plain = ''.join(' ' if char.isspace() else char for char in str(text)
                    if char.isspace() or unicodedata.category(char)[0] != 'C')
    plain = ' '.join(plain.replace('`', "'").split())
    if len(plain) > length:
        plain = plain[:length] + '…(줄임)'
    return f'`{plain}`' if plain else '(빈 글)'


def command(*words):
    """A line to copy into a shell. An id comes from a document, so it is quoted, and a very long one is left out."""
    line = f'{TOOL} {shlex.join(words)}'
    return code(line, 400) if len(line) <= 400 and line.isprintable() and '`' not in line else f'`{TOOL} --help`'


def open_card(key):
    return ' · ' + command('open', key, '--out', 'sheet.json') if key else ''


def link(label, url):
    """A link, or nothing when following it is not harmless."""
    target = quote(str(url), safe='%/:?#&=+,;~!$*')
    if not target.startswith('https://') or len(target) > 300 or CROSS_REFERENCE.match(target):
        return ''
    return f' [{label}]({target})'


# --- what the two checks found ------------------------------------------------

def problem_row(plugin, problem):
    kind = problem['kind']
    key, where = f'{kind} {plugin}', f'{code(plugin)}: '
    if kind == 'failed':
        code_number = f" (HTTP {int(problem['httpStatus'])})" if 'httpStatus' in problem else ''
        return Row(key, where + f'릴리스나 문서를 읽지 못했습니다{code_number}. '
                   '다음 점검에서도 나오면 실행 기록을 열어 원인을 봅니다.')
    if kind == 'retag_or_rollback':
        return Row(f"{key} {problem['version']} {problem['commit']}", where + f"최신 릴리스({code(problem['version'])})가 "
                   '기록보다 옛 번호이거나 같은 번호로 다시 나왔습니다. 그 저장소의 릴리스 목록이 맞는지 확인합니다.')
    if kind == 'invalid':
        return Row(f"{key} {problem['version']}", where + f"새 릴리스({code(problem['version'])})를 반영하면 자료가 규칙에 어긋납니다"
                   f" ({code(problem['detail'])}). 그 자료를 꺼내 고친 뒤 {CHANGE}으로 넣습니다{open_card(problem.get('id'))}")
    return Row(key, where + f'처음 보는 문제입니다 ({code(kind)}). 실행 기록을 열어 봅니다.')


def release_blocks(report):
    releases, quotations = [], []
    for plugin, state in report['repositories'].items():
        for problem in state['problems']:
            if problem['kind'] == 'quotation_missing':
                place = problem['url'].split('/blob/')[-1].partition('/')[2]
                quotations.append(Row(f"quotation {problem['url']}", code(place) + link('문서 열기', problem['url']) + open_card(problem.get('id')), plugin))
            else:
                releases.append(problem_row(plugin, problem))
    addresses = []
    for row in report['unregistered']:
        known = ' (카드는 있지만 이 저장소에서 쓴 기록이 없습니다)' if row['reason'] == 'new_use' else ''
        addresses.append(Row(f"address {row['plugin']} {row['key']}", code(row['raw']) + known
                             + link('나온 곳', row['url']), row['plugin']))
    return [
        Block('릴리스를 따라가지 못한 저장소', '각 줄 끝에 적은 일을 합니다.', releases),
        Block('문서와 더는 맞지 않는 인용문', f'문서를 열어 지금 문장을 확인합니다. 줄 끝의 명령으로 카드를 꺼내 sheet.json의 인용문과 줄 번호를 고치고 {CHANGE}으로 넣습니다.', quotations),
        Block('저장소에는 있는데 목록에 없는 주소와 번호', f'나온 곳을 열어 자료인지 봅니다. `{TOOL} scan --out sheet.json`으로 초안을 만들어 채우고 {CHANGE}으로 넣습니다. '
              '카드로 둘 자료가 아니면 작업표에 reason만 적습니다.', addresses, SHOWN_ADDRESSES),
    ]


def link_blocks(report):
    def rows(name, card):
        found = []
        for row in report[name]:
            repair = command('gone', row['id'], str(row['http'])) if card else command('back', row['id'])
            users = ', '.join(map(code, row['plugins']))
            found.append(Row(f"{name} {row['id']}", f"{code(row['title'], 80)}: {code(row['url'])}" + link('주소 열기', row['url'])
                             + (link('카드', f"{ATLAS}?view=sources&source={quote(row['id'], safe='')}") if card else '')
                             + (f' · 쓰는 저장소 {users}' if users else '') + f' · {repair}'))
        return found

    unasked = []
    if report['status'] == 'incomplete':
        # No numbers here: they differ every time and would look like a change.
        unasked = [Row('incomplete', '묻지 못했거나 답을 받지 못한 주소가 많아 결과를 다 믿을 수 없습니다.')]
    return [
        Block('주소를 다 확인하지 못했습니다', '실행 기록의 요약에서 개수를 보고, 다음 점검에서도 그러면 `scripts/check_links.py`의 시간 한도를 봅니다.', unasked),
        Block('없어진 주소 (404 또는 410)', f'새 주소를 찾으면 `{TOOL} open ID --out sheet.json`으로 카드를 꺼내 고치고 {CHANGE}으로 넣습니다. '
              '찾지 못하면 줄 끝의 명령으로 카드를 내립니다.', rows('missing', card=True)),
        Block('없어졌다가 다시 열리는 주소', '열어서 같은 자료인지 보고, 맞으면 줄 끝의 명령으로 카드를 되돌립니다.', rows('back', card=False)),
    ]


BLOCKS = {'releases': release_blocks, 'links': link_blocks}


def stranded_block(branches):
    """An update that passed its checks is merged and its branch deleted, so a branch that is still there failed."""
    return Block('반영되지 못한 자동 갱신', '실행 기록에서 실패한 검사를 보고 고칩니다. 다음 갱신이 성공하면 이 가지는 필요 없으니 지웁니다.',
                 [Row(f'stranded {name}', code(name) + link('실행 기록', f'{REPOSITORY}/actions?query=branch%3A{name}')) for name in branches])


def deployment_block(runs):
    """The last finished run of pages.yml on main, newest first, when readers may not see what main holds."""
    done = [row for row in runs if row['status'] == 'completed']
    # A waiting run is cancelled when a newer one takes its place. That is no failure.
    last = next((row for row in done if row['conclusion'] != 'cancelled' or row is runs[0]), None)
    failed = [last] if last and last['conclusion'] != 'success' else []
    return Block('실패한 배포', '실행 기록에서 실패한 작업을 보고 고친 뒤 다시 돌립니다. 다음 배포가 성공하면 이 항목은 없어집니다.',
                 # Without the date in the key, so that one lasting failure is told once.
                 [Row('deployment', f"main의 마지막 배포가 끝까지 되지 않았습니다 ({code(row['conclusion'])}, {code(row['createdAt'][:16].replace('T', ' '))} UTC, {code(row['event'])})"
                      + link('실행 기록', row['url'])) for row in failed])


def summary(name, report):
    """One line with the numbers, for the job summary only."""
    if name == 'releases':
        newer = sum(state['from'] != state['to'] for state in report['repositories'].values())
        return (f"저장소 {len(report['repositories'])}곳의 인용문 {report['quotations']['checked']}개를 확인했습니다. "
                f'새 릴리스가 나온 곳은 {newer}곳입니다.')
    counts = report['counts']
    return (f"주소 {counts['total']}개를 확인했습니다. 없어진 곳 {counts['missing']}개, 다시 열린 곳 {counts['back']}개, "
            f"영구히 옮겨 간 곳 {counts['moved']}개, 답을 받지 못한 곳 {counts['unanswered']}개, 묻지 못한 곳 {counts['skipped']}개입니다.")


def read_findings(name, path, unfinished):
    """(blocks, time of the check, summary line). A report that cannot be read is a finding itself."""
    try:
        report = json.loads(path.read_text(encoding='utf-8'))
        blocks, checked_at, line = BLOCKS[name](report), report['checkedAt'][:16].replace('T', ' '), summary(name, report)
        unfinished = unfinished or report['status'] == 'error'
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        blocks, checked_at, line, unfinished = [], f'{datetime.now(timezone.utc):%Y-%m-%d %H:%M}', '점검 기록 파일을 읽지 못했습니다.', True
    if unfinished:
        blocks.insert(0, Block('점검이 끝까지 돌지 않았습니다', '실행 기록을 열어 실패한 단계를 보고, 고친 뒤 Actions에서 다시 돌립니다.',
                               [Row('unfinished', '아래에 다른 내용이 있어도 전부가 아닐 수 있습니다.')]))
    return [block for block in blocks if block.rows], checked_at, line


# --- the text of the issue ----------------------------------------------------

def fingerprint(row):
    return hashlib.sha256(row.key.encode()).hexdigest()[:8]


def render_block(block):
    lines = [f'### {block.title}: {len(block.rows)}건', '', f'할 일: {block.todo}', '']
    left = block.shown
    for group in dict.fromkeys(row.group for row in block.rows):
        rows = [row for row in block.rows if row.group == group]
        if group:
            lines += [f'{code(group)} {len(rows)}건', '']
        lines += [*(f'- {row.text}' for row in rows[:left]), '']
        left -= min(left, len(rows))
    if len(block.rows) > block.shown:
        lines += [f'모두 {len(block.rows)}건 가운데 {block.shown}건만 보입니다. 나머지는 실행 기록에 붙은 점검 기록 파일에 있습니다.']
    return '\n'.join(lines).strip()


def render_section(name, blocks, checked_at, run_url):
    parts = [f'<!-- {name}:start -->\n## {HEADINGS[name]}']
    parts += [render_block(block) for block in blocks] or ['사람이 볼 것이 없습니다.']
    # The time and the run change every day, so they stay on one line that comparisons leave out.
    parts.append(f'{TIME}{code(checked_at)} UTC{link("실행 기록", run_url)}')
    known = sorted({fingerprint(row) for block in blocks for row in block.rows})
    parts.append(' '.join([f'<!-- {name}:items', *known, '-->']) + f'\n<!-- {name}:end -->')
    return '\n\n'.join(parts)


def kept_section(name, body):
    found = re.search(rf'^<!-- {name}:start -->$.*?^<!-- {name}:end -->$', body, re.M | re.S)
    return found.group() if found else f'<!-- {name}:start -->\n## {HEADINGS[name]}\n\n아직 점검하지 않았습니다.\n<!-- {name}:end -->'


def known_items(body):
    return {item for name in HEADINGS
            for line in re.findall(rf'^<!-- {name}:items(.*)-->$', kept_section(name, body), re.M) for item in line.split()}


def render_body(sections, duplicates):
    head = [MARKER, f'[Reference Atlas]({ATLAS})는 공개 저장소들이 문서에서 인용한 자료를 한 건에 카드 한 장씩 모은 목록입니다. 자동 점검이 스스로 풀지 못한 것을 여기에 적습니다. '
            '각 항목의 "할 일"을 마치면 다음 점검이 목록을 고치고, 남은 것이 없으면 이 이슈를 닫습니다. 문제가 남은 채 닫으면 다시 열립니다.']
    if duplicates:
        numbers = ', '.join(f'#{number}' for number in duplicates)
        head.append(f'같은 점검 이슈가 더 열려 있습니다 ({numbers}). 가장 오래된 이 이슈만 고치므로 나머지는 닫아 주십시오.')
    return '\n\n'.join([*head, *sections])


def without_time(body):
    return re.sub(rf'^{TIME}.*$', '', body, flags=re.M)


# --- GitHub -------------------------------------------------------------------

def github(repository, token):
    """send(method, path, content) -> parsed answer, for one repository."""
    def send(method, path, content=None):
        call = Request(f'https://api.github.com/repos/{repository}{path}', method=method,
                       data=None if content is None else json.dumps(content).encode(),
                       headers={'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json',
                                'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'ReferenceAtlas/2'})
        with urlopen(call, timeout=30) as response:
            return json.load(response)
    return send


def our_issues(send):
    """Oldest first. The label alone could sit on somebody else's issue, so the marker must be there too."""
    rows = send('GET', f'/issues?labels={LABEL}&state=all&sort=created&direction=asc&per_page=100')
    return [row for row in rows if 'pull_request' not in row and MARKER in (row['body'] or '')]


def create_issue(send, body):
    try:
        send('POST', '/labels', {'name': LABEL, 'color': 'c5f82a', 'description': '자동 점검이 찾은 것'})
    except HTTPError as error:
        error.close()
        if error.code != 422:  # 422: the label exists
            raise
    return send('POST', '/issues', {'title': TITLE, 'body': body, 'labels': [LABEL]})['number']


def settle(send, name, section, blocks):
    """Bring the issue in line with what was found. Returns one line saying what was done."""
    issues = our_issues(send)
    still_open = [row for row in issues if row['state'] == 'open']
    issue = next(iter(still_open or issues), None)
    before = (issue['body'] if issue else '').replace('\r\n', '\n')
    sections = [section if other == name else kept_section(other, before) for other in HEADINGS]
    duplicates = [row['number'] for row in still_open[1:]]
    body = render_body(sections, duplicates)
    if not known_items(body) and not still_open:
        return '사람이 볼 것이 없어 이슈를 열지 않았습니다.'
    if not issue:
        return f'이슈를 새로 열었습니다 (#{create_issue(send, body)}).'

    number, path = issue['number'], f"/issues/{issue['number']}"
    also = f" 같은 이슈가 {len(duplicates)}개 더 열려 있어 가장 오래된 것을 씁니다." if duplicates else ''
    # Comments go first: if the second request fails, the next run repeats a comment instead of losing it.
    if not known_items(body):
        send('POST', f'{path}/comments', {'body': '두 점검 모두 사람이 볼 것이 남지 않아 이슈를 닫습니다.'})
        send('PATCH', path, {'body': body, 'state': 'closed', 'state_reason': 'completed'})
        return f'이슈를 닫았습니다 (#{number}).{also}'
    old = known_items(before)
    new = [f'- {block.title}: {row.text}' for block in blocks for row in block.rows if fingerprint(row) not in old]
    news = [f'새로 찾은 것이 {len(new)}건 있습니다.', *new[:SHOWN_NEW]] if new else []
    if len(new) > SHOWN_NEW:
        news.append(f'- 이 밖에 {len(new) - SHOWN_NEW}건이 더 있습니다. 위 본문에서 봅니다.')
    if not still_open:
        news.insert(0, '사람이 볼 것이 있어 이슈를 다시 엽니다.\n')
    if news:
        send('POST', f'{path}/comments', {'body': '\n'.join(news)})
    if not still_open or without_time(body) != without_time(before):
        send('PATCH', path, {'body': body, 'state': 'open'})
        return f"이슈를 {'고쳤습니다' if still_open else '다시 열었습니다'} (#{number}).{also}"
    return f'이슈에 적힌 것과 달라진 것이 없습니다 (#{number}).{also}'


def main(argv=None, connect=github):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--releases', type=Path, metavar='REPORT', help='report of sync_releases.py')
    source.add_argument('--links', type=Path, metavar='REPORT', help='report of check_links.py')
    parser.add_argument('--stranded', type=Path, metavar='LIST', help='file naming the refresh branches that never reached main, one per line')
    parser.add_argument('--deployments', type=Path, metavar='LIST', help='the last runs of pages.yml on main, from "gh run list --json"')
    parser.add_argument('--run-url', default='', help='address of the workflow run')
    parser.add_argument('--unfinished', action='store_true', help='an earlier step of the run failed, so the report may not be the whole story')
    parser.add_argument('--dry-run', action='store_true', help='only print the section, without asking or changing GitHub')
    args = parser.parse_args(argv)
    name = 'releases' if args.releases else 'links'
    blocks, checked_at, line = read_findings(name, args.releases or args.links, args.unfinished)
    stranded = args.stranded.read_text(encoding='utf-8').split() if args.stranded else []
    if stranded:
        blocks.insert(0, stranded_block(stranded))
    if args.deployments:
        blocks = [block for block in [deployment_block(json.loads(args.deployments.read_text(encoding='utf-8')))] if block.rows] + blocks
    section = render_section(name, blocks, checked_at, args.run_url)
    if args.dry_run:
        done = '시험 실행이라 이슈는 건드리지 않았습니다.'
    else:
        try:
            done = settle(connect(os.environ['GITHUB_REPOSITORY'], os.environ['GH_TOKEN']), name, section, blocks)
        except (HTTPError, URLError, TimeoutError, KeyError) as error:
            # Only the kind of trouble: the text could repeat the request.
            detail = type(error).__name__
            if isinstance(error, HTTPError):
                error.close()
                detail = f'HTTP {error.code}'
            print(f'이슈를 고치지 못했습니다 ({detail}).', file=sys.stderr)
            return 1
    print(f'{line} {done}\n\n{section}')
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
