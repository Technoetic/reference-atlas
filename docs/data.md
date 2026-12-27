# Data format

Two public files hold the same sources. Both are made from `data/registry.source.json` by `python -X utf8 scripts/registry.py build` and are never edited by hand.

- [`catalog.json`](https://technoetic.github.io/reference-atlas/data/catalog.json): everything the app knows
- [`catalog.csv`](https://technoetic.github.io/reference-atlas/data/catalog.csv): one row per source, for spreadsheets

`schemaVersion` changes only when a program written for the old shape would break. New fields may appear at any time, so ignore the ones you do not know.

On 25 December 2026 three fields went away:

| Former field | Use now |
|---|---|
| `note` of a source | `summary` for what the source is, `purpose` and `status` of each use for what was taken |
| `sourceLinkType` of a source | nothing: `url` is always the original |
| `identityResolutions` | `keys`: a former name of a repository is one more key of its entry |

## catalog.json

| Field | Content |
|---|---|
| `schemaVersion` | `1` |
| `updatedAt` | When the registry last changed, with time zone |
| `terms` | How the data may be reused: `license`, `url` and a Korean `text` |
| `snapshots` | For each repository: `name`, `version`, `commit` and `url` of the release that was read |
| `historicalSnapshots` | Older releases that some quotations still point to, because the text is gone from the newer documents |
| `method` | In Korean: how sources are told apart, what is covered, what the year means, what a missing source means, who wrote the descriptions |
| `topics` | The topics in use, each with a `name` and a `text` that says what belongs there |
| `tagAliases` | Topic names of earlier versions and the topic each one leads to now, so that old links keep working |
| `counts`, `countsByPlugin` | Sources by kind, `total`, `shared` (used by more than one repository) and `citations` (quotations) |
| `cited` | Addresses, numbers and names in the documents, and standards and vulnerability numbers in the code, that have no entry of their own |
| `sources` | The entries |

### A source

| Field | Content |
|---|---|
| `id` | Stable name such as `arxiv:2502.12110`, `doi:10.1145/…`, `github:owner/repo` or `url:https://…` |
| `kind` | `paper`, `project`, `article` or `format` (a standard or specification) |
| `title` | Title in the original language. A vulnerability has the title of its CVE record or of the project's own notice. Where neither gives one, the atlas uses a short name of its own |
| `url` | Address of the original |
| `year` | A number, or `null` when it is unknown or the document keeps changing |
| `yearBasis` | What the year stands for; present whenever `year` is a number |
| `firstAuthor`, `authorCount` | From the publisher's record; not every source has them |
| `summary` | One Korean sentence that says what the source is |
| `tags` | One to three names from `topics` |
| `keys` | Every identifier that leads here, such as the arXiv, DOI, conference and PubMed addresses of one paper. No key belongs to two entries. An ISO or IEC standard is `iso:` and its number without the year, such as `iso:15415` or `iso:8601-2` |
| `aliases` | Other names the documents use |
| `related` | Entries that belong together, such as a paper and its code |
| `uses` | One item per repository that cites it |

`yearBasis` has three values: `first-version` is the year of the first public version, `published` the year of publication, and `created` the year a code repository was made.

### A use

| Field | Content |
|---|---|
| `plugin` | `agentic-vault`, `semantic-crosscheck`, `node-pg-defense`, `decision-router`, `epcis`, `bqa` or `agent-cli-kit` |
| `status` | How it was used, see below |
| `role` | `reference` or `background`: an older, coarser label kept for programs that read it. Use `status` |
| `purpose` | In Korean: what the repository used it for |
| `caution` | In Korean, only when the repository's document gives a wrong title, number or address |
| `evidence` | The quotations: `file`, `line`, `url` and `excerpt` |

| `status` | Label in the app | Meaning |
|---|---|---|
| `applied` | 반영 | Its method, rule, value or check went into the repository's code, rules or procedure |
| `partial` | 일부 반영 | Only a part was taken, or the idea was built differently |
| `compared` | 비교·검토 | Weighed as an alternative, reviewed and not used, or named as a limit or counterexample |
| `background` | 배경 | Explains, motivates or defines something, or is only named as something the design looked at |
| `tool` | 도구·시험 자료 | A tool, dataset or baseline that was run in a test or comparison |

A quotation is copied from the document. Line breaks and repeated spaces become one space, the quote or comment signs of a continued line are left out, and so is the last `|` of a table row. ` … ` marks a part that was cut. A quotation that covers several lines also has `lineEnd`.

`url` names the first line in a fixed commit. GitHub shows a Markdown file as a page and then ignores the line, so the app opens the same address with `?plain=1` before the `#`.

When the text is no longer in the current release, the quotation has `historical: true` and the `version` it comes from.

### A row in `cited`

`keys`, `title`, `uses` (places without quotations: `file`, `line`, `lineEnd` when the place has several lines, and `url`), `see` (the entry it belongs to, or `null`) and `reason`:

| `reason` | Meaning |
|---|---|
| `vulnerability` | A vulnerability number |
| `tool` | A program that is only installed or run |
| `service` | The address of a service |
| `identifier` | An address used as a name, not as something to read |
| `code` | The code of a paper. When the paper has an entry, `see` leads to it |
| `part` | A page or a single notice that belongs to an entry. `see` leads to that entry |
| `convention` | Where a writing or working convention comes from |
| `terms` | Terms of use |
| `mentioned` | A standard that is only named: the document does not say what was taken from it |
| `front` | The front page of a site. `see` leads to the page that was read |
| `corrected` | A number the document got wrong and corrected later |
| `gone` | The original address no longer exists |
| `named` | The document gives a name but no address |

## catalog.csv

UTF-8 with a byte order mark, so that Excel shows Korean correctly. Several values in one cell are separated by `; `, and descriptions of use by ` | `. A cell that a spreadsheet could take for a formula starts with an apostrophe.

| Column | Same as |
|---|---|
| `id`, `kind`, `title`, `summary` | the fields above |
| `year_hint` | `year` |
| `source_url` | `url` |
| `plugins`, `roles`, `statuses` | `plugin`, `role` and `status` of each use, in the same order |
| `evidence_urls` | the address of every quotation |
| `topics` | `tags` |
| `purposes` | `purpose`, each after the name of its repository |
| `year_basis` | `yearBasis` |
| `first_author`, `authors` | `firstAuthor`, `authorCount` |

## Answers of the command line

`python -X utf8 scripts/check_references.py --json` prints one object: `schemaVersion`, `catalogUpdatedAt`, `snapshots` (the release that was read of each repository), `results` in the order you asked, and `notice`, a Korean reminder of what an answer does not prove.

| Field of a result | Content |
|---|---|
| `input` | What you asked about |
| `status` | `known`, `possible`, `cited`, `not_found` or `invalid`, explained in the [README](../README.md#look-something-up) |
| `key` | The identifier the input was read as, or `null` |
| `basis` | Why the answer is what it is, or `null` |
| `matches` | Up to 20 entries, best first, each with the address of its own `page`. For `possible`, each use gives the number of its quotations as `count` instead of `evidence` |
| `matchCount` | How many entries fit in all |
| `cited` | The rows of `cited` that fit |

| `basis` | Meaning |
|---|---|
| `identifier` | The address or number is the same |
| `version` | Another version or language of the same document |
| `related` | Something that belongs together: a fork, a project page, a package, another part of the same standard, a page about the same standard or vulnerability |
| `mentioned` | The input is a longer text, and an address, a number or an `owner/repository` in it is known |
| `name` | Only the name fits |
| `citing` | The address of one of the seven repositories themselves |

## Terms

The code, the Korean descriptions and the pictures are under the [MIT License](../LICENSE). Titles and quotations belong to their authors.
