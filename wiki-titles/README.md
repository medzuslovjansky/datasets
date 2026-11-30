---
pretty_name: Slavic Wikipedia titles aligned
language: [isv, en, ru, be, be-tarask, uk, rue, pl, csb, szl, cs, sk, hsb, dsb, sl, hr, bs, sr, sh, mk, bg, cu, rsk]
license: [cc0-1.0, cc-by-sa-4.0]
configs:
  - config_name: titles
    data_files: data/titles.tsv
    sep: "\t"
  - config_name: titles_isv
    data_files: data/titles-isv.tsv
    sep: "\t"
  - config_name: redirects
    data_files: data/redirects.tsv
    sep: "\t"
  - config_name: views
    data_files: data/views.tsv
    sep: "\t"
---

# wiki-titles

The title of one subject in each Slavic Wikipedia, side by side, the other names those Wikipedias redirect to it, and how much each article is read.

| File | What | Source | Licence |
|---|---|---|---|
| `data/titles.tsv` | one row per Wikidata item, the title of its article in each Slavic Wikipedia (and English) | `wikidatawiki` `wb_items_per_site` | CC0 |
| `data/titles-isv.tsv` | the rows of it that have an Interslavic title | same | CC0 |
| `data/redirects.tsv` | other names of the same articles: `qid`, `lang`, `title`, one row per redirect | `{lang}wiki` `redirect` + `page` | CC BY-SA 4.0 (Wikipedia dumps) |
| `data/views.tsv` | how many times the article of each item was read in one month, one column per Wikipedia | Wikimedia `pageview_complete` | CC0 |
| `data/MANIFEST.tsv` | row count and sha256 of each file | | |
| `data/SOURCES.tsv` | the dumps read, each with the sha1 Wikimedia published for it (the pageview dump has none: its sha1 is of the bytes read) | | |
| `data/VERSION` | date of the Wikidata dump read; also the name of the tag | | |

Every publication is a commit on `main`, tagged with the date of the Wikidata dump it read (`2026-11-01`; a second publication for the same date gets `.2`). `main` moves; to get the same data later, use a tag or a commit. See [LICENSE.md](LICENSE.md) for the terms.

## titles

Columns: `qid`, then `isv en ru be be-tarask uk rue pl csb szl cs sk hsb dsb sl hr bs sr sh mk bg cu rsk`. An empty cell means the item has no article there.

A row is kept when the article exists in at least one East, one West and one South Slavic Wikipedia (`ru be be-tarask uk rue rsk` / `pl csb szl cs sk hsb dsb` / `sl hr bs sr sh mk bg cu`), or when it exists in the Interslavic one. The grouping is ours: Church Slavonic (`cu`) is counted South and the Rusyn Wikipedias (`rue`, `rsk`) East. That leaves about 395 thousand rows; the other items with two or more Slavic articles (1.76 million in all) are known to one or two branches only. Pages outside the article namespace (categories, templates, project pages) are dropped. Titles are as Wikipedia spells them, disambiguation brackets included (`Mars (planeta)`).

Alternative names (`Чешская Республика`, `ČR` for `Чехия`) are in `redirects`. The Serbian Wikipedia titles are Cyrillic, the Serbo-Croatian and Croatian ones Latin.

## redirects

Every article-namespace redirect of the 22 Slavic Wikipedias that points to a whole article of `titles`; redirects to a section are dropped, and English redirects are not collected. About 4.8 million rows, half of them from the Serbo-Croatian Wikipedia, which keeps a Cyrillic and a Latin redirect for most names. Some redirects are misspellings, old names or noise (`HomePage`). They come from each Wikipedia's latest dump, which can be one run older than the Wikidata dump.

## views

Columns: `qid`, then the Slavic columns of `titles` (`isv ru … rsk`, no `en`). A cell is the number of views of the article in that Wikipedia in one month; an empty cell means none, or no article. The month is that of the latest monthly dump out when the build runs, named in its URL in `data/SOURCES.tsv`; on the 3rd it is often the month before last (the dump of October 2026 came out on 20 November). Views of a redirect are added to its article through `redirects.tsv`; only the counts are published, so `views.tsv` stays CC0. Only views by people count: Wikimedia files crawlers and bots it detects separately, and those are left out. The main page (`Q5296`) is left out. A row is an item of `titles` that was read at all.

The Russian Wikipedia has about 60 % of all views, so compare within a Wikipedia rather than summing raw counts.

## Source

Built by [`wiki-titles`](https://github.com/medzuslovjansky/datasets/tree/main/wiki-titles) in medzuslovjansky/datasets, run on the 3rd and the 22nd of each month, after the Wikidata dumps of the 1st and the 20th, by its [`publish`](https://github.com/medzuslovjansky/datasets/actions/workflows/publish.yml) workflow. The description of a commit made by the workflow links to its run.
