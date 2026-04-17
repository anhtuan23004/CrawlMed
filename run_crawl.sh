#!/bin/bash
# Batch crawling wrapper
# Usage: ./run_crawl.sh <input_json_or_url> [output_dir]

set -euo pipefail

usage() {
    echo "Usage: $0 <input_json_or_url> [output_dir]"
    echo ""
    echo "Examples (JSON file input):"
    echo "  $0 output/sitemap_example_com.json"
    echo "  $0 output/sitemap_example_com.json output/results"
    echo ""
    echo "Examples (Discovery mode with URL):"
    echo "  $0 https://example.com/products"
    echo "  $0 https://example.com/products output/my_data"
    exit 1
}

[[ $# -eq 0 ]] && usage

input="$1"
output_dir="${2:-output/data}"

if [[ -f "$input" ]]; then
    cmd=(python -m src.main crawl --input "$input")
else
    cmd=(python -m src.main crawl --url "$input")
fi

cmd+=(--output-dir "$output_dir")

echo "Running: ${cmd[*]}"
echo ""
"${cmd[@]}"
