# Publishing

`publish.sh <directory>` builds a dataset and sends it to Hugging Face. The [`publish`](.github/workflows/publish.yml) workflow runs it for every dataset, or on demand for the one chosen: `dictionary-raw`, `isvwiki-corpus` and `intelligibility` daily at 04:00 UTC, `wiki-titles` on the 3rd and the 22nd of the month at 06:00 UTC (a build downloads about 7 GB of Wikimedia dumps).

It publishes only when something changed:

- `data/MANIFEST.tsv` (the data files and the card) equals the published one: nothing is published.
- A data file lost 5 % of its lines or more, or a tab is gone: it stops. To accept that, run the workflow with `skip_shrink_check`. A file listed in the dataset's `may-shrink` is not checked.
- The published manifest cannot be read: it stops. A dataset that is not on Hugging Face yet is published once with `first_publish`.

Otherwise `README.md`, `LICENSE.md` and `data/` replace the contents of the dataset, and the commit is tagged with `data/VERSION` (a second change on the same day gets `.2`).

The workflow runs in the environment `huggingface`: the secrets `HF_TOKEN` (write access to the datasets) and `GOOGLE_SA_KEY` (a read-only Google service account, given to `dictionary-raw` only; it lists the tabs, their content is exported without it, so the sheet must stay readable by anyone with the link), the variables `HF_NAMESPACE` and, optionally, `SHEET_ID`.

A new dataset is a directory with `build.sh` and `README.md`, and an entry in the `plan` job of the workflow (which schedule runs it) and in the `dataset` choice.
