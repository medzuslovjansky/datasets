# Verifying the data

`data/MANIFEST.tsv` of each published version lists the line count and the sha256 of every data file and of the card.

Each data file published by the `publish` workflow also carries a GitHub artifact attestation that ties its sha256 to the workflow run and commit that built it:

```sh
gh attestation verify <file> --repo medzuslovjansky/datasets
```
