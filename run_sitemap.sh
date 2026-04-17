#!/bin/bash
# Sitemap extraction with auto-discovery
# Usage: ./run_sitemap.sh <url> [filter] [exclude]

set -euo pipefail

usage() {
    echo "Usage: $0 <url> [filter] [exclude]"
    echo ""
    echo "Examples:"
    echo "  $0 https://example.com"
    echo "  $0 https://example.com drugs"
    echo "  $0 https://example.com thuoc,drugs author,tag,blog"
    exit 1
}

[[ $# -eq 0 ]] && usage

url="$1"
filter="${2:-}"
exclude="${3:-}"

cmd=(python -m src.main sitemap --url "$url" --auto-detect)

[[ -n "$filter" ]] && cmd+=(--filter "$filter")
[[ -n "$exclude" ]] && cmd+=(--exclude "$exclude")

echo "Running: ${cmd[*]}"
echo ""
"${cmd[@]}"
