#!/bin/sh
# Copies Slovosbor's intelligibility export into data/, without its English glosses, sorted. Usage: ./build.sh
set -eu
cd "$(dirname "$0")"
rm -rf data
mkdir -p data cache
url=https://slovosbor.online/api/v0/export/intelligibility.tsv
curl -fsS --retry 3 "$url" -o cache/export.tsv
# a changed header or a broken row stops the build
awk -F '\t' -v OFS='\t' '
  NR == 1 && $0 != "steen_id\tsense_uri\tisv\ten_definition\tlang\tyes\tdunno\tno\tfalse_friend\tother_language\trare\ttotal" { print "unexpected header: " $0 > "/dev/stderr"; exit 1 }
  NR > 1 && (NF != 12 || $6 + $7 + $8 + $9 + $10 + $11 != $12) { print "bad row " NR ": " $0 > "/dev/stderr"; exit 1 }
  { print $1, $2, $3, $5, $6, $7, $8, $9, $10, $11, $12 }
  END { if (NR < 2) { print "empty export" > "/dev/stderr"; exit 1 } }' cache/export.tsv > cache/rows.tsv
{ head -1 cache/rows.tsv; tail -n +2 cache/rows.tsv | LC_ALL=C sort; } > data/intelligibility.tsv
printf '%s\t%s\t%s\n' "$url" "$(date -u +%FT%TZ)" "$( (sha256sum 2>/dev/null || shasum -a 256) < cache/export.tsv | cut -d' ' -f1)" > data/SOURCES.tsv
date -u +%F > data/VERSION
