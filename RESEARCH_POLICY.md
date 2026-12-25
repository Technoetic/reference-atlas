# Before you recommend a source

This is for research on improving Agentic Vault, Semantic Crosscheck, Node PG Defense, Decision Router, EPCIS & CBV or BarcodeQA. It stops a paper or project from being presented as new when one of the six repositories already uses it. It does not forbid reading something again.

## 1. Ask the atlas

```sh
python -X utf8 scripts/check_references.py --published --url "https://arxiv.org/abs/2502.12110" --json
```

Repeat `--url`, or pass `--input FILE` with one candidate per line. Different addresses of one paper, letter case and moved GitHub repositories are handled for you, so do not compare addresses yourself.

If a name gives `possible` or `not_found`, find the arXiv number, DOI or GitHub address and ask again with that. A name alone is weak evidence.

## 2. Act on the answer

| Answer | What to do |
|---|---|
| `known` | Read what it was used for and the quoted lines. Do not present it as a new find. |
| `possible` | Open the entry and decide whether it is the same work. |
| `cited` | A document already mentions it. Read that line first. |
| `not_found` | You may say "not in the Reference Atlas on this date". Do not say that it is new: a repository may have read it without writing it down. Look at the research notes too. |
| `invalid` | Give a full address, a number or a title. |

A known source is worth another look when there is something new to say: a later version, another use, or a part that was left out before. State what was used so far, what is new, and how you would test it.

If the catalogue cannot be read, say so. Do not treat it as "not found".

## 3. Write down what you asked

Record the date or the `catalogUpdatedAt` value, each candidate with its answer, the earlier use, and what is new.

The atlas answers questions about sources. It does not approve changing a repository, publishing or contacting anyone.
