#!/usr/bin/env python3
"""Check stable public releases and move only independently verifiable citations.

With no flags this prints a read-only JSON report. --check exits 3 for drift.
--apply writes the registry and both exports only for an unambiguous update.
Unknown identifiers, changed tags and unresolved excerpts require human review.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import re
import tarfile
import tempfile
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from build_catalog import ROOT, build, excluded_ids, merge_sources
from reference_identity import PLUGINS, canonical_key, repository, validate_catalog

VERSION = re.compile(r"v([0-9]+)\.([0-9]+)\.([0-9]+)")
COMMIT = re.compile(r"[0-9a-f]{40}")
IDENTIFIER = re.compile(
    r"https?://[^\s<>\x60\"'\]\[()]+|(?:arxiv:\s*\d{4}\.\d{4,5}(?:v\d+)?)|"
    r"(?:\bdoi:\s*|\b)10\.\d{4,9}/[^\s\x60\],]+", re.I
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(host, path, limit):
    headers = {"User-Agent": "ReferenceAtlas/2"}
    if host == "api.github.com" and os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    request = Request(f"https://{host}/{path}", headers=headers)
    for attempt in range(3):
        try:
            with build_opener(NoRedirect()).open(request, timeout=40) as response:
                data = response.read(limit + 1)
            break
        except HTTPError as error:
            error.close()
            if error.code not in (502, 503, 504) or attempt == 2:
                raise
            time.sleep(2 ** attempt)
    if len(data) > limit:
        raise ValueError("response too large")
    return data


def latest(plugin):
    repo = repository(plugin)

    def api(endpoint):
        data = fetch("api.github.com", f"repos/Technoetic/{repo}/{endpoint}", 4 << 20)
        return json.loads(data)

    release = api("releases/latest")
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not VERSION.fullmatch(tag):
        raise ValueError("unstable tag")
    commit = api(f"git/ref/tags/{tag}")["object"]
    if commit["type"] == "tag" and COMMIT.fullmatch(commit["sha"]):
        commit = api("git/tags/" + commit["sha"])["object"]
    if commit["type"] != "commit" or not COMMIT.fullmatch(commit["sha"]):
        raise ValueError("unresolved tag")
    sha = commit["sha"]
    return {"version": tag, "commit": sha, "url": f"https://github.com/Technoetic/{repo}/tree/{sha}"}


def documents(plugin, sha, required):
    """Read regular UTF-8 documents in memory. Never extract or execute repository content."""
    if plugin not in PLUGINS or not COMMIT.fullmatch(sha):
        raise ValueError("unexpected repository or revision")
    repo = repository(plugin)
    data = fetch("codeload.github.com", f"Technoetic/{repo}/tar.gz/{sha}", 48 << 20)
    result = {}
    budget = 192 << 20
    with tarfile.open(fileobj=io.BytesIO(data), mode="r|gz") as tar:
        for member in tar:
            budget -= member.size
            if budget < 0:
                raise ValueError("archive size limit")
            root, _, name = member.name.partition("/")
            if not member.isfile() or (name not in required and not name.lower().endswith(".md")):
                continue
            if root.casefold() != f"{repo}-{sha}".casefold() or name in result or member.size > (8 << 20):
                raise ValueError("unexpected file in archive")
            result[name] = tar.extractfile(member).read().decode("utf-8-sig").splitlines()
    if not result:
        raise ValueError("empty archive")
    return result


def identifiers(files):
    """Return the first citation site for each explicit identifier in public documentation."""
    locations = {}
    for file, lines in sorted(files.items()):
        if not file.lower().endswith(".md") or file.startswith(("tests/", "antigravity/", "plugins/")):
            continue
        for index, line in enumerate(lines, 1):
            for match in IDENTIFIER.finditer(line):
                raw = match.group().rstrip(".,:;)")
                if raw.lower().startswith("http"):
                    parsed = urlsplit(raw)
                    host = (parsed.hostname or "").lower()
                    path = parsed.path.lower()
                    # Avoid treating badges, internal documentation, RFC 2606 example hosts,
                    # loopback examples and GS1 vocabulary/identifier values as new sources.
                    if host in {"img.shields.io", "example.com", "example.org", "example.net",
                                "example.invalid", "localhost", "127.0.0.1", "::1", "id.gs1.org"} or (
                        host == "github.com" and path.startswith("/technoetic/")
                    ) or (host in {"ref.gs1.org", "gs1.org", "www.gs1.org"}
                          and path.startswith(("/voc/", "/voc", "/cbv/"))):
                        continue
                identity = canonical_key(raw)
                if identity and not identity["key"].startswith("name:"):
                    locations.setdefault(identity["key"], (file, index))
    return locations


def rows(data, plugin):
    for source in data["sources"]:
        for use in source["uses"]:
            if use["plugin"] == plugin:
                yield from use["evidence"]


def normalize(text):
    return " ".join(text.split())


def pin(plugin, sha, file, line):
    return f"https://github.com/Technoetic/{repository(plugin)}/blob/{sha}/{file}#L{line}"


def plan(registry, excluded, release=latest, read=documents):
    data = deepcopy(registry)
    audited = merge_sources(data["sources"])
    validate_catalog({**data, "sources": audited})
    if set(data["snapshots"]) != PLUGINS:
        raise ValueError("unexpected project list")
    changes, review = [], []
    verified = 0
    known = {key: source for source in audited
             for key in [source["id"], *source["keys"]]}
    for plugin, current in data["snapshots"].items():
        target = release(plugin)
        old, new = current["commit"], target["commit"]
        previous = tuple(map(int, VERSION.fullmatch(current["version"]).groups()))
        upcoming = tuple(map(int, VERSION.fullmatch(target["version"]).groups()))
        if current["version"] != target["version"] or old != new:
            changes.append({"plugin": plugin, "from": current["version"], **target})
            if upcoming <= previous:
                review.append({"plugin": plugin, "reason": "retag_or_rollback"})
        required = {r["file"] for r in rows(data, plugin)}
        archives = {}

        def docs(sha):
            if sha not in archives:
                archives[sha] = read(plugin, sha, required)
            return archives[sha]

        if new != old:
            baseline = identifiers(docs(old))
            for key, (file, line) in identifiers(docs(new)).items():
                if key in baseline:
                    continue
                source = known.get(key)
                if source is None:
                    reason = "unregistered"
                elif source["id"] in excluded or source["kind"] == "research-name":
                    reason = "withheld"
                elif not any(use["plugin"] == plugin for use in source["uses"]):
                    reason = "new_use"
                else:
                    continue
                review.append({"plugin": plugin, "reason": reason, "key": key.split("?")[0],
                               "url": pin(plugin, new, file, line)})

        for row in rows(data, plugin):
            file, index = row["file"], row["line"]
            original = row["url"].split("/blob/")[1].split("/")[0]
            lines = docs(original).get(file, [])
            needle = normalize(row["excerpt"]).strip("…").strip()
            if not needle or index > len(lines) or needle not in normalize(lines[index - 1]):
                raise ValueError("unverified baseline citation")
            verified += 1
            if row.get("historical") or old == new:
                continue
            # Stored excerpts are clipped. A source URL can change beyond the
            # visible prefix, so relocate only the entire normalized source line.
            full_line = normalize(lines[index - 1])
            hits = [i for i, line in enumerate(docs(new).get(file, []), 1) if full_line == normalize(line)]
            if len(hits) != 1:
                review.append({"plugin": plugin, "reason": "ambiguous" if hits else "removed",
                               "url": row["url"]})
                continue
            old_url = row["url"]
            row.update(line=hits[0], url=pin(plugin, new, file, hits[0]))
            for source in data["sources"]:
                if source.get("sourceLinkType") == "citation" and source.get("url") == old_url:
                    if old_url not in source["aliases"]:
                        source["aliases"].append(old_url)
                    source["url"] = row["url"]
        current.update(target)

    if not review:
        validate_catalog({**data, "sources": merge_sources(data["sources"])})
    public = [source for source in audited if source["kind"] != "research-name" and source["id"] not in excluded]
    published = sum(len(use["evidence"]) for source in public for use in source["uses"])
    status = "review" if review else "update" if changes else "current"
    return data, {"status": status, "snapshots": data["snapshots"], "changes": changes,
                  "review": review, "verifiedCitations": verified, "verifiedPublishedCitations": published}


def refresh_artwork(original, data):
    """Update live source links only. Commissioning evidence and archived cards stay pinned."""
    artwork = json.loads(original)
    sources = merge_sources(data["sources"])
    links = {source["id"]: [row["url"] for use in source["uses"] for row in use["evidence"]]
             for source in sources}
    for asset in artwork["assets"]:
        source_id = asset.get("archivedAliasOf", asset["sourceId"])
        if source_id not in links:
            raise ValueError("artwork owner requires review")
        asset["currentEvidenceUrls"] = links[source_id]
        asset["evidenceUrls"] = links[source_id]
    return encode(artwork)


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf8")


def publish(root, data, original):
    """Validate and stage all outputs, restoring any replaced files on a write error."""
    registry = "data/registry.source.json"
    art = "docs/card-artwork-unique-prompts.json"
    excludes = "data/excluded-sources.json"
    paths = [registry, "data/catalog.json", "data/catalog.csv", art]
    for rel in [*paths, excludes]:
        path = root / rel
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("linked destination")
    before = {rel: (root / rel).read_bytes() for rel in [*paths, excludes]}
    if original != before[registry]:
        raise ValueError("registry changed")
    with tempfile.TemporaryDirectory(dir=root) as temp:
        stage = Path(temp)
        (stage / "data").mkdir()
        (stage / "docs").mkdir()
        (stage / excludes).write_bytes(before[excludes])
        data["updatedAt"] = datetime.now(timezone.utc).isoformat()
        (stage / registry).write_bytes(encode(data))
        (stage / art).write_bytes(refresh_artwork(before[art], data))
        build(stage)
        applied = []
        try:
            for name in paths:
                if (root / name).read_bytes() != before[name] or (root / excludes).read_bytes() != before[excludes]:
                    raise ValueError("destination changed")
                (stage / name).replace(root / name)
                applied.append(name)
        except BaseException:
            for name in reversed(applied):
                (stage / name).write_bytes(before[name])
                (stage / name).replace(root / name)
            raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    if args.report and (args.report.is_symlink() or args.report.suffix.lower() != ".json"
                        or args.report.resolve().is_relative_to((ROOT / "data").resolve())
                        or args.report.resolve().is_relative_to((ROOT / "docs").resolve())):
        parser.error("write --report to a separate JSON file outside data/ and docs/")
    try:
        original = (ROOT / "data/registry.source.json").read_bytes()
        data, report = plan(json.loads(original), excluded_ids(ROOT))
        if args.apply and report["status"] == "update":
            publish(ROOT, data, original)
            report["applied"] = True
    except Exception as exc:
        # Never expose request headers, local paths or arbitrary response bodies.
        report = {"status": "error", "error": type(exc).__name__}
        if isinstance(exc, HTTPError):
            host = urlsplit(exc.url).hostname
            report.update(httpStatus=exc.code, service="api" if host == "api.github.com" else "archive",
                          rateLimited=exc.code == 429 or (exc.headers or {}).get("X-RateLimit-Remaining") == "0")
    output = json.dumps(report, ensure_ascii=True, indent=2)
    print(output)
    if args.report:
        args.report.write_bytes((output + "\n").encode("utf8"))
    if report["status"] == "error":
        return 1
    if (args.check and report["changes"]) or (args.apply and report["review"]):
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
