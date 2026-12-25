"""Read the public files of a cited repository at one commit.

Everything stays in memory: nothing from these archives is written to disk or executed.
"""
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from catalog_rules import COMMIT, version_of
from reference_identity import OWNER, PLUGINS, repository

ARCHIVE_LIMIT, TOTAL_LIMIT, FILE_LIMIT = 48 << 20, 192 << 20, 8 << 20
ATTEMPTS = 3


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(host, path, limit):
    """GET one public GitHub address. The token goes to api.github.com only."""
    headers = {'User-Agent': 'ReferenceAtlas/3'}
    if host == 'api.github.com' and os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with build_opener(_NoRedirect()).open(Request(f'https://{host}/{path}', headers=headers), timeout=40) as response:
                data = response.read(limit + 1)
            break
        except HTTPError as error:
            error.close()
            if error.code not in (502, 503, 504) or attempt == ATTEMPTS:
                raise
            time.sleep(2 ** attempt)
    if len(data) > limit:
        raise ValueError('response too large')
    return data


def latest(plugin, fetch=fetch):
    """The newest stable release and the commit its tag leads to."""
    def api(endpoint):
        return json.loads(fetch('api.github.com', f'repos/{OWNER}/{repository(plugin)}/{endpoint}', 4 << 20))

    release = api('releases/latest')
    tag = release['tag_name']
    if release['draft'] or release['prerelease'] or not version_of(tag):
        raise ValueError('the latest release is not a stable version')
    target = api(f'git/ref/tags/{tag}')['object']
    if target['type'] == 'tag' and COMMIT.fullmatch(target['sha']):
        target = api(f"git/tags/{target['sha']}")['object']
    if target['type'] != 'commit' or not COMMIT.fullmatch(target['sha']):
        raise ValueError('the release tag does not lead to a commit')
    return {'version': tag, 'commit': target['sha'], 'url': f"https://github.com/{OWNER}/{repository(plugin)}/tree/{target['sha']}"}


def blob(plugin, commit, file, line):
    """The address of one line in one version of a file."""
    return f'https://github.com/{OWNER}/{repository(plugin)}/blob/{commit}/{file}#L{line}'


def _text_files(archive, folder):
    """{file: lines} for every UTF-8 file in a tar archive whose single top folder is `folder`."""
    files, budget = {}, TOTAL_LIMIT
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r|*') as tar:
        for member in tar:
            budget -= member.size
            if budget < 0:
                raise ValueError('archive too large')
            if not member.isfile() or member.size > FILE_LIMIT:
                continue
            top, _, name = member.name.partition('/')
            if top.casefold() != folder.casefold() or not name or name in files:
                raise ValueError('unexpected file in archive')
            try:
                text = tar.extractfile(member).read().decode('utf-8-sig')
            except UnicodeDecodeError:
                continue
            if '\0' not in text:
                # Split the way GitHub numbers lines; splitlines() also breaks on form feeds and the like.
                files[name] = re.split('\r\n|\n|\r', text)
    if not files:
        raise ValueError('empty archive')
    return files


class Documents:
    """The text files of the cited repositories, read once per commit.

    `checkouts` is a folder that holds a clone of each repository; without it the archives come from GitHub.
    """

    def __init__(self, checkouts=None, fetch=fetch):
        self._checkouts = Path(checkouts) if checkouts else None
        self._fetch = fetch
        self._read = {}

    def at(self, plugin, commit):
        if plugin not in PLUGINS or not COMMIT.fullmatch(commit):
            raise ValueError('unexpected repository or commit')
        if (plugin, commit) not in self._read:
            folder = f'{repository(plugin)}-{commit}'
            self._read[plugin, commit] = _text_files(self._archive(repository(plugin), commit, folder), folder)
        return self._read[plugin, commit]

    def _archive(self, slug, commit, folder):
        if not self._checkouts:
            return self._fetch('codeload.github.com', f'{OWNER}/{slug}/tar.gz/{commit}', ARCHIVE_LIMIT)
        command = ['git', '-C', str(self._checkouts / slug), '-c', 'core.autocrlf=false', 'archive', '--format=tar', f'--prefix={folder}/', commit]
        return subprocess.run(command, capture_output=True, check=True).stdout
