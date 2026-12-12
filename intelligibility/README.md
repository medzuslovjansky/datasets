---
pretty_name: Slovosbor intelligibility votes
language: [isv, ru, be, uk, pl, cs, sk, sl, hr, sr, mk, bg, hsb, rue, szl, rsk]
license: cc-by-4.0
configs:
  - config_name: intelligibility
    data_files: data/intelligibility.tsv
    sep: "\t"
    default: true
---

# intelligibility

How well the speakers of each Slavic language understand each Interslavic word: the answers collected by [Slovosbor](https://slovosbor.online), per sense and per language. The method is described on [slovosbor.online/en/data](https://slovosbor.online/en/data).

| File | What |
|---|---|
| `data/intelligibility.tsv` | the answers, from Slovosbor's [export](https://slovosbor.online/api/v0/export/intelligibility.tsv) |
| `data/MANIFEST.tsv` | row count and sha256 of each file |
| `data/SOURCES.tsv` | the export read, and when |
| `data/VERSION` | date of the read; also the name of the tag |

Updated daily. Every publication is a commit on `main`, tagged with the date (`YYYY-MM-DD`); to get the same data later, use a tag.

Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), see [LICENSE.md](LICENSE.md).

## intelligibility

Columns: `steen_id sense_uri isv lang yes dunno no false_friend other_language rare total`. A row is one sense of one word in one language.

- `steen_id`: the `id` of the word in [`interslavic/dictionary-raw`](https://huggingface.co/datasets/interslavic/dictionary-raw) `words.tsv`, where it has one.
- `sense_uri`: the sense, as Slovosbor names it.
- `isv`: the Interslavic word.
- `lang`: the language of the people who answered.
- `yes`: understood; `dunno`: not sure; `no`: did not understand; `false_friend`: the form is familiar but means something else; `other_language`: known from another language; `rare`: the thing itself is unfamiliar; `total`: all answers.

## Source

Built by [`intelligibility`](https://github.com/medzuslovjansky/datasets/tree/main/intelligibility) in medzuslovjansky/datasets, run daily by its [`publish`](https://github.com/medzuslovjansky/datasets/actions/workflows/publish.yml) workflow.
