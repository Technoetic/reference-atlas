"""Offline release checks, including cases that must never overwrite the published data."""
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sync_releases as sync

PLUGIN = "agentic-vault"
A, B = "a" * 40, "b" * 40
TEXT = "A canonical source https://arxiv.org/abs/2601.00012"


def snapshot(plugin, tag, sha):
    return {"commit": sha, "version": tag, "url": f"https://github.com/Technoetic/{plugin}/tree/{sha}"}


def fixture():
    key = "arxiv:2601.00012"
    evidence = {"line": 1, "file": "README.md", "url": sync.pin(PLUGIN, A, "README.md", 1), "excerpt": TEXT}
    return {"schemaVersion": 1, "snapshots": {p: snapshot(p, "v1.0.0", A) for p in sync.PLUGINS},
            "sources": [{"id": key, "kind": "paper", "title": "Canonical source", "url": TEXT.split()[-1],
                         "keys": [key, "doi:10.1000/abc"], "aliases": [], "tags": [],
                         "uses": [{"plugin": PLUGIN, "role": "reference", "evidence": [evidence]}]}]}


def propose(lines, version="v1.1.0"):
    return sync.plan(
        fixture(), set(),
        release=lambda p: snapshot(p, version, B) if p == PLUGIN else snapshot(p, "v1.0.0", A),
        read=lambda p, sha, required: {"README.md": lines if sha == B else [TEXT]},
    )


class SyncTests(unittest.TestCase):
    def test_http_error_only_reports_public_status(self):
        error = sync.HTTPError("https://api.github.com/private", 403, "sensitive detail",
                               {"X-RateLimit-Remaining": "0"}, None)
        with patch.object(sync, "plan", side_effect=error), redirect_stdout(io.StringIO()) as captured:
            self.assertEqual(sync.main(["--check"]), 1)
        self.assertEqual(json.loads(captured.getvalue()), {
            "status": "error", "error": "HTTPError", "httpStatus": 403,
            "service": "api", "rateLimited": True,
        })

    def test_retry_gateway_errors_and_scope_authorization_to_api(self):
        with patch.dict(sync.os.environ, {"GH_TOKEN": "test-only"}), patch.object(sync, "build_opener") as opener, \
                patch.object(sync.time, "sleep") as sleep:
            request = opener.return_value.open
            request.side_effect = [sync.HTTPError("https://api.github.com/", 503, "", {}, None),
                                   io.BytesIO(b"api"), io.BytesIO(b"archive")]
            self.assertEqual(sync.fetch("api.github.com", "repo", 10), b"api")
            self.assertEqual(sync.fetch("codeload.github.com", "repo", 10), b"archive")
            self.assertEqual([c.args[0].get_header("Authorization") for c in request.call_args_list],
                             ["Bearer test-only", "Bearer test-only", None])
            sleep.assert_called_once_with(1)

    def test_new_identifiers_and_aliases_are_distinguished(self):
        _, report = propose([TEXT, "arXiv:2601.00012v3 and https://doi.org/10.1000/ABC",
                             "[project](https://github.com/Example/New/tree/main)",
                             "https://arxiv.org/pdf/2305.05176v2.pdf"])
        self.assertEqual(report["status"], "review")
        self.assertEqual({x["key"] for x in report["review"]}, {"github:example/new", "arxiv:2305.05176"})
        self.assertTrue(all(B in x["url"] for x in report["review"]))

    def test_bad_baseline_and_ambiguous_moves_fail_closed(self):
        for lines, reason in (([], "removed"), ([TEXT, TEXT], "ambiguous")):
            with self.subTest(reason=reason):
                _, report = propose(lines)
                self.assertEqual(report["review"][0]["reason"], reason)
        _, report = propose([TEXT], "v1.0.0")
        self.assertEqual(report["review"][0]["reason"], "retag_or_rollback")
        with self.assertRaisesRegex(ValueError, "baseline"):
            sync.plan(fixture(), set(), release=lambda p: snapshot(p, "v1.0.0", A),
                      read=lambda *args: {"README.md": ["changed"]})

    def test_lost_source_beyond_clipped_excerpt_requires_review(self):
        registry = fixture()
        prefix = "x" * 219
        next(sync.rows(registry, PLUGIN))["excerpt"] = prefix + "…"
        _, report = sync.plan(
            registry, set(), release=lambda p: snapshot(p, "v1.1.0", B),
            read=lambda p, sha, required: {"README.md": [prefix + (" " + TEXT if sha == A else "")]},
        )
        self.assertEqual(report["status"], "review")
        self.assertEqual(report["review"][0]["reason"], "removed")

    def test_review_exit_and_cli_error_do_not_apply(self):
        with patch.object(sync, "publish") as publish, redirect_stdout(io.StringIO()) as captured:
            with patch.object(sync, "plan", return_value=propose([])):
                self.assertEqual(sync.main(["--apply"]), 3)
            with patch.object(sync, "plan", side_effect=ValueError("sensitive diagnostic")):
                self.assertEqual(sync.main(["--apply"]), 1)
            self.assertNotIn("sensitive diagnostic", captured.getvalue())
            publish.assert_not_called()

    def test_unique_relocation_updates_exports_and_live_artwork_only(self):
        revised, report = propose(["heading", TEXT])
        self.assertEqual(report["status"], "update")
        self.assertEqual(report["verifiedPublishedCitations"], 1)
        expected = sync.pin(PLUGIN, B, "README.md", 2)
        self.assertEqual(next(sync.rows(revised, PLUGIN))["url"], expected)
        original = sync.encode(fixture())
        art = {"assets": [{"sourceId": "arxiv:2601.00012", "generationEvidenceUrls": ["original"]}]}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            (root / "docs").mkdir()
            registry = root / "data/registry.source.json"
            artwork = root / "docs/card-artwork-unique-prompts.json"
            registry.write_bytes(original)
            artwork.write_bytes(sync.encode(art))
            (root / "data/excluded-sources.json").write_bytes(b'{"sources":[]}')
            sync.build(root)
            old = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            rename = Path.replace

            def fail_last(src, dst):
                if dst == artwork:
                    raise PermissionError
                return rename(src, dst)

            with patch.object(Path, "replace", fail_last), self.assertRaises(PermissionError):
                sync.publish(root, revised, original)
            self.assertEqual(old, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
            sync.publish(root, revised, original)
            for name in ("registry.source.json", "catalog.csv", "catalog.json"):
                self.assertIn(expected, (root / "data" / name).read_text(encoding="utf8"))
            asset, = json.loads(artwork.read_bytes())["assets"]
            self.assertEqual(asset["generationEvidenceUrls"], ["original"])
            self.assertEqual(asset["currentEvidenceUrls"], [expected])

    def test_av0750_new_evidence_and_prior_use(self):
        data = json.loads((ROOT / 'data/catalog.json').read_bytes())
        src = {s['id']: s for s in data['sources']}
        expected = {
            'url:https://deploymentsafety.openai.com/gpt-6-3-astra': 'docs/handoff-resume.md',
            'github:modu-ai/moai-adk': 'docs/review-planning.md',
            'arxiv:2612.11578': 'docs/staged-evaluation.md',
            'github:google-research/symmetric-q-stability-lean': 'docs/staged-evaluation.md',
        }
        for key, doc in expected.items():
            uses = [u for u in src[key]['uses'] if u['plugin'] == 'agentic-vault']
            self.assertEqual(len(uses), 1)
            files = {row['file'] for row in uses[0]['evidence']}
            self.assertIn(doc, files)
            if key == 'github:modu-ai/moai-adk':
                self.assertIn('docs/moai-diagnostics.md', files)
        card = src['url:https://deploymentsafety.openai.com/gpt-6-3-astra']
        for path in ('/alignment', '/gpt-6-3-astra.pdf'):
            self.assertIn('url:' + card['url'] + path, card['keys'])

    def test_sxc0520_new_evidence_and_shared_uses(self):
        data = json.loads((ROOT / 'data/catalog.json').read_bytes())
        src = {s['id']: s for s in data['sources']}
        expected = {
            'arxiv:2612.11578': {'docs/references.md', 'docs/releases/v0.52.0.md', 'THIRD_PARTY.md'},
            'github:google-research/symmetric-q-stability-lean': {'docs/references.md', 'docs/releases/v0.52.0.md', 'THIRD_PARTY.md'},
            'url:https://www.usenix.org/conference/osdi24/presentation/jiang': {'docs/references.md', 'docs/releases/v0.52.0.md', 'THIRD_PARTY.md'},
        }
        for key, docs in expected.items():
            uses = [u for u in src[key]['uses'] if u['plugin'] == 'semantic-crosscheck']
            self.assertEqual(len(uses), 1)
            files = {row['file'] for row in uses[0]['evidence']}
            self.assertTrue(docs.issubset(files), (key, files))
        for shared_key in ('arxiv:2612.11578', 'github:google-research/symmetric-q-stability-lean'):
            plugins = {u['plugin'] for u in src[shared_key]['uses']}
            self.assertTrue({'agentic-vault', 'semantic-crosscheck'}.issubset(plugins))

    def test_av0760_new_evidence_and_prior_use(self):
        data = json.loads((ROOT / 'data/catalog.json').read_bytes())
        src = {s['id']: s for s in data['sources']}
        expected = {
            'arxiv:2612.13980': 'docs/task-contracts.md',
            'arxiv:2611.07483': 'docs/task-contracts.md',
            'arxiv:2612.06851': 'docs/memory-trust.md',
            'arxiv:2610.36523': 'docs/handoff-resume.md',
            'arxiv:2610.30656': 'docs/staged-evaluation.md',
            'arxiv:2609.04322': 'docs/evidence.md',
            'url:https://astroq.us/parallax': 'docs/improvement-cycles.md',
            'github:eugeniughelbur/obsidian-second-brain': 'docs/task-contracts.md',
            'url:https://bioq.bio/docs': 'docs/recall-scope.md',
            'url:https://astroq.ai3discovery.com/docs': 'docs/lesson-proposals.md',
        }
        for key, doc in expected.items():
            uses = [u for u in src[key]['uses'] if u['plugin'] == 'agentic-vault']
            self.assertEqual(len(uses), 1, key)
            files = {row['file'] for row in uses[0]['evidence']}
            self.assertIn(doc, files, (key, files))
            if key == 'url:https://bioq.bio/docs':
                self.assertTrue({'docs/link-proposals.md', 'docs/evidence.md', 'docs/staged-evaluation.md'}.issubset(files))
            if key == 'url:https://astroq.ai3discovery.com/docs':
                self.assertIn('docs/moai-diagnostics.md', files)

    def test_five_axis_milestones_and_rfc_aliases(self):
        catalog = sync.validate_catalog(json.loads((ROOT / "data/catalog.json").read_bytes()))
        pins = {
            "agentic-vault": ("v0.74.0", "421a7b3e385e2e5f46f7d7305e3a9ca506bdacd6", "arxiv:2612.05657"),
            "semantic-crosscheck": ("v0.51.0", "d10527bd775792431c97aba41bc150fd2ac6d22b", "github:ontodev/robot"),
            "node-pg-defense": ("v0.19.0", "b21e98d6f77afd645034c6d1c9f1011f89598b5c", "url:https://www.rfc-editor.org/info/rfc9000"),
            "agentic-vault-decision-router": ("v0.6.0", "53f1e3ca9382637cca061b759578cd87d23ae12d", "arxiv:2305.05176"),
            "epcis": ("v0.4.0", "78070aad78dd1d92b3c6ab0bd6d876b484f49178", "doi:10.1016/s0268-4012(03)00066-5"),
        }
        sources = {s["id"]: s for s in catalog["sources"]}
        for plugin, (tag, sha, reference) in pins.items():
            meta = catalog["snapshots"][plugin]
            version = lambda text: tuple(map(int, sync.VERSION.fullmatch(text).groups()))
            self.assertGreaterEqual(version(meta["version"]), version(tag))
            if meta["version"] == tag:
                self.assertEqual(meta["commit"], sha)
            self.assertIn(plugin, [u["plugin"] for u in sources[reference]["uses"]])
        for url in ("https://datatracker.ietf.org/doc/rfc9881", "https://www.rfc-editor.org/rfc/rfc9266.html"):
            canonical = "url:https://www.rfc-editor.org/info/" + url.split("/")[-1].split(".")[0]
            self.assertIn("url:" + url, sources[canonical]["keys"])
            self.assertNotIn("url:" + url, sources)
        self.assertFalse(set(sources) & sync.excluded_ids(ROOT))
        self.assertEqual(sum(bool(row.get("historical")) for row in sync.rows(catalog, PLUGIN)), 72)

    def test_renamed_epcis_repository_slug_is_used_for_release_requests(self):
        self.assertEqual(sync.pin('epcis', B, 'docs/references.md', 5),
                         f'https://github.com/Technoetic/EPCIS-CBV/blob/{B}/docs/references.md#L5')
        self.assertEqual(sync.pin(PLUGIN, B, 'README.md', 2),
                         f'https://github.com/Technoetic/{PLUGIN}/blob/{B}/README.md#L2')
        with patch.object(sync, 'fetch') as fetch:
            fetch.side_effect = [json.dumps({'tag_name': 'v0.6.0', 'draft': False, 'prerelease': False}).encode(),
                                 json.dumps({'object': {'type': 'commit', 'sha': B}}).encode()]
            self.assertEqual(sync.latest('epcis')['url'],
                             f'https://github.com/Technoetic/EPCIS-CBV/tree/{B}')
        self.assertEqual(fetch.call_args_list[0].args[1], 'repos/Technoetic/EPCIS-CBV/releases/latest')
        self.assertEqual(fetch.call_args_list[1].args[1], 'repos/Technoetic/EPCIS-CBV/git/ref/tags/v0.6.0')

    def test_example_and_vocabulary_identifiers_are_not_sources(self):
        found = sync.identifiers({'docs/a.md': [
            'See https://example.org/work/unloading and https://id.gs1.org/00/012345666638689852',
            'terms https://ref.gs1.org/voc/Temperature and https://ref.gs1.org/cbv/BizStep-shipping',
            'real https://www.cve.org/CVERecord?id=CVE-2026-126837 and https://ref.gs1.org/standards/tds/2.3.0/',
        ]})
        self.assertEqual(set(found), {'url:https://www.cve.org/CVERecord?id=CVE-2026-126837',
                                      'url:https://ref.gs1.org/standards/tds/2.3.0'})
