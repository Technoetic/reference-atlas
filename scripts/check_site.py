#!/usr/bin/env python3
"""Look at the published site after a deployment: is it the build we made, and is it whole?

Every script, style and data file is compared with the hash the build wrote down, pictures by sample.
Exit codes: 0 all well, 1 something is wrong or the new build did not appear in time.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import html
import json
import sys
import time
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from reference_identity import source_slug

SITE = 'https://technoetic.github.io/reference-atlas/'
PICTURES = ('.webp', '.png', '.jpg')
SAMPLE = 20
PAUSE = 10


def fetch(path):
    """(status, body) of one address on the site, past every cache."""
    request = Request(f'{SITE}{quote(path)}?_at={time.time_ns()}', headers={'Cache-Control': 'no-cache', 'User-Agent': 'ReferenceAtlas/3'})
    try:
        with urlopen(request, timeout=30) as response:
            return response.status, response.read()
    except HTTPError as error:
        error.close()
        return error.code, b''
    except OSError as error:
        return type(error).__name__, b''


def some(names, most):
    """At most `most` names, spread evenly and the same ones every time."""
    names = sorted(names)
    step = max(1, -(-len(names) // most))
    return names[::step]


def wait_for(build, look, wait, clock=time):
    """True once the site names this build."""
    end = clock.monotonic() + wait
    while True:
        status, body = look('version.json')
        if status == 200 and f'"{build}"'.encode() in body:
            return True
        if clock.monotonic() >= end:
            return False
        clock.sleep(PAUSE)


def problems(build, look):
    """What a reader would run into, one line each."""
    status, body = look('deployment-manifest.json')
    if status != 200:
        return [f'deployment-manifest.json: {status}']
    manifest = json.loads(body)
    if manifest['buildId'] != build:
        return [f"deployment-manifest.json belongs to build {manifest['buildId']}"]
    files = manifest['files']
    pictures = [name for name in files if name.endswith(PICTURES)]
    wanted = {name: files[name]['sha256'] for name in [*files.keys() - set(pictures), *some(pictures, SAMPLE)]}

    def compare(name):
        status, body = look(name)
        if status != 200:
            return f'{name}: {status}'
        return None if hashlib.sha256(body).hexdigest() == wanted[name] else f'{name}: differs from the build'

    def open_page(source):
        path = f"s/{source_slug(source['id'])}/"
        status, body = look(path)
        if status != 200:
            return f'{path}: {status}'
        return None if html.escape(source['title'], quote=False).encode() in body.replace(b'&quot;', b'"').replace(b'&#39;', b"'") else f'{path}: does not name its source'

    status, body = look('data/catalog.json')
    sources = {source['id']: source for source in json.loads(body)['sources']} if status == 200 else {}
    with ThreadPoolExecutor(8) as pool:
        found = [*pool.map(compare, sorted(wanted)), *pool.map(open_page, [sources[name] for name in some(sources, 5)])]
    if look('assets/no-such-file.mjs')[0] != 404:
        found.append('assets/no-such-file.mjs: a missing file does not answer 404')
    return [line for line in found if line]


def main(argv=None, look=fetch, clock=time):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--build', required=True, metavar='ID', help='buildId in dist/version.json of the deployed build')
    parser.add_argument('--wait', type=int, default=300, metavar='SECONDS', help='how long the new build may take to appear (default: 300)')
    args = parser.parse_args(argv)
    if not wait_for(args.build, look, args.wait, clock):
        print(f'The site does not show build {args.build} after {args.wait} seconds.')
        return 1
    found = problems(args.build, look)
    print('\n'.join(found) if found else f'The site shows build {args.build}, whole.')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
