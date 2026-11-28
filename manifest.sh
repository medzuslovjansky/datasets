#!/bin/sh
# Writes <dataset dir>/data/MANIFEST.tsv: the line count and the sha256 of each data file and of the card (README.md, LICENSE.md),
# so that a change of the card is published too. Usage: ./manifest.sh <dataset dir>
set -eu
cd "$(dirname "$0")/$1/data"
sha() { sha256sum 2>/dev/null || shasum -a 256; }
for f in *; do
  case $f in MANIFEST.tsv|VERSION|SOURCES.tsv) continue ;; esac
  printf '%s\t%d\t%s\n' "$f" "$(wc -l < "$f")" "$(sha < "$f" | cut -d' ' -f1)"
done > MANIFEST.tsv
for f in README.md LICENSE.md; do
  [ -f "../$f" ] && printf '%s\t%d\t%s\n' "$f" "$(wc -l < "../$f")" "$(sha < "../$f" | cut -d' ' -f1)" >> MANIFEST.tsv
done
true
