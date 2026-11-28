#!/bin/sh
# Copies every tab of the dictionary sheet into data/ and lists them as `configs:` in README.md. Usage: ./build.sh
# env: GOOGLE_SA_KEY (JSON of a read-only service account) or GOOGLE_APPLICATION_CREDENTIALS (its path);
# SHEET_ID (optional, another copy of the sheet).
set -eu
cd "$(dirname "$0")"
rm -rf data
node fetch.mjs
date -u +%F > data/VERSION
