# Rules for changing the Reference Atlas

The atlas is a static site and one data file. [README.md](README.md) says what it is for. Everything merged into `main` is published a few minutes later.

## Rules

1. **Public facts only.** Entries come from the public documents of the six repositories in `src/core/repositories.mjs`. No company data, secrets, personal details or paths of a local computer, in data, code or commit messages.
2. **Leave the six repositories alone.** If one of their documents is wrong, write a `caution` on the entry and tell the repository's owner. Do not edit it as part of work here.
3. **Every quotation points to a fixed commit** and stands in that document word for word.
4. **One source, one entry.** Sources are the same when an identifier or address is the same. A similar title is not enough. A paper and its code, or a project and an article about it, are two entries joined by `related`.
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
python -X utf8 scripts/registry.py scan --out sheet.json
```

`scan` reads the documents of the pinned releases and drafts a card for every address that has no entry yet. Titles, years and authors come from the publisher's records, quotations from the documents. Then:

1. Open each original and its quoted lines, and fill in the blanks of `sheet.json`:
   - `summary`: what the source is. One Korean phrase of 15 to 90 characters that ends in a noun, without a full stop.
   - `purpose`: what the repository used it for. One or two Korean sentences of 20 to 180 characters that end in "니다."
   - `status` and `tags`: one status and one to three topics, from the lists at the top of the sheet. If two statuses seem to fit, take the weaker one.
   - If the address should not become an entry, fill in only `reason`. If it is another address of an existing entry, fill in only `see`.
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

Change the sheet and `apply` it as above. Use `gone ID 404` when an original address has disappeared, and `back ID` when it works again.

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

The pull request runs the same checks, the Python tests also on Windows, and makes the public files again to compare them. Send every change as a pull request and merge it with a merge commit or a squash. `main` accepts nothing else, except that the daily job may move quotations to a new release after the same checks.

After a deployment, `scripts/check_site.py` compares the published site with the build. A red run named "live" means that readers see something else than what was built.
