---
pretty_name: Interslavic Wikipedia corpus
language: [isv]
license: cc-by-sa-4.0
configs:
  - config_name: corpus
    data_files: data/corpus.jsonl
---

# isvwiki-corpus

Every article of [isv.wikipedia.org](https://isv.wikipedia.org) as plain text.

| File | What | Licence |
|---|---|---|
| `data/corpus.jsonl` | every article as plain text, from the CirrusSearch dump of `isvwiki` | CC BY-SA 4.0 |
| `data/MANIFEST.tsv` | row count and sha256 of each file | |
| `data/SOURCES.tsv` | the dated dump read and its sha256 | |
| `data/VERSION` | date of the dump read; also the name of the tag | |

Every publication is a commit on `main`, tagged with the date of the dump it read (`2026-11-10`; a second publication for the same date gets `.2`). `main` moves; to get the same data later, use a tag or a commit. See [LICENSE.md](LICENSE.md) for the terms.

## corpus

One JSON object per article: `page_id`, `qid` (or null), `title`, `redirects` (titles that redirect here, often the Cyrillic spelling), `categories`, `timestamp`, `text`.

`text` is what CirrusSearch indexes: no markup, no paragraph breaks, reference lists included. It is the article as its authors wrote it, and the spelling is theirs: mostly standard Latin, but some articles are written in Cyrillic or in the etymological alphabet, and quotations in other languages are kept as they are.

## Source

Built by [`isvwiki-corpus`](https://github.com/medzuslovjansky/datasets/tree/main/isvwiki-corpus) in medzuslovjansky/datasets, run daily, publishing when the Wikipedia dump changed (they appear weekly), by its [`publish`](https://github.com/medzuslovjansky/datasets/actions/workflows/publish.yml) workflow. The description of a commit made by the workflow links to its run.
