"""Release coverage, canonical identities and both public views of the fifth axis."""
import csv
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from reference_identity import PLUGINS, find_matches, repository, validate_catalog
from sync_releases import identifiers, rows

PLUGIN = "epcis"
VERSION = "v0.4.0"
COMMIT = "78070aad78dd1d92b3c6ab0bd6d876b484f49178"
URL = f"https://github.com/Technoetic/{repository(PLUGIN)}"
BROKEN = "https://www.keepalived.org/manpage.html"
DOI = "doi:10.1016/s0268-4012(03)00066-5"
HYPOTHESIS = "github:hypothesisworks/hypothesis"


def cited(data):
    return {s["id"]: s for s in data["sources"] if any(u["plugin"] == PLUGIN for u in s["uses"])}


class TraceabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = validate_catalog(json.loads((ROOT / "data/catalog.json").read_bytes()))
        cls.registry = json.loads((ROOT / "data/registry.source.json").read_bytes())
        cls.pin = cls.catalog["snapshots"][PLUGIN]
        cls.sources = cited(cls.catalog)

    def test_public_snapshot_and_release_evidence(self):
        self.assertEqual(set(self.catalog["snapshots"]), PLUGINS)
        self.assertEqual(self.pin["url"].lower(), f'{URL}/tree/{self.pin["commit"]}'.lower())
        self.assertEqual(self.pin, self.registry["snapshots"][PLUGIN])
        if self.pin["version"] != VERSION:
            return
        self.assertEqual(self.pin["commit"], COMMIT)
        self.assertEqual(self.catalog["countsByPlugin"][PLUGIN], {
            "total": 35, "paper": 5, "project": 11, "format": 3, "article": 16,
            "research-name": 0,
            "shared": (5
                       + (0 if self.catalog["snapshots"]["node-pg-defense"]["version"] == "v0.19.0" else 1)
                       + (0 if self.catalog["snapshots"]["semantic-crosscheck"]["version"] == "v0.52.0" else 1)),
            "citations": 39,
        })
        # Two PostgreSQL references share line 68. The GS1 standard and prior schema have separate anchors.
        actual = [(r["file"], r["line"]) for r in rows(self.catalog, PLUGIN)]
        lines = [*range(6, 15), 17, 18, 19, 20, 22, 23, 24, 27, 28, 38, *range(51, 64), 67, 68, 68, 69]
        expected = [("docs/references.md", n) for n in lines]
        expected.extend([("docs/pg17-adaptation.md", 11), ("docs/upgrade-0.2.md", 99), ("docs/upgrade-0.2.md", 131)])
        self.assertCountEqual(actual, expected)
        for source in self.sources.values():
            use, = [u for u in source["uses"] if u["plugin"] == PLUGIN]
            self.assertEqual(use["role"], "reference")
            for row in use["evidence"]:
                self.assertEqual(row["url"], f'{URL}/blob/{COMMIT}/{row["file"]}#L{row["line"]}')

    def test_shared_sources_keep_their_other_uses(self):
        expected = {
            HYPOTHESIS: {"semantic-crosscheck", "agentic-vault"},
            "url:https://www.postgresql.org/docs/17/auth-pg-hba-conf.html": {"node-pg-defense"},
        }
        for chapter in ("ddl-partitioning", "ddl-rowsecurity", "sql-createfunction"):
            expected[f"url:https://www.postgresql.org/docs/17/{chapter}.html"] = {"node-pg-defense", "semantic-crosscheck"}
        for key, others in expected.items():
            with self.subTest(key):
                self.assertTrue(others | {PLUGIN} <= {u["plugin"] for u in self.sources[key]["uses"]})

    def test_published_csv_covers_each_citation_and_excludes_unidentified_rows(self):
        with (ROOT / "data/catalog.csv").open(encoding="utf-8-sig", newline="") as stream:
            entries = [r for r in csv.DictReader(stream) if PLUGIN in r["plugins"].split("; ")]
        self.assertCountEqual([r["id"] for r in entries], self.sources.keys())
        for row in entries:
            source = self.sources[row["id"]]
            self.assertEqual(row["source_url"], source["url"])
            self.assertEqual(row["evidence_urls"].split("; "),
                             [e["url"] for u in source["uses"] for e in u["evidence"]])
        audit = cited(self.registry)
        self.assertIn("url:" + BROKEN, audit)
        self.assertEqual(find_matches(self.catalog, BROKEN)["status"], "not_found")
        if self.pin["version"] == VERSION:
            pending = [s for s in audit.values() if s["kind"] == "research-name"]
            self.assertEqual(len(pending), 4)
            self.assertEqual({s["id"] for s in pending} | {"url:" + BROKEN}, audit.keys() - self.sources.keys())

    def test_doi_repository_and_uuid_aliases_work_in_lookup_and_release_scans(self):
        examples = {
            "https://doi.org/10.1016/S0268-4012%2803%2900066-5": DOI,
            "https://doi.org/10.1145/2815400.2815416": "doi:10.1145/2815400.2815416",
            "https://doi.org/10.4230/LIPIcs.TIME.2018.2": "doi:10.4230/lipics.time.2018.2",
            "https://doi.org/10.3390/fi18100549": "doi:10.3390/fi18100549",
            "https://doi.org/10.1016/j.jfoodeng.2004.05.074": "doi:10.1016/j.jfoodeng.2004.05.074",
            "https://github.com/HypothesisWorks/hypothesis/blob/e508a0145c41f70edde07c84331c937054ece40a/hypothesis/docs/stateful.rst": HYPOTHESIS,
            "https://doi.org/10.17487/RFC9562": "url:https://www.rfc-editor.org/rfc/rfc9562",
            "https://datatracker.ietf.org/doc/rfc9562/": "url:https://www.rfc-editor.org/rfc/rfc9562",
        }
        sites = identifiers({"docs/references.md": [f"[source]({url})" for url in examples]})
        for url, identity in examples.items():
            with self.subTest(url):
                result = find_matches(self.catalog, url)
                self.assertEqual(result["status"], "known")
                self.assertEqual(result["matches"], [self.sources[identity]])
                self.assertIn(result["key"], sites)


if __name__ == "__main__":
    unittest.main()
