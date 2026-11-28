#!/bin/bash
# Rebuilds data/ from the latest Wikimedia dumps. Usage: ./build.sh [titles|redirects]...
# Every dump is read from its dated run and checked against the sha1 Wikimedia published;
# data/SOURCES.tsv lists them, data/VERSION is the date of the Wikidata run.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data cache
[ $# -gt 0 ] || set -- titles redirects

for step; do
  export SOURCES="cache/sources-$step.tsv"
  : > "$SOURCES"
  case $step in
  titles)
    # 1.9 GB gz, never stored: only the Slavic rows land in cache/
    python3 -I titles.py filter | gzip -n > cache/sitelinks.tsv.gz
    gunzip -c cache/sitelinks.tsv.gz | LC_ALL=C sort -t "$(printf '\t')" -k1,1n -S 1G -T cache \
      | python3 -I titles.py pivot > data/titles.tsv
    # the rows that have an Interslavic title
    awk -F '\t' 'NR == 1 || $2 != ""' data/titles.tsv > data/titles-isv.tsv
    grep -o 'wikidatawiki/[0-9]\{8\}' "$SOURCES" | head -1 | cut -d/ -f2 \
      | sed 's/\(....\)\(..\)\(..\)/\1-\2-\3/' > data/VERSION
    ;;
  redirects)
    # needs data/titles.tsv; streams each wiki's redirect and page tables (~1.3 GB in all), stores nothing else
    # each wiki's latest run, up to one run behind Wikidata; pinning the dates per wiki would align them
    python3 -I redirects.py isv ru be be-tarask uk rue pl csb szl cs sk hsb dsb sl hr bs sr sh mk bg cu rsk \
      > data/redirects.tsv
    ;;
  *) echo "unknown step: $step" >&2; exit 2 ;;
  esac
done
LC_ALL=C sort -u cache/sources-*.tsv > data/SOURCES.tsv
