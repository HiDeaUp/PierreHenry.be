#!/usr/bin/env bash
set -euo pipefail

source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
output_dir="$(cd "$source_dir/../.." && pwd)/static/pdf"
chrome="${CHROME_BIN:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"

if [[ ! -x "$chrome" ]]; then
    printf 'Set CHROME_BIN to your Chrome or Chromium executable.\n' >&2
    exit 1
fi

render_dir="$(mktemp -d)"
trap 'rm -rf -- "$render_dir"' EXIT
mkdir -p "$output_dir"

for document in pierre-henry-soria-{professional-profile,consulting-and-services}; do
    source_url="$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).as_uri())' "$source_dir/$document.html")"
    "$chrome" --headless --no-first-run --no-pdf-header-footer \
        --user-data-dir="$render_dir/chrome" \
        --print-to-pdf="$render_dir/$document.pdf" "$source_url"
    test -s "$render_dir/$document.pdf"
done

for document in pierre-henry-soria-{professional-profile,consulting-and-services}; do
    cp "$render_dir/$document.pdf" "$output_dir/$document.pdf"
done
