#!/bin/bash

# Script để trích xuất URL từ Sitemap mẫu
# Sử dụng: ./run_sitemap.sh <URL_SITEMAP> <FILTER_KEYWORDS>

URL=${1:-"https://trungtamthuoc.com/sitemap.xml"}
FILTER=${2:-"thuoc"}

echo "--- Đang trích xuất sitemap từ: $URL (Filter: $FILTER) ---"

.venv/bin/python -m src.main sitemap --url "$URL" --filter "$FILTER" --auto-detect
