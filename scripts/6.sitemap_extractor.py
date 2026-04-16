import os
import json
import requests
import xml.etree.ElementTree as ET
from pathlib import Path

def extract_urls_from_sitemap(sitemap_url: str, output_file: str, filter_keywords: list = None, exclude_keywords: list = None):
    """
    Downloads a sitemap XML and extracts all URLs into a JSON list.
    If filter_keywords is provided, only URLs containing any of the keywords will be kept.
    If exclude_keywords is provided, URLs containing any of these keywords will be skipped.
    """
    print(f"Downloading sitemap from: {sitemap_url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    try:
        response = requests.get(sitemap_url, headers=headers)
        response.raise_for_status()
        
        # Parse XML
        root = ET.fromstring(response.content)
        
        # Sitemap namespace is typically required for searching
        namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        
        urls = []
        # Find all <loc> elements globally under the namespace
        for loc in root.findall('.//ns:loc', namespace):
            if loc.text:
                url = loc.text.strip()
                # Apply positive filter if provided
                if filter_keywords is None or any(kw.lower() in url.lower() for kw in filter_keywords):
                    # Apply negative filter (exclude) if provided
                    if exclude_keywords is None or not any(ex.lower() in url.lower() for ex in exclude_keywords):
                        urls.append(url)
        
        # Fallback if namespace matching fails
        if not urls:
            for loc in root.findall('.//loc'):
                if loc.text:
                    url = loc.text.strip()
                    if filter_keywords is None or any(kw.lower() in url.lower() for kw in filter_keywords):
                        if exclude_keywords is None or not any(ex.lower() in url.lower() for ex in exclude_keywords):
                            urls.append(url)
                    
        print(f"✅ Extracted {len(urls)} URLs.")
        
        if urls:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(urls, f, indent=2, ensure_ascii=False)
            print(f"✅ Saved URLs to: {output_path}")
            
        return urls
        
    except Exception as e:
        print(f"❌ Error fetching or parsing sitemap: {e}")
        return []

if __name__ == "__main__":
    # =========================================================================
    # HƯỚNG DẪN: PHẢI LÀM RÕ PHẦN NÀO NÊN LẤY CHO TỪNG WEBSITE
    # =========================================================================
    # Tuỳ thuộc vào giao diện Sitemap của từng web, bạn chọn Cấu hình bên dưới:
    
    # 1. Thuốc Biệt Dược (thuocbietduoc.com.vn)
    # Gốc: sitemap.xml -> Lọc chữ "drugs" -> sinh ra các sitemap-drugs-X.xml
    # Con: Trích xuất sitemap-drugs-X.xml -> Lọc chữ "thuoc-" -> ra link sản phẩm cuối
    TARGET_SITEMAP = "https://thuocbietduoc.com.vn/sitemap.xml" 
    OUTPUT_FILE = "output/sitemap_categories.json"
    KEYWORDS_TO_FILTER = ["drugs"] # Hoặc ["thuoc-"] nếu đang cào file sitemap con
    KEYWORDS_TO_EXCLUDE = ["news", "pages", "static", "tags", "author"]
    
    # 2. Trung Tâm Thuốc (trungtamthuoc.com)
    # Lấy Danh mục: sitemap.xml -> Filter: ["thuoc", "men-vi-sinh"]
    # Lấy Sản phẩm: sitemap_pro1.xml -> sitemap_pro10.xml -> Filter: None (Vì 100% là thuốc)
    # KEYWORDS_TO_FILTER = ["thuoc"]
    # KEYWORDS_TO_EXCLUDE = ["author", "tag", "gioi-thieu", "lien-he"]
    
    # 3. Trung Sơn Care (trungsoncare.com) & Pharmart (pharmart.vn)
    # Gốc trả về thẳng 10.000 link sản phẩm: sitemap.xml
    # Mẹo: Phải dùng EXCLUDE mạnh tay để loại bỏ trang vớ vẩn.
    # KEYWORDS_TO_FILTER = None 
    # KEYWORDS_TO_EXCLUDE = ["author", "tag", "gioi-thieu", "chinh-sach", "tin-tuc", "blog"]
    
    # 4. Long Châu (nhathuoclongchau.com.vn)
    # Gốc: sitemap.xml -> Filter: ["thuoc", "thuc-pham-chuc-nang", "duoc-my-pham"]
    # Con: sitemap_thuoc.xml -> Filter: None -> ra thẳng sản phẩm
    
    # 5. An Khang (nhathuocankhang.com)
    # Gốc: Cào thẳng sitemap-sanpham.xml -> Lọc None -> ra các sitemap-sanpham-year.xml
    # Con: Cào sitemap-sanpham-2016-5.xml... -> Lọc: None -> ra thẳng sản phẩm
    
    # 6. Thân Thiện (nhathuocthanthien.com.vn)
    # Gốc: sitemap_index.xml -> Filter: ["product-sitemap"] -> loại bỏ page-sitemap, post-sitemap
    # Con: product-sitemap.xml -> Filter: None -> ra thẳng sản phẩm
    
    print(f"Bắt đầu quy trình trích xuất cho: {TARGET_SITEMAP}")
    extract_urls_from_sitemap(TARGET_SITEMAP, OUTPUT_FILE, filter_keywords=KEYWORDS_TO_FILTER, exclude_keywords=KEYWORDS_TO_EXCLUDE)
