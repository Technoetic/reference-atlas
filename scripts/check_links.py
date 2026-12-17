#!/usr/bin/env python3
"""Audit the source links in the checked-in public catalog, without following redirects."""
import argparse
from collections import Counter
import http.client
import ipaddress
import json
from pathlib import Path
import re
import socket
import ssl
import sys
import time
from urllib.parse import urlsplit, urljoin, urlunsplit

from reference_identity import validate_catalog

CATALOG = Path(__file__).resolve().parents[1] / "data/catalog.json"
TIMEOUT = 8
RUN_BUDGET = 25 * 60
STATUSES = ("ok", "missing", "redirected", "blocked", "transient", "unreachable", "skipped")
DOMAIN = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")


class UnsafeAddress(ValueError):
    """A destination outside the public HTTPS policy."""


def destination(url):
    if not url or len(url) > 8192 or re.search(r"[^\x21-\x7e]|\\", url):
        raise UnsafeAddress()
    parts = urlsplit(url)
    host = parts.hostname or ""
    if (parts.scheme != "https" or len(host) > 253 or not DOMAIN.fullmatch(host)
            or host.endswith((".local", ".localhost", ".internal", ".home.arpa", ".onion"))
            or parts.netloc.lower() not in {host, host + ":443"}
            or parts.path.startswith("//")):
        raise UnsafeAddress()
    # No free-form query strings, tracking or signed download links. The published
    # YouTube reference requires a video identifier in its canonical watch URL, and
    # CVE records on cve.org require their CVE identifier in the id parameter.
    if parts.query and not (host == "www.youtube.com" and parts.path == "/watch"
                            and re.fullmatch(r"v=[\w-]{11}", parts.query)
                            or (host == "www.cve.org" and parts.path.lower() == "/cverecord"
                                and re.fullmatch(r"id=CVE-\d{4}-\d{4,}", parts.query))):
        raise UnsafeAddress()
    return host, urlunsplit(("", "", parts.path or "/", parts.query, ""))


def public_endpoint(host):
    # Resolve once, reject mixed public/private answers and connect to that exact
    # numeric endpoint. A trailing dot prevents local search-suffix expansion.
    records = socket.getaddrinfo(host + ".", 443, type=socket.SOCK_STREAM)
    if not records:
        raise socket.gaierror()
    for family, _, _, _, address in records:
        ip = ipaddress.ip_address(address[0])
        if (family not in (socket.AF_INET, socket.AF_INET6) or not ip.is_global
                or ip.is_multicast or ip.is_reserved or ip.is_loopback or ip.is_link_local
                or (ip.version == 6 and (ip.ipv4_mapped or ip.sixtofour or ip.teredo or ip.is_site_local))):
            raise UnsafeAddress()
    family, _, _, _, address = min(records, key=lambda item: item[0] != socket.AF_INET)
    return family, address


class PublicHTTPS(http.client.HTTPSConnection):
    def connect(self):
        family, address = public_endpoint(self.host)
        with socket.socket(family, socket.SOCK_STREAM) as stream:
            stream.settimeout(self.timeout)
            stream.connect(address)
            self.sock = self._context.wrap_socket(stream, server_hostname=self.host)


def request(host, target, method):
    # No environment proxies, cookie jar, .netrc, auth, body reads or automatic redirects.
    connection = PublicHTTPS(host, timeout=TIMEOUT, context=ssl.create_default_context())
    try:
        connection.request(method, target, headers={
            "User-Agent": "ReferenceAtlas/1 (+https://github.com/Technoetic/reference-atlas)",
            "Connection": "close",
        })
        with connection.getresponse() as response:
            return response.status, response.getheader("Location"), response.getheader("Retry-After")
    finally:
        connection.close()


class Pacer:
    def __init__(self):
        self.deadline = time.monotonic() + RUN_BUDGET
        self.next_any = 0
        self.next_host = {}
        self.paused = set()
        self.attempts = 0

    def wait(self, host):
        if host in self.paused:
            return "host_paused"
        now = time.monotonic()
        start = max(now, self.next_any, self.next_host.get(host, 0))
        if start >= self.deadline:
            return "time_budget"
        if start > now:
            time.sleep(start - now)
        now = time.monotonic()
        self.next_any = now + .25
        self.next_host[host] = now + (3 if host == "arxiv.org" else 1)
        self.attempts += 1
        return None


def check(url, pacer):
    try:
        host, target = destination(url)
        for method in ("HEAD", "GET"):
            skip = pacer.wait(host)
            if skip:
                return {"status": "skipped", "reason": skip}
            code, redirect, retry = request(host, target, method)
            if code == 429 or (code == 503 and retry is not None):
                pacer.paused.add(host)
            if method == "GET" or code not in (404, 405, 410, 501):
                break
        result = {"http": code, "method": method}
        if 200 <= code < 300:
            status = "ok"
        elif code in (404, 410):
            status = "missing"
        elif code in (301, 302, 303, 307, 308) and redirect:
            # Never request or log a Location. It can leave the reviewed URL set.
            destination(urljoin(url, redirect))
            status = "redirected"
        elif code in (408, 425, 429) or code >= 500:
            status = "transient"
        elif code in (401, 403, 451):
            status = "blocked"
        else:
            status = "unreachable"
        return {**result, "status": status}
    except ValueError:
        return {"status": "blocked", "reason": "unsafe_destination"}
    except TimeoutError:
        return {"status": "transient", "reason": "timeout"}
    except ssl.SSLError:
        return {"status": "unreachable", "reason": "tls"}
    except socket.gaierror as error:
        return {"status": "transient" if error.errno == socket.EAI_AGAIN else "unreachable", "reason": "dns"}
    except (OSError, http.client.HTTPException):
        return {"status": "unreachable", "reason": "connection"}


def audit(catalog, limit=None):
    # Only top-level published source URLs. Keys, aliases, excerpts, related links,
    # plugin evidence and redirects never expand the request set.
    sources = sorted((s for s in catalog["sources"] if s.get("url")), key=lambda s: s["id"])
    checked, rows = {}, []
    pacer = Pacer()
    for source in sources[:limit]:
        url = source["url"]
        if url not in checked:
            checked[url] = check(url, pacer)
        rows.append({"id": source["id"], **checked[url]})
    counts = Counter(row["status"] for row in rows)
    return {
        "schemaVersion": 1,
        "catalogUpdatedAt": catalog.get("updatedAt"),
        "available": len(sources),
        "total": len(rows),
        "attempts": pacer.attempts,
        "counts": {name: counts[name] for name in STATUSES},
        "results": rows,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True, help="Output JSON report")
    parser.add_argument("--limit", type=int, help="Only check the first N source IDs in lexical order")
    args = parser.parse_args(argv)
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    try:
        if args.report.resolve() == CATALOG.resolve() or (args.report.exists() and args.report.samefile(CATALOG)):
            raise ValueError("Report conflicts with the catalog")
        catalog = validate_catalog(json.loads(CATALOG.read_text(encoding="utf-8-sig")))
        report = audit(catalog, args.limit)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({k: v for k, v in report.items() if k != "results"}, ensure_ascii=False))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Link audit failed ({type(error).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
