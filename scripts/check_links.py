#!/usr/bin/env python3
"""Ask every source address of the catalogue whether it still answers.

Only those addresses are requested: no redirect is followed and no other field is read as a link.
Exit codes: 0 all well, 2 the check itself failed, 3 a link is missing or back, 4 too little was asked or answered.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import http.client
import ipaddress
import json
from pathlib import Path
import re
import socket
import ssl
import sys
import time
from urllib.parse import parse_qsl, urljoin, urlsplit, urlunsplit

from catalog_rules import validate_catalog

ROOT = Path(__file__).resolve().parents[1]
# Seconds for one whole exchange with a host, not for every read.
TIMEOUT = 15
RUN_BUDGET = 20 * 60
HOSTS_AT_ONCE = 8
PAUSE = 1
LONGER_PAUSES = {'arxiv.org': 3}
CONFIRM_PAUSE = 30
# How often a host may say "too many requests" before each address that is left gets one try only.
REFUSALS = 3
# Some hosts never answer a program. When more than one address in this many is silent, a large host or the network
# here has failed, and the run says little.
SILENT_ONE_IN = 10
GONE = (404, 410)
STATUSES = ('ok', 'moved', 'redirected', 'missing', 'back', 'gone', 'unanswered', 'skipped')
EXIT_CODES = {'ok': 0, 'attention': 3, 'incomplete': 4}
# Looks public, but inside an Azure machine, where the runners of GitHub live, it is the platform itself.
AZURE = ipaddress.ip_address('168.63.129.16')
DOMAIN = re.compile(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}')
SECRET_NAME = re.compile(r'token|signature|secret|passw|credential|api-?key|access-?key|x-(?:amz|goog)-'
                         r'|(?:^|-)(?:key|sig|auth|expires|policy)(?:-|$)', re.I)


class UnsafeAddress(ValueError):
    """A destination outside the public HTTPS policy."""


class NoTimeLeft(Exception):
    """The run ended before this address got its turn."""


class HostBusy(Exception):
    """The host keeps saying "too many requests"."""


def destination(url):
    """(host, path with query) of an address the check may ask."""
    if not url or len(url) > 8192 or re.search(r'[^\x21-\x7e]|\\', url):
        raise UnsafeAddress()
    parts = urlsplit(url)
    host = parts.hostname or ''
    if (parts.scheme != 'https' or len(host) > 253 or not DOMAIN.fullmatch(host)
            or host.endswith(('.local', '.localhost', '.internal', '.home.arpa', '.onion'))
            or parts.netloc.lower() not in {host, host + ':443'}
            or parts.path.startswith('//')):
        raise UnsafeAddress()
    names = [name for name, _ in parse_qsl(parts.query.replace(';', '&'), keep_blank_values=True)]
    if any(SECRET_NAME.search(name.replace('_', '-')) for name in names):
        raise UnsafeAddress()
    return host, urlunsplit(('', '', parts.path or '/', parts.query, ''))


def public_endpoint(host):
    # Resolve once, reject mixed public/private answers and connect to that exact
    # numeric endpoint. A trailing dot prevents local search-suffix expansion.
    records = socket.getaddrinfo(host + '.', 443, type=socket.SOCK_STREAM)
    if not records:
        raise socket.gaierror()
    for family, _, _, _, address in records:
        ip = ipaddress.ip_address(address[0])
        if (family not in (socket.AF_INET, socket.AF_INET6) or not ip.is_global or ip == AZURE
                or ip.is_multicast or ip.is_reserved or ip.is_loopback or ip.is_link_local
                or (ip.version == 6 and (ip.ipv4_mapped or ip.sixtofour or ip.teredo or ip.is_site_local))):
            raise UnsafeAddress()
    family, _, _, _, address = min(records, key=lambda item: item[0] != socket.AF_INET)
    return family, address


class Hurried:
    """All reads of a socket share the time up to `end`, so a server cannot hold us with one byte every few seconds."""

    def recv_into(self, *args):
        left = self.end - time.monotonic()
        if left <= 0:
            raise TimeoutError('the whole exchange took too long')
        self.settimeout(left)
        return super().recv_into(*args)


class HurriedTLS(Hurried, ssl.SSLSocket):
    pass


class PublicHTTPS(http.client.HTTPSConnection):
    """A connection to a public address only. `timeout` is for the whole exchange."""

    def connect(self):
        end = time.monotonic() + self.timeout
        family, address = public_endpoint(self.host)
        self._context.sslsocket_class = HurriedTLS
        with socket.socket(family, socket.SOCK_STREAM) as stream:
            stream.settimeout(self.timeout)
            stream.connect(address)
            self.sock = self._context.wrap_socket(stream, server_hostname=self.host)
            self.sock.end = end


def request(host, target, method):
    """(status code, Location, Retry-After). No proxies, cookies, credentials or body reads."""
    connection = PublicHTTPS(host, timeout=TIMEOUT, context=ssl.create_default_context())
    try:
        connection.request(method, target, headers={
            'User-Agent': 'ReferenceAtlas/2 (+https://github.com/Technoetic/reference-atlas)',
            'Connection': 'close',
        })
        with connection.getresponse() as response:
            return response.status, response.getheader('Location'), response.getheader('Retry-After')
    finally:
        connection.close()


def pause_of(host):
    return LONGER_PAUSES.get(host, PAUSE)


class Line:
    """The only line to one host: one request at a time, with a pause between them."""

    def __init__(self, host, deadline, send, clock):
        self.host, self.deadline, self.send, self.clock = host, deadline, send, clock
        self.earliest = 0
        self.refusals = 0

    def rest(self, seconds):
        self.earliest = max(self.earliest, self.clock.monotonic() + seconds)

    def ask(self, target, method):
        while True:
            now = self.clock.monotonic()
            if max(now, self.earliest) >= self.deadline:
                raise NoTimeLeft()
            if self.earliest > now:
                self.clock.sleep(self.earliest - now)
            self.rest(pause_of(self.host))
            code, location, retry_after = self.send(self.host, target, method)
            if code != 429 and not (code == 503 and retry_after):
                return code, location
            self.refusals += 1
            if self.refusals > REFUSALS:
                raise HostBusy()
            self.rest(int(retry_after) if re.fullmatch(r'\d{1,5}', retry_after or '') else 60)


def describe(line, target, code, location):
    if 200 <= code < 300:
        return {'status': 'ok', 'http': code}
    if code in GONE:
        return {'status': 'missing', 'http': code}
    if code in (302, 303, 307) and location:
        return {'status': 'redirected', 'http': code}
    if code in (301, 308) and location:
        answer = {'status': 'moved', 'http': code}
        try:
            new = urljoin(f'https://{line.host}{target}', location)
            destination(new)
            answer['to'] = new
        except ValueError:
            pass  # Never repeat an address the policy refuses.
        return answer
    return {'status': 'unanswered', 'http': code}


def look(line, target, methods):
    try:
        for method in methods:
            code, location = line.ask(target, method)
            if code < 400 or code in GONE:
                break
        return describe(line, target, code, location)
    except NoTimeLeft:
        return {'status': 'skipped', 'reason': 'time_budget'}
    except HostBusy:
        return {'status': 'unanswered', 'reason': 'host_busy'}
    except UnsafeAddress:
        return {'status': 'unanswered', 'reason': 'private_address'}
    except TimeoutError:
        return {'status': 'unanswered', 'reason': 'timeout'}
    except ssl.SSLError:
        return {'status': 'unanswered', 'reason': 'tls'}
    except socket.gaierror:
        return {'status': 'unanswered', 'reason': 'dns'}
    except (OSError, http.client.HTTPException):
        return {'status': 'unanswered', 'reason': 'connection'}


def visit(line, targets):
    """{target: answer} for one host. What looks gone is asked again, later and with GET."""
    answers = {target: look(line, target, ('HEAD', 'GET')) for target in targets}
    doubtful = [target for target, answer in answers.items() if answer['status'] == 'missing']
    line.rest(CONFIRM_PAUSE)
    for target in doubtful:
        answers[target] = look(line, target, ('GET',))
    return answers


def ask_all(urls, send, clock):
    """{url: answer}. Hosts are visited side by side, the ones that take longest first."""
    places, targets = {}, {}
    for url in urls:
        try:
            host, target = places[url] = destination(url)
            targets.setdefault(host, {})[target] = None
        except ValueError:
            continue
    deadline = clock.monotonic() + RUN_BUDGET
    hosts = sorted(targets, key=lambda host: len(targets[host]) * pause_of(host), reverse=True)
    with ThreadPoolExecutor(HOSTS_AT_ONCE) as pool:
        visits = pool.map(lambda host: visit(Line(host, deadline, send, clock), targets[host]), hosts)
        answers = dict(zip(hosts, visits))
    refused = {'status': 'skipped', 'reason': 'address_not_allowed'}
    return {url: answers[places[url][0]][places[url][1]] if url in places else refused for url in urls}


def audit(catalog, excluded, limit, send, clock):
    """The report. `excluded` lists sources withheld because their address was gone."""
    published = [source for source in catalog['sources'] if source.get('url')]
    sources = (published + excluded)[:limit]
    answers = ask_all([source['url'] for source in sources], send, clock)
    results, lists = [], {'missing': [], 'back': [], 'moved': [], 'unanswered': []}
    for at, source in enumerate(sources):
        answer = dict(answers[source['url']])
        if at >= len(published):
            answer['status'] = {'ok': 'back', 'missing': 'gone'}.get(answer['status'], answer['status'])
        results.append({'id': source['id'], 'url': source['url'], **answer})
        if answer['status'] in lists:
            detail = {name: value for name, value in answer.items() if name != 'status'}
            plugins = [use['plugin'] for use in source.get('uses', [])]
            lists[answer['status']].append({'id': source['id'], 'title': source['title'], 'url': source['url'],
                                            **detail, 'plugins': plugins})
    found = Counter(row['status'] for row in results)
    if found['skipped'] or found['unanswered'] * SILENT_ONE_IN > len(results):
        status = 'incomplete'
    else:
        status = 'attention' if lists['missing'] or lists['back'] else 'ok'
    return {'schemaVersion': 1, 'checkedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'status': status,
            'counts': {'total': len(results), **{name: found[name] for name in STATUSES}}, **lists, 'results': results}


def positive(text):
    number = int(text)
    if number < 1:
        raise ValueError()
    return number


def main(argv=None, root=ROOT, send=request, clock=time):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--report', type=Path, required=True, help='where to write the JSON report')
    parser.add_argument('--limit', type=positive, help='only ask the first N addresses')
    args = parser.parse_args(argv)
    try:
        if args.report.resolve().is_relative_to((root / 'data').resolve()):
            raise ValueError('the report must not replace catalogue data')
        catalog = validate_catalog(json.loads((root / 'data/catalog.json').read_text(encoding='utf-8')))
        excluded = json.loads((root / 'data/excluded-sources.json').read_text(encoding='utf-8'))['sources']
        report = audit(catalog, excluded, args.limit, send, clock)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f'Link check failed ({type(error).__name__})', file=sys.stderr)
        return 2
    print(json.dumps({name: report[name] for name in ('status', 'counts')}))
    return EXIT_CODES[report['status']]


if __name__ == '__main__':
    raise SystemExit(main())
