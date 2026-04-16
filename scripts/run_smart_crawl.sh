#!/bin/bash

# Script để tự động khám phá link và crawl trực tiếp từ URL
# Sử dụng: ./run_smart_crawl.sh <URL_WEBSITE>

URL=${1:-"https://thuocbietduoc.com.vn/danh-muc-thuoc.aspx"}

echo "--- Đang bắt đầu Smart Crawl (Discovery + Crawl) từ URL: $URL ---"

.venv/bin/python -m src.main crawl --url "$URL"
