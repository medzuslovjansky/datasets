#!/bin/bash
# Rebuilds data/ from the latest CirrusSearch dump of isvwiki. Usage: ./build.sh
# Wikimedia publishes no checksums for these dumps; data/SOURCES.tsv names the dated file read.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf data
mkdir -p data cache
DUMPS=https://dumps.wikimedia.org/other/cirrus_search_index
day=$(curl -sSfL "$DUMPS/" | grep -o 'href="[0-9]*/"' | grep -o '[0-9]*' | sort | tail -1)
url="$DUMPS/$day/index_name%3Disvwiki_content/isvwiki_content-$day-00000.json.bz2"
# the dump of a small wiki is one chunk; a second one would be missed silently
curl -sfI "${url%-00000.json.bz2}-00001.json.bz2" > /dev/null && { echo "isvwiki has more than one dump chunk" >&2; exit 1; }
curl -sSfL "$url" -o cache/dump.json.bz2
bzcat cache/dump.json.bz2 | node corpus.mjs
printf '%s\t%s\n' "$url" "$(sha256sum < cache/dump.json.bz2 | cut -d' ' -f1)" > data/SOURCES.tsv
echo "$day" | sed 's/\(....\)\(..\)\(..\)/\1-\2-\3/' > data/VERSION
