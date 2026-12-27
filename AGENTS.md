# Rules for changing the Reference Atlas

The atlas is a static site and one data file. [README.md](README.md) says what it is for. Everything merged into `main` is published a few minutes later.

## Rules

1. **Public facts only.** Entries come from the public documents of the seven repositories in `src/core/repositories.mjs`. No company data, secrets, personal details or paths of a local computer, in data, code or commit messages.
2. **Leave the seven repositories alone.** If one of their documents is wrong, write a `caution` on the entry and tell the repository's owner. Do not edit it as part of work here.
3. **Every quotation points to a fixed commit** and stands in that document word for word.
4. **One source, one entry.** Sources are the same when an identifier or address is the same. A similar title is not enough. The `keys` of an entry are addresses of that one source, so two documents never share an entry. A paper and its code, or a paper and the draft standard made from it, are two entries joined by `related`. A page or a single notice that belongs to an entry is a row in `cited`. An issue or a file counts as its code repository.
5. **Say only what the quoted lines and the original say.** A citation is not proof that code was copied or a result reproduced. Leave out a year, author or number that nobody gives.
6. **"Not found" is not "new".** It means that this catalogue does not have the source.
7. **Every public entry has its own picture.** Never reuse one for another entry: [docs/art-studio.md](docs/art-studio.md).
8. **An entry leaves the public list only when its original address answers 404 or 410.** Its record stays in the registry. Deleting a record is the owner's decision.
9. **The app loads nothing from other hosts:** no framework, CDN, font, tracker or package.
10. **GitHub Pages is the only place the atlas is published.** Do not put a copy anywhere else.
11. **Look at pages with the Aside CLI** on the maintainer's computer. Do not add Playwright or another browser package.

## Add a source

All data changes go through one tool. Its output is in Korean, and `--help` describes every step.

```sh
git fetch origin
python -X utf8 scripts/registry.py scan --out sheet.json
```

`git fetch` matters: the list of updates is counted from `origin/main`, and an old one makes a different file. It needs the whole history, so in a shallow clone the tools stop before they write anything; `git fetch --unshallow` gets the rest. `scan` reads the documents of the pinned releases and drafts a card for every address that has no entry yet, and for every standard and vulnerability number that stands only in the code. Titles, years and authors come from the publisher's records, quotations from the documents. A paper gets both of its official numbers, arXiv and DOI, when both carry the same title. What becomes a card:

| In the document | Card |
|---|---|
| A source cited for its content | yes |
| A paper named by its number, or a standard with what was taken from it | yes |
| A standard that is only named | no, `reason` is `mentioned` |
| A tool cited as a reference, or used in the repository's tests | yes |
| A vulnerability number | no, `reason` is `vulnerability`. Cards of this kind are from before this rule |
| A standard that is named only in the code | no, `reason` is `mentioned` |
| A page, an API reference or a single notice that belongs to a source with an entry | no, `reason` is `part`, and `see` names the entry |
| A tool that appears only in install or run instructions | no, `reason` is `tool` |
| The address of a service | no, `reason` is `service` |
| The front page of a site | no, `reason` is `front`, and `see` names the entry of the page that was read |
| A name without an address | no: a record of the kind `research-name`, shown as `named` |
| An address that no longer opens | no, `reason` is `gone` |

Then:

1. Open each original and its quoted lines, and fill in the blanks of `sheet.json`:
   - `summary`: what the source is. One Korean phrase of 15 to 90 characters that ends in a noun, without a full stop.
   - `purpose`: what the repository used it for. One or two Korean sentences of 20 to 180 characters that end in "니다."
   - `status` and `tags`: one status and one to three topics, from the lists at the top of the sheet. If two statuses seem to fit, take the weaker one.
   - If the address should not become an entry, fill in only `reason`. If it is another address of an existing entry, fill in only `see`. `scan` fills in `see` itself when it knows the entry by another number.
2. Check and store it. Nothing is written while a rule is broken.

   ```sh
   python -X utf8 scripts/registry.py apply sheet.json
   ```

3. Draw a picture for every entry that `apply` lists as having none.

A new release of a cited repository needs no hand work: the daily job moves its quotations. It reports new addresses and leaves them to `scan`.

## Correct a source

```sh
python -X utf8 scripts/registry.py open arxiv:2502.12110 --out sheet.json
```

Change the sheet and `apply` it as above. An address or a number works in place of the id. `apply` prints every changed title, address, year, author, number and status as old → new: read these lines, because no test knows the right year. `check --facts ID` asks the publisher again and prints what differs, and without an id it asks about every card. That is slow, because every host gets a pause between two questions. `check --facts --since origin/main` asks only about the cards you changed, at most 60 of them; the pull request does the same and writes the answers into the summary of its run. Use `gone ID 404` when an original address has disappeared, and `back ID` when it works again.

## When `main` moved while you worked

Every data change writes the same line of the registry, so a merge always conflicts there. Do not repair the JSON by hand. The sheet can be applied again:

```sh
git fetch origin
git merge origin/main
git restore --source=origin/main --staged --worktree -- data docs/artwork.json media/cards src/core/release-index.mjs src/screens/artwork-index.mjs
python -X utf8 scripts/registry.py apply sheet.json
```

`apply` moves the quotations of the sheet to a release that came out meanwhile. Then draw the pictures that it lists as missing, add the changed files and commit the merge. Keep the sheet until your change is in `main`. Git ignores it.

## Where things are

| Path | What it is |
|---|---|
| `data/registry.source.json` | Every record. Changed only by `registry.py` and the daily job |
| `data/excluded-sources.json` | Records whose original address is gone |
| `data/catalog.json`, `data/catalog.csv` | Public files made from the two above: [docs/data.md](docs/data.md) |
| `src/core/release-index.mjs`, `src/screens/artwork-index.mjs` | Also made by the tools |
| `src/core/` | Rules and words that the browser and the Python tools share: repositories, labels, identifiers, search |
| `src/app.mjs`, `src/screens/`, `src/services/`, `styles/` | The app |
| `scripts/build.mjs`, `scripts/pages/` | The site build, with one static page per source |
| `scripts/covers/`, `docs/artwork.json`, `media/cards/` | The pictures |
| `tests/fixtures/` | Cases that both languages must answer in the same way |

Looking up a source exists twice, in `src/core/` for the browser and in `scripts/reference_identity.py` for the command line. Change both together. The tests compare them on thousands of inputs.

## Check a change

```sh
python -X utf8 -m unittest discover -s tests -p "test_*.py"
node --test
python -X utf8 scripts/registry.py check --quotations
node scripts/build.mjs
```

The pull request runs the same checks, the Python tests also on Windows, and makes the public files again to compare them. Send every change as a pull request and merge it with a merge commit or a squash. GitHub itself asks for less: `main` accepts any commit on which the required checks `build` and `windows` passed. Nobody can force a push or delete the branch, administrators included. The daily job uses this: it moves `main` to its own commit after both checks passed there. GitHub does not count the jobs of its run by themselves, so the job writes their two results down as commit statuses first.

After a deployment, `scripts/check_site.py` compares the published site with the build. A red run named "live" means that readers see something else than what was built. The daily job reports the last failed deployment in the issue.

GitHub stops scheduled runs after 60 days without activity in a public repository. If the daily job has not run for a while, start it again on the Actions page.
