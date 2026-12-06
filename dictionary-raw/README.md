---
pretty_name: Interslavic dictionary, sheet by sheet
language: [isv, en, ru, be, uk, pl, cs, sk, sl, hr, sr, mk, bg, cu, de, nl, eo, csb, dsb, hsb, ia, es, pt, fr, it, he, da, rue]
license: unknown
configs:
  - config_name: words
    data_files: data/words.tsv
    sep: "\t"
    default: true
  - config_name: words_add_lang
    data_files: data/words_add_lang.tsv
    sep: "\t"
  - config_name: instructions
    data_files: data/instructions.tsv
    sep: "\t"
  - config_name: statistics
    data_files: data/statistics.tsv
    sep: "\t"
  - config_name: suggestions
    data_files: data/suggestions.tsv
    sep: "\t"
  - config_name: words_protoslavic
    data_files: data/words_protoslavic.tsv
    sep: "\t"
  - config_name: newid
    data_files: data/newid.tsv
    sep: "\t"
  - config_name: minerals
    data_files: data/minerals.tsv
    sep: "\t"
  - config_name: intelligibility_diff
    data_files: data/intelligibility_diff.tsv
    sep: "\t"
  - config_name: words_add_lang_2
    data_files: data/words_add_lang_2.tsv
    sep: "\t"
---

# dictionary-raw

The Interslavic dictionary (`isv`, ISO 639-3), tab by tab: the Google Sheet where the community keeps the words and their translations, shown at [interslavic-dictionary.com](https://interslavic-dictionary.com).

One tab, one TSV file, as Google exports it (CRLF line ends become LF, and a final newline is added). The sheet keeps no public history, so these snapshots are the record.

A new tag appears on each day the sheet changed. No licence has been published for the data; see [LICENSE.md](LICENSE.md) for what is known and for the credits.

```
data/
├── words.tsv              one file per tab of the sheet, the tab's first row is the header
├── words_add_lang.tsv
├── words_protoslavic.tsv
├── …
├── SHEETS.tsv             gid, name in the sheet, file (match tabs by gid)
├── MANIFEST.tsv           lines and sha256 of each file
├── SOURCES.tsv            the sheet read, and when
└── VERSION                date of the snapshot, also the name of the tag
```

A leading `!` marks a machine translation nobody has checked, and a bare `!` means there is no translation yet, though a cell may also just be empty. A `#` flags a word or a detail for review. The `id` links rows across the `words*` tabs. A tab added to the sheet is copied too. A tab that is removed, renamed or much shorter stops the publication until the workflow is run with `skip_shrink_check`. `intelligibility_diff` is a queue of new intelligibility votes, emptied once they are in `words`, so it may shrink.

Every publication is a commit on `main`, tagged with the date of the snapshot (`YYYY-MM-DD`). `main` moves; to get the same data later, use a tag or a commit.

## Source

Built by [`dictionary-raw`](https://github.com/medzuslovjansky/datasets/tree/main/dictionary-raw) in medzuslovjansky/datasets, run daily by its [`publish`](https://github.com/medzuslovjansky/datasets/actions/workflows/publish.yml) workflow. The description of a commit made by the workflow links to its run.
