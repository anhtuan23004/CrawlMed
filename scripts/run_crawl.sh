#!/bin/bash

# Script để chạy Crawler từ file JSON có sẵn
# Sử dụng: ./run_crawl.sh <FILE_JSON>

INPUT_FILE=${1:-"output/sitemap_trungtamthuoc_com.json"}

if [ ! -f "$INPUT_FILE" ]; then
    echo "Lỗi: File $INPUT_FILE không tồn tại."
    exit 1
fi

echo "--- Đang bắt đầu crawl dữ liệu từ file: $INPUT_FILE ---"

.venv/bin/python -m src.main crawl --input "$INPUT_FILE"
