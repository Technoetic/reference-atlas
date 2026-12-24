# REFERENCE ATLAS

**Built on research.** A visual, source-bound map of papers, open-source projects, specifications and official documents
referenced by [Agentic Vault](https://github.com/Technoetic/agentic-vault),
[Semantic Crosscheck](https://github.com/Technoetic/semantic-crosscheck),
[Node PG Defense](https://github.com/Technoetic/node-pg-defense),
[Decision Router](https://github.com/Technoetic/decision-router) and
[EPCIS & CBV](https://github.com/Technoetic/epcis-cbv),
and [BarcodeQA](https://github.com/Technoetic/bqa).

**Live:** https://technoetic.github.io/reference-atlas/

## Explore

- The home map connects five repositories to up to 300 sources. Select a name in the legend to browse its full collection. Light travels along the paths. Hover over a point or focus it with the arrow keys to see its title and highlight its connections. Click, tap or press Enter to open the source.
- With the map focused, press `+` or `-` to zoom and `0` to reset. Drag to pan after zooming in. The map stays still with reduced motion enabled and pauses offscreen or in a hidden tab.
- Filter the [full source library](https://technoetic.github.io/reference-atlas/?view=sources) by topic. Existing links with a `tag` parameter still work.
- Separately generated conceptual artwork on source cards and details, with
  source-specific motifs and one-to-one source/image verification. A source
  without commissioned artwork shows a text fallback instead of another source's image.
- [Recent additions](https://technoetic.github.io/reference-atlas/?view=sources&release=recent&sort=recent) and a ledger of the last 16 catalog updates. Registration order and publication year are separate sorts.
- [Shared references](https://technoetic.github.io/reference-atlas/?view=sources&plugin=shared) compare the citations for any pair of repositories. Search, topic, type, page and open details survive reloads.
- [Semantic Crosscheck](https://technoetic.github.io/reference-atlas/?view=sources&plugin=semantic-crosscheck) links the [v0.60.0 references](https://github.com/Technoetic/semantic-crosscheck/blob/v0.60.0/docs/references.md) to checks for pgvector tail recall and boundary invariants, truncation and build provenance, missing contract declarations, stale results, duplicate keys and RDF graph equality.
- The [Decision Router source library](https://technoetic.github.io/reference-atlas/?view=sources&plugin=decision-router) traces decision model routing, tool search and host hooks back to the plugin's published design and documentation.
- [EPCIS](https://technoetic.github.io/reference-atlas/?view=sources&plugin=epcis) connects manufacturing genealogy, shipment-time queries, recall, GS1 and PostgreSQL to [its release references](https://github.com/Technoetic/epcis-cbv/blob/0573b06e0ca1066c677ff3bbf3b80a75ebc29119/docs/references.md). [Compare its PostgreSQL references with Node PG Defense](https://technoetic.github.io/reference-atlas/?view=sources&plugin=node-pg-defense&compare=epcis).
- Search by a repository's name or slug to browse what it cites. For a GitHub URL, an exact source match takes precedence. For example, `agentic-vault` opens its collection, while `https://github.com/Technoetic/agentic-vault` finds the project cited by Decision Router. A URL with no such record, including `https://github.com/Technoetic/epcis-cbv` (or its former name `epcis`), opens the corresponding collection. The identity checker only looks up sources.
- Downloadable [JSON](data/catalog.json) and [CSV](data/catalog.csv) registries.
- A responsive, reduced-motion-aware interface; no framework, CDN or runtime dependency.

The catalog is a snapshot of published citations. A reference is not a claim of
copied code, a runtime dependency or reproduced benchmark results. The public map,
source library and downloads cover identified references, including sources cited
as background. Mentions that identify a work only by name stay in the curation
input with their original citations for later review.
The year shown for an arXiv identifier is a registration-year hint, not necessarily
the final journal publication year. Official articles and public formats are labeled separately;
an article never inflates paper or project counts.

## Check before recommending a source again

```sh
python scripts/check_references.py --url https://arxiv.org/pdf/2502.12110v7.pdf
python scripts/check_references.py --published --url https://doi.org/10.1016/S0268-4012%2803%2900066-5 --json
python scripts/check_references.py --url https://github.com/langchain-ai/openwiki/tree/main --json
python scripts/check_references.py --url github:ontodev/robot --url url:https://www.rfc-editor.org/info/rfc9000 --json
python scripts/check_references.py --input candidates.txt --json --fail-on-known
python scripts/check_references.py --published --url https://github.com/langchain-ai/openwiki --json
```

`--fail-on-known` returns exit 3 if an existing strong identifier is found. A name
match is only a possible match. `not_found` means absent from this snapshot; it
does not establish novelty. By default the checker performs no network requests.
With `--published`, it fetches only the current public registry; candidate URLs
are never requested or transmitted. See [the research policy](RESEARCH_POLICY.md).

## Develop and verify

Requires Python 3.10+ and Node.js 24+. There is no dependency installation step.

```sh
python -m unittest discover -s tests -p 'test_*.py'
node --test
python scripts/build_catalog.py
python scripts/release_history.py
node scripts/build.mjs
python -m http.server 8080 --directory dist
```

`data/registry.source.json` is the curated input; `catalog.json` and `catalog.csv`
are reproducible outputs. Every cited use pins a public plugin commit, file and
line. New records or identity aliases need evidence review before publication.
Query-based views work directly on GitHub Pages, including refresh and history.
The public interface focuses on the research map and source library. Legacy
`?view=check` links replace their history entry with `?view=sources`, preserving
filters and source-detail parameters. The standalone duplicate-check CLI above
continues to use the same public registry.

The build hashes the source asset graph, embeds its identity in the entry HTML,
and emits `version.json` and an SHA-256 deployment manifest. A changed build is
applied on the next navigation to the intended map or source URL. The interface
has no editable drafts. One prior asset graph is retained to support cached entry HTML.
The Pages host controls HTTP cache headers, so the client uses fresh version
requests and build-specific assets/document navigations rather than relying on
custom server headers or a service worker.

## Update the registry

Use a full Git checkout to rebuild the release ledger. To compare stable release
tags with the catalog and verify each quoted line against the pinned repository,
run `python scripts/sync_releases.py --check --report audit.json`. Exit 0 means
the pins are current, 3 identifies drift or review work, and 1 indicates a
retrieval or validation failure. `--apply` stages an update only when every
move is unambiguous. Regenerate the ledger after a successful change. A row
marked `historical` carries its original release and must resolve to an earlier
commit in the same plugin's `historicalSnapshots`. The site labels those rows.

[Audit public references](https://github.com/Technoetic/reference-atlas/actions/workflows/maintenance.yml)
runs daily at 06:17 Korea time. It checks the five stable releases for new
identifiers or uses, missing lines and ambiguous moves. Such changes stop
publication and produce a `release-review` report for curation. A clean update
goes to a temporary branch. Only a data-only commit that passes the required
build and still directly follows main can advance it. A separate main build
publishes Pages. Manual runs default to a read-only check.

Every Sunday at 05:43 Korea time, a separate link audit saves a `link-health`
report. Redirects, temporary failures, unavailable pages and missing links are
classified separately. Review them before changing a source. For a local sample
run `python scripts/check_links.py --limit 3 --report links.json`.

### Curating new or changed references

1. Pin the new public plugin revisions and inspect their actual reference statements.
2. Normalize identifiers, compare against existing keys/aliases, and review unresolved names.
3. Update `data/registry.source.json`, preserving previous cited uses and explaining role changes.
4. Prepare a [distinct cover](docs/art-studio.md), regenerate the catalog and release ledger, then test and independently review each difference.
5. Push the reviewed change; GitHub Actions verifies and publishes GitHub Pages.

For the NVIDIA-inspired v0.41.0 update, the offline helper
`scripts/update_ontology_references.py --plugin-root <plugin-checkout> --commit <public-sha> --tag v0.41.0`
prepares a dry-run from exact release-tag Git blobs. Independently verify the public
tag/commit first, then add `--apply` and run the normal catalog build and tests.
It preserves prior citation excerpts, resolves shifted physical lines by exact
unique matches, and records the article separately from the Auto Ontology project.
These are earlier research references reused for a new application, not claims
of newly discovered research, NVIDIA code adoption or reproduced performance.

For the semantic-crosscheck v0.20.0 tag snapshot, use
`scripts/update_sxc_preflight_references.py --plugin-root <plugin-checkout> --commit <public-sha> --tag v0.20.0`.
This separate dry-run helper repins every prior SXC citation against exact Git
blobs and adds SXC cited uses to the two existing NVIDIA sources. Add `--apply`
only after reviewing the dry run. It preserves all source identities, prior
agentic-vault uses, artwork bytes, original prompts and generation-time evidence;
only current citation provenance advances. The newer Auto Ontology pin records
packaging/version changes, not a newly established semantic capability.
Public source/tag availability and formal release status are separate checks;
verify both before publishing the prepared Atlas snapshot through GitHub Pages.

For the semantic-crosscheck v0.21.0/v0.21.1 snapshots, use
`scripts/update_sxc021_references.py --plugin-root <plugin-checkout> --commit <public-sha> --tag v0.21.1`.
This offline helper preserves commissioned artwork, including the six references
introduced in v0.21.0, and reports only sources that still need their own image.
It rejects unknown or duplicate artwork assignments and mismatched current
citations. Reapplying the same snapshot preserves original prompts, image metadata
and generation-time evidence; a citation repin updates only current evidence.

To reproduce the Semantic Crosscheck v0.56.0 to v0.57.0 update from the prior
Atlas snapshot, run `python scripts/update_sxc0570_references.py --sxc-repo <checkout>`
with both public tags available. The dry run locates six papers, four projects
and six additional uses of existing references in the release section. Verify
the commit, then use `--apply` to update the registry. Run
`python scripts/render_cards.py 746 747 748 749 750 751 752 753 754 755` and
review the previews before repeating that command with `--apply`.

To reproduce the Decision Router v0.17.0 to v0.18.1 update from the prior Atlas
snapshot, run `python scripts/update_dr0181_references.py --dr-repo <checkout>`
with both release tags present. The dry run repins every prior decision-router
citation and registers the proactive-agent design discussion video. Review the
report before repeating the command with `--apply`. Preview card 766 with
`python scripts/render_cards.py 766`, then apply the reviewed preview with
`python scripts/render_cards.py 766 --apply`. Rebuild the release history with
`python scripts/release_history.py`.

For the Decision Router v0.21.0 to v0.22.0 update, start from the previous
Atlas snapshot. With both public tags in the router checkout, preview
`python scripts/update_dr0220_references.py --dr-repo <checkout>` and add
`--apply` after checking the relocated citations. There is no new source,
citation or card. Then run `python scripts/release_history.py`.

For the Decision Router v0.20.0 to v0.21.0 update, start from the previous
Atlas snapshot. With both public tags in the router checkout, preview
`python scripts/update_dr0210_references.py --dr-repo <checkout>` and add
`--apply` after checking the relocated citations. There is no new source or
card. ExecuTorch gains two citations for the functions that extend its rule.
Then run `python scripts/release_history.py`.

For the Decision Router v0.19.0 to v0.20.0 update, start from the previous
Atlas snapshot. With both public tags in the router checkout, preview
`python scripts/update_dr0200_references.py --dr-repo <checkout>` and add
`--apply` after checking the relocated citations. ExecuTorch is the one new
source. Preview `python scripts/render_cards.py 805`, review the sculpture,
apply the same command with `--apply` and run `python scripts/release_history.py`.

For the Decision Router v0.18.1 to v0.19.0 update, start from the previous
Atlas snapshot. With both public tags in the router checkout, preview
`python scripts/update_dr0190_references.py --dr-repo <checkout>` and add
`--apply` after checking the relocated citations. Two new sources
cover Physics First Exam and the Google Cloud comparison. The ASTRA
specification, SpannerCG and Anthropic's FlashProve article keep their
original EPCIS cards. All three gain separate Decision Router evidence.
FlashProve provides background on verification scope. Preview `python scripts/render_cards.py 800 801`,
review the two sculptures, apply the same command with `--apply` and run
`python scripts/release_history.py`.

To reproduce the Semantic Crosscheck v0.59.0 to v0.60.0 update from the prior
Atlas snapshot, run `python scripts/update_sxc0600_references.py --sxc-repo <checkout>`
with both public tags available. The dry run repins every prior semantic
citation, registers six papers and two projects covering pgvector tail recall,
VDBMS bug taxonomies, metamorphic matching, boundary fuzzing, frozen-encoder
representation provenance and count-to-artifact binding, and appends v0.60.0
citations to AstroQ and BioQ. Verify the commit, then use `--apply` to update
the registry. Run `python scripts/render_cards.py 789 790 791 792 793 794 795 796`
and review the previews before repeating that command with `--apply`. Rebuild
the release history with `python scripts/release_history.py`.

To reproduce the Semantic Crosscheck v0.57.0 to v0.59.0 update (covering the
v0.58.0 and v0.59.0 reference sections) from the prior Atlas snapshot, run
`python scripts/update_sxc0590_references.py --sxc-repo <checkout>` with both
public tags available. The dry run repins every prior semantic citation,
registers PurRDF and the RML vocabulary, and adds citations for w3c/data-shapes,
Morph-KGC, datacontract-cli and pgvector. Verify the commit, then use
`--apply` to update the registry. Run `python scripts/render_cards.py 764 765`
and review the previews before repeating that command with `--apply`. Rebuild
the release history with `python scripts/release_history.py`.

To reproduce the Agentic Vault v0.84.0 to v0.85.0 update (covering v0.84.1 and
v0.85.0) from the prior Atlas snapshot, run
`python scripts/update_av0850_references.py --av-repo <checkout>` with both
public tags available. The dry run repins every prior vault citation (527 active
rows: 501 unchanged, 26 moved), registers Anthropic's *Contextual Retrieval*
article cited in v0.84.1, and appends five Agentic Vault v0.85.0 citations to
the already-registered `bsafdi/axionMultiPhysics` project. Verify the commit,
then use `--apply` to update the registry. Run
`python scripts/render_cards.py 819 820` and review the previews before
repeating that command with `--apply`. Rebuild the release history with
`python scripts/release_history.py`.

To reproduce the Agentic Vault v0.83.0 to v0.84.0 update from the prior Atlas
snapshot, run `python scripts/update_av0840_references.py --av-repo <checkout>`
with both public tags available. The dry run repins every prior vault citation
(519 active rows), registers Andrew Sutherland's MIT independent Lean
verification protocol (`math.mit.edu/~drew/openai-bsd/`) and
`meta-models/muse-inference` (Apache-2.0) with four line-pinned citations each.
Verify the commit, then use `--apply` to update the registry. Run
`python scripts/render_cards.py 803 804` and review the previews before
repeating that command with `--apply`. Rebuild the release history with
`python scripts/release_history.py`.

To reproduce the Agentic Vault v0.82.0 to v0.83.0 update (covering v0.82.1,
v0.82.2 and v0.83.0) from the prior Atlas snapshot, run
`python scripts/update_av0830_references.py --av-repo <checkout>` with both
public tags available. The dry run repins every prior vault citation (502 active
rows), adds Agentic Vault uses for six already-registered sources (`via-align`,
the proactive-agent discussion video with its `&t=1966s` variant key, `astra-spec`,
`spannercg`, `arXiv:2612.17605`, and the Google Cloud Spanner code-graph post with
its `?hl=en` variant key), and registers `arXiv:2611.05731` (*Prospective Memory
for Proactive LLM Agents*). Verify the commit, then use `--apply` to update the
registry. Run `python scripts/render_cards.py 802` and review the preview before
repeating that command with `--apply`. Rebuild the release history with
`python scripts/release_history.py`.

To reproduce the Agentic Vault v0.81.0 to v0.82.0 update from the prior
Atlas snapshot, run `python scripts/update_av0820_references.py --av-repo <checkout>`
with both public tags available. The dry run repins every prior vault citation
and registers the Model Context Protocol specification, the OWASP agentic
applications list (ASI06), datasketch, and the dedup-first consolidation papers
arXiv:2605.08538 and arXiv:2612.15556; Graphiti gains the v0.82.0 bi-temporal
citation. Verify the commit, then use `--apply` to update the registry. Run
`python scripts/render_cards.py 756 757 758 759 760` and review the previews
before repeating that command with `--apply`.

To reproduce the Node PG Defense v0.25.0 to v0.26.0 update from the prior
Atlas snapshot, run `python scripts/update_npd0260_references.py --npd-repo <checkout>`
with both release tags present. The dry run checks the two public commits,
repins 282 existing citations and adds two citations for the via-align project.
Review the report before repeating the command with `--apply`. Preview card 761
with `python scripts/render_cards.py 761`, then apply the reviewed preview with
`python scripts/render_cards.py 761 --apply`. Rebuild the release history with
`python scripts/release_history.py`.

To reproduce the EPCIS & CBV v0.10.0 update from the v0.9.0 Atlas snapshot,
run `python scripts/update_epcis0100_references.py --epcis-repo <checkout>`.
The checkout must contain both public tags. Review the preview before adding
`--apply`. This repins 99 existing citations and registers three new sources
(astra-spec, Anthropic FlashProve, SpannerCG) with one citation each. The
EPCIS axis has 83 sources and 97 citations. Generate the three procedural
card previews with `python scripts/render_cards.py 797 798 799`, review the
previews, repeat the command with `--apply` and run
`python scripts/release_history.py` with full Atlas history.

To reproduce the EPCIS & CBV v0.9.0 update from the v0.8.0 Atlas snapshot,
run `python scripts/update_epcis090_references.py --epcis-repo <checkout>`.
The checkout must contain both public tags. Review the preview before adding
`--apply`. This repins 77 existing citations, adds 22 citations across five
existing sources and 17 new ones, and preserves the other plugins' uses.
The EPCIS axis has 80 sources and 94 citations. The Bayesian Blocks paper
is classified as background for the time-gap comparison.

Generate the 17 procedural card previews with
`python scripts/render_cards.py 772 773 774 775 776 777 778 779 780 781 782 783 784 785 786 787 788`.
Review the previews, repeat the command with `--apply` and run
`python scripts/release_history.py` with full Atlas history.

To reproduce the Node PG Defense v0.27.0 to v0.30.0 update, start from the
previous Atlas snapshot with both published release tags available
in the plugin checkout. Preview
`python scripts/update_npd0300_references.py --npd-repo <checkout>` and add
`--apply` after checking the report. The update checks 298 citations, moves
294 to new line numbers and adds 27 citations across 8 existing and 13 newly cataloged sources.
It covers run comparisons, file verification and single-use admission.
CHAINIAC documents the scope of independent verification as background.
Existing artwork retains its original generation evidence.
Preview `python scripts/render_cards.py 806 807 808 809 810 811 812 813 814 815 816 817 818`.
After visual review rerun the same command with `--apply` and regenerate the
release history using `python scripts/release_history.py`.

To reproduce the Node PG Defense v0.26.0 to v0.27.0 update from the prior
Atlas snapshot, run `python scripts/update_npd0270_references.py --npd-repo <checkout>`
with both release tags present. The dry run checks the two public commits,
repins 284 existing citations, appends nine v0.27.0 rows to the BioQ, AstroQ,
OpenSSL 3.5 advisory, KISA KNVD, brianc/node-postgres and PostgreSQL 18.6
release sources (adding the BioQ and AstroQ OpenAPI and OpenSSL SecAdv
2026-11-17/24 keys) and registers four IACR ePrint papers and PostgreSQL
CVE-2026-19385. Review the report before repeating the command with `--apply`.
Preview cards 767 768 769 770 771 with
`python scripts/render_cards.py 767 768 769 770 771`, then apply the reviewed
previews with `--apply`. Rebuild the release history with
`python scripts/release_history.py`.

To reproduce the Decision Router v0.16.0 to v0.17.0 and EPCIS & CBV v0.7.0 to
v0.8.0 update from the prior Atlas snapshot, run
`python scripts/update_dr0170_epcis080_references.py --dr-repo <checkout> --epcis-repo <checkout>`
with both release tags present. The dry run repins every prior decision-router
and EPCIS citation, adds decision-router and EPCIS uses to the existing
via-align source and registers the Perplexity Hydra technical report and
repository. Review the report before repeating the command with `--apply`.
Preview cards 762 and 763 with `python scripts/render_cards.py 762 763`, then
apply the reviewed previews with `python scripts/render_cards.py 762 763 --apply`.
Rebuild the release history with `python scripts/release_history.py`.

The registry is not a live literature index. New versions and new uses may warrant
review after explicitly stating their difference from the prior reference.

## License

The collection includes generated illustrations and procedural 3D renders made with the Atlas studio. The
[prompt set](docs/card-artwork-unique-prompts.json) records each source's specific
concept, exact prompt and evidence; [media/cards](media/cards/) contains the
optimized dedicated WebP files. These are editorial concept
illustrations, not figures reproduced from the cited papers.
The active manifest preserves generation-time `generationEvidenceUrls` separately
from `currentEvidenceUrls`; the legacy `evidenceUrls` field follows the latter.
Updating a citation snapshot changes neither original image prompts nor image bytes.
Full-resolution generation originals stay outside the public asset graph.

The first artwork iteration is preserved in [the archive](docs/artwork-v1-media/).

MIT for this site's original code. Source titles and citation metadata identify
their respective authors/projects; follow each upstream's license for its code or text.

### BarcodeQA axis

[Browse BarcodeQA references](https://technoetic.github.io/reference-atlas/?view=sources&plugin=bqa) · [Portfolio](https://technoetic.github.io/ax-portfolio/#sbqa). This initial axis curates 15 background references from the [v0.2.0 bibliography](https://github.com/Technoetic/bqa/blob/e3680f7b54b0fdf41c0a8cefeb237aa6a18384ee/docs/references.md), including GS1/ISO guidance, printer documentation, decoding research and open-source tools. Digital pre-print checks are not certified physical print grading. Existing source identities and artwork are reused only for the same source; new sources use the text fallback.
