# Reference Atlas

[한국어](README.ko.md)

Seven public repositories cite papers, open-source projects, standards and official documents. All seven are made by Technoetic, and all are plugins for the coding agents Claude Code and Codex. The atlas shows each of those sources once, with the lines that cite it and what it was used for. Its main use is one question: **has this source already been used, and where?**

**[Open the atlas](https://technoetic.github.io/reference-atlas/)** · [every source on one page](https://technoetic.github.io/reference-atlas/s/) · [JSON](https://technoetic.github.io/reference-atlas/data/catalog.json) · [CSV](https://technoetic.github.io/reference-atlas/data/catalog.csv)

The app and its descriptions are in Korean. Titles and quoted lines stay in their original language.

| Repository | What it does |
|---|---|
| [Agentic Vault](https://github.com/Technoetic/agentic-vault) | File-based memory that lasts between sessions of a coding agent |
| [Semantic Crosscheck](https://github.com/Technoetic/semantic-crosscheck) | Checks an ontology, a semantic layer and a PostgreSQL database against each other |
| [Node PG Defense](https://github.com/Technoetic/node-pg-defense) | SQL injection and post-quantum TLS rules for Node.js and PostgreSQL |
| [Decision Router](https://github.com/Technoetic/decision-router) | Finds the decision model or the tool that fits a request |
| [EPCIS & CBV](https://github.com/Technoetic/epcis-cbv) | Manufacturing traceability with GS1 EPCIS 2.0 on PostgreSQL |
| [BarcodeQA](https://github.com/Technoetic/bqa) | Validates and reads the 1D and 2D barcodes on manufacturing labels |
| [Agent CLI Kit](https://github.com/Technoetic/agent-cli-kit) | Designs, scaffolds, runs and audits read-only remote-query CLIs for coding agents |

## Look something up

Browse the [library](https://technoetic.github.io/reference-atlas/?view=sources) by repository, kind or topic. A [lookup link](https://technoetic.github.io/reference-atlas/?view=sources&q=arXiv+2502.12110) can carry a title, web address, arXiv number, DOI, GitHub address or RFC, ISO or CVE number in its `q` parameter. The arXiv, DOI, conference and PubMed addresses of a paper lead to one entry when they are known to be the same paper. The name of one of the seven repositories, such as `EPCIS`, lists what it cites. Any other words are searched in titles, descriptions and quoted lines, in Korean or English.

From a terminal you need Git and Python 3.10 or later, and nothing else. If `python` is not found, type `python3`. This downloads the scripts without the pictures:

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/Technoetic/reference-atlas
cd reference-atlas
git sparse-checkout set scripts src/core
python -X utf8 scripts/check_references.py --published --url "https://arxiv.org/pdf/2502.12110v7"
```

`--published` downloads the current public catalogue. What you ask about is never sent anywhere. The terminal compares addresses, numbers and names; to search by topic, use the site. `--input FILE` asks about many sources, one per line.

The answers are in Korean and start with one of these words, as in `[known]`:

| Answer | What it means |
|---|---|
| `known` | The address or number belongs to an entry. |
| `possible` | Something close exists: a similar name, another version, a page about the same work or standard, or a known address inside a longer text. Open it and compare. |
| `cited` | There is no entry, but a repository's document or code mentions it or another version of it. The answer names the line. |
| `not_found` | It is not in this catalogue. That does not prove the source is new. |
| `invalid` | The input could not be read as a source. |

The exit code is `0` when everything was answered, `2` when the catalogue could not be read, and `4` when an input was `invalid`. With `--fail-on-known` it is `3` as soon as one source is `known`, even if another input was `invalid`.

For a program, add `--json`: the answers and the error messages are then JSON. Output is UTF-8. Windows PowerShell 5.1 garbles Korean when it passes output on to another command: add `--ascii`, which writes the JSON without any Korean letters.

## What an entry tells you

- **What it is:** title, kind, year, the first author of a paper, and one sentence in Korean.
- **What it was used for:** for each repository, a short description and one of five statuses: applied, partly applied, compared, background, or a tool used in a test.
- **Where:** the quoted lines, each linked to its file and line in a fixed commit. The link keeps working after the repository changes.

## What it does not tell you

- It knows the sources and numbers in the public documents of the seven repositories, and the standards and vulnerability numbers in their code. Something that was read but never written down is not here.
- A citation is not proof that code was copied or that a result was reproduced.
- The Korean sentences were written by an AI model from the quoted lines and checked by other AI runs and by tests. No author of a source reviewed them, and they can be wrong. The quoted lines are exact copies, so trust those first.
- The picture on a card is an illustration, not a figure from the source.

## How it stays current

- **Daily:** a job looks for new releases of the seven repositories, moves every citation to the new release, and compares each quoted line with the document it came from.
- **Weekly:** a job asks every source address whether it still answers.
- When something needs a person, the job writes it into [one open issue](https://github.com/Technoetic/reference-atlas/issues?q=label%3Aatlas-audit). New sources are added by pull request, never automatically.
- The [About page](https://technoetic.github.io/reference-atlas/?view=about) shows which release of each repository was read and whether a newer one is out.

## Report a mistake

[Tell us what is wrong](https://github.com/Technoetic/reference-atlas/issues/new/choose), in Korean or English. Every entry also has a link that opens the form with that entry filled in. For a security problem, see [SECURITY.md](SECURITY.md).

## Reuse

The code, the Korean descriptions and the pictures are under the [MIT License](LICENSE). Titles and quoted lines belong to their authors. To cite the atlas, use "Cite this repository" on GitHub and add the date of the data, which the JSON calls `updatedAt`. It changes often, so link a commit when readers must see exactly what you saw.

[docs/data.md](docs/data.md) explains every field of the JSON and CSV files, and what changed on 25 December 2026.

## Work on it

You need Python 3.10 or later and Node.js 24 or later. There is nothing to install.

```sh
python -X utf8 -m unittest discover -s tests -p "test_*.py"
node --test
node scripts/build.mjs
python -m http.server --bind 127.0.0.1 --directory dist 8000
```

The last command shows the built site at http://127.0.0.1:8000/. Only drawing a new card picture needs more packages.

- [AGENTS.md](AGENTS.md): how to add or correct a source, and the rules every change follows
- [docs/art-studio.md](docs/art-studio.md): card pictures
- [RESEARCH_POLICY.md](RESEARCH_POLICY.md): checking a source before recommending it
