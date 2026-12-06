#!/bin/sh
# Builds one dataset and publishes README.md + data/ to Hugging Face when its content changed.
# Usage: ./publish.sh <dataset dir>
# env: HF_TOKEN, HF_NAMESPACE; FIRST_PUBLISH=1 for a dataset not on Hugging Face yet; SKIP_SHRINK_CHECK=1 to publish a deliberate large drop.
#
# Nothing is published when data/MANIFEST.tsv (see manifest.sh) equals the published one,
# or when a data file lost 5 % of its lines or more (or is gone), unless SKIP_SHRINK_CHECK=1
# or the file is listed in the dataset's may-shrink (one name per line, # starts a comment).
# The commit is tagged with data/VERSION, or VERSION.2, .3 when that tag is taken.
set -eu
cd "$(dirname "$0")/$1"
repo="$HF_NAMESPACE/$1"
hf() { uvx --from huggingface_hub==2.4.0 hf "$@" --repo-type dataset; }
out() { [ -z "${GITHUB_OUTPUT:-}" ] || echo "$1" >> "$GITHUB_OUTPUT"; }

./build.sh
../manifest.sh "$1"
cat data/MANIFEST.tsv

rm -rf cache/prev
if [ "${FIRST_PUBLISH:-}" != 1 ]; then
  hf download "$repo" data/MANIFEST.tsv --local-dir cache/prev > /dev/null \
    || { echo "cannot read the published manifest of $repo (FIRST_PUBLISH=1 if there is none yet)" >&2; exit 1; }
  if cmp -s data/MANIFEST.tsv cache/prev/data/MANIFEST.tsv; then
    echo "$repo: unchanged"; out published=false; exit 0
  fi
  may=may-shrink; [ -f "$may" ] || may=/dev/null
  [ "${SKIP_SHRINK_CHECK:-}" = 1 ] || awk -F '\t' '
    FILENAME == ARGV[1] { sub(/#.*/, ""); gsub(/[ \t]/, ""); if ($0 != "") ok[$0] = 1; next }
    FILENAME == ARGV[2] { now[$1] = $2; next }
    $1 !~ /\.md$/ && !($1 in ok) && $2 > 0 && now[$1] + 0 <= $2 * 0.95 { print "shrunk: " $1 " " $2 " -> " now[$1] + 0; bad = 1 }
    END { exit bad }' "$may" data/MANIFEST.tsv cache/prev/data/MANIFEST.tsv
fi

tags=$(hf repos tag list "$repo" -q 2>/dev/null) || [ "${FIRST_PUBLISH:-}" = 1 ] || { echo "cannot list the tags of $repo" >&2; exit 1; }
version=$(cat data/VERSION) tag=$version n=1
while echo "$tags" | grep -qx "$tag"; do n=$((n + 1)) tag="$version.$n"; done
run=${GITHUB_RUN_ID:+$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID}
hf upload "$repo" . . --include README.md --include LICENSE.md --include 'data/*' --delete 'data/*' \
  --commit-message "$1 $tag" --commit-description "${run:-built outside CI}"
hf repos tag create "$repo" "$tag" -m "$1 $tag"
out published=true
