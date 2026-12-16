# Reference Atlas — research map and source library

## Intent

A visually assertive, Korean-first public catalog of the papers, public
projects, specifications and official documents cited by five repositories
(`Agentic Vault`, `Semantic Crosscheck`, `Node PG Defense`, `Agentic Vault Decision Router`
and `EPCIS`). Publish to
`https://technoetic.github.io/reference-atlas/`. Future improvement research must
check the registry before describing a source as newly referenced.

## Experience

The home canvas connects five hubs in a pentagon to up to 300 sources. Reserve a
coloured point for each repository with an exclusive source, then favour shared
sources and fill the remaining space in rounds. Each shared point connects to
every repository that cites it. Legend links open the matching collection. Light travels
along the paths. Reduced motion keeps the scene static. Animation pauses when
the page is hidden or the map leaves the viewport.

Hover or keyboard focus reveals the source title and highlights its connections.
Clicking or tapping a point opens its details immediately. With the map focused,
arrow keys move between sources and Enter opens the active source. Use `+` and
`-` to zoom, drag to pan after zooming in, and press `0` to reset. The source
library provides topic filters for the full catalog. Shared URLs with a `tag`
parameter retain their topic.

Use `?view=sources&plugin=epcis` for manufacturing traceability. Legacy `plugin=pg-traceability` and `compare=pg-traceability` map to the same EPCIS axis.
A repository name or slug selects its citations in library search. A GitHub URL
selects its collection only if there is no exact source match. This preserves
existing links to Agentic Vault as a cited project. The duplicate checker's
identity rules stay intact. All ten repository pairs remain selectable, including
pairs with no shared references.

The application has query-addressed views `?view=atlas` and `?view=sources`.
Search, plugin/type facets, title/year sort, source-detail evidence, and
downloadable registry remain available. Legacy `?view=check` links resolve to
the source library using `replaceState`, preserving filters, source details,
build parameters and fragments. They do not create an extra history entry.
There is no browser candidate-check form or check navigation. Counts come from the catalog.
Never invent statistics, citations, adoption levels or publication years.

## Data contract

`data/catalog.json`: `{schemaVersion:1, updatedAt, snapshots, sources:[]}`.
Each source: `{id,kind,title,url,year,tags,keys,aliases,uses,note?}`.
Published kinds: `paper`, `project`, `article`, `format`. Official articles
have their own facet and counts; they do not inflate paper/project/format totals. A use has
`{plugin,role,evidence:[{file,line,url,excerpt}]}`; plugin is `agentic-vault`,
`semantic-crosscheck`, `node-pg-defense`, or `agentic-vault-decision-router`, role is `reference`, `background`, or `unresolved`.
Evidence URLs pin the source plugin commit. `year` may be null. An arXiv-derived
year is a registration-year hint, not a journal publication claim.

Canonical keys: `arxiv:YYMM.NNNNN`, `doi:lowercase`,
`github:owner/repo`, `name:normalized name`, `url:normalized URL`.
Cross-plugin duplicates merge into one source with multiple uses. The curation
input keeps `research-name` mentions and their pinned evidence for later review.
The map, library, download files and their metrics omit these mentions.
`data/excluded-sources.json` lists sources whose original link returns HTTP 404
or 410, each with a reason, a check date and the checks behind it. The same public
outputs omit them, while the curated record stays in the registry for audit. CI
rebuilds the catalog with this list, and the delivery tests fail if an excluded
source reappears. A plugin citation that later uses a different, working URL is
a different identity and is published normally.
An article URL and a repository identity stay distinct even when the article
discusses that project; a shared topic is not evidence of an identity alias.

Artwork remains one separately generated raster per commissioned source; a
source without commissioned artwork uses a text fallback. Active provenance
retains `generationEvidenceUrls` as generation-time history, and exposes
`currentEvidenceUrls` plus legacy `evidenceUrls` for the current citation snapshot.
Snapshot updates do not rewrite original prompts or regenerate prior images.

`src/core/identity.mjs` exports `canonicalKey(input)` returning
`{key,kind,canonicalUrl}` or null. `src/core/catalog.mjs` exports
`findMatches(catalog,input)` returning `{status,key,matches}` where status is
`known`, `possible`, `not_found`, or `invalid`, and
`filterSources(catalog,{plugin,kind,query,sort,tag})` returning an array.
Plugin and kind filter `all` means no restriction; plugin `shared` means two or more plugins.

## Scope and safeguards

Catalog snapshots are published sources, not a live citation index. Do not treat
code dependencies/CI tooling as research inspirations. Preserve background and
unresolved items separately. Preserve source aliases and decision explanations.
The standalone CLI lookup runs locally and never sends candidates to an API.
An existing paper may be reviewed again for a new version or question if its delta is stated.

The research map, source library, JSON/CSV downloads and Python duplicate-check
CLI share one registry. Removing the browser check feature does not remove
canonical identities, aliases, registry data, or the research duplicate-check policy.
A catalog update leaves each cited repository and its release tags unchanged.

## Delivery and verification

Buildless source, Node standard-library content-hashed asset builder, Python
standard-library registry tools. No framework/CDN/runtime dependencies.
GitHub Actions builds/tests and deploys Pages. Browser verification uses Aside.
Meaningful tests cover identity normalization, false duplicate collisions,
cross-plugin merge/evidence, query/filter behavior, legacy-route canonicalization,
and build-update transitions. The version service retains generic draft protection
for future editable screens; the current public screens are read-only. Verify actual
published HTML, asset graph, JSON, deep links, history, missing asset 404, and
standalone CLI duplicate examples.
