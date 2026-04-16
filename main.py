import asyncio
import json
import os
from pathlib import Path
from typing import List

from crawl4ai import (
    AsyncWebCrawler, 
    BrowserConfig, 
    CrawlerRunConfig, 
    CacheMode, 
    LLMConfig,
    SemaphoreDispatcher,
    RateLimiter
)
from crawl4ai.extraction_strategy import LLMExtractionStrategy
from dotenv import load_dotenv

from models.schemas import ResultSchema, ProductDetailSchema


def save_output(url: str, json_data: dict, markdown_content: str, output_dir: str):
    """Save extracted JSON and markdown to files based on URL."""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True, parents=True)
    
    url_filename = url.replace("://", "_").replace("/", "_").replace("?", "_")
    if len(url_filename) > 100:
        url_filename = url_filename[:100]
        
    json_file = output_path / f"{url_filename}.json"
    markdown_file = output_path / f"{url_filename}.md"
    
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=2, ensure_ascii=False)
        
    with open(markdown_file, "w", encoding="utf-8") as f:
        f.write(markdown_content or "")
        
    return json_file, markdown_file


async def process_category(
    crawler: AsyncWebCrawler, 
    category_url: str, 
    seed_run_config: CrawlerRunConfig, 
    detail_run_config: CrawlerRunConfig, 
    dispatcher: SemaphoreDispatcher, 
    output_dir: str
):
    print(f"\n{'='*60}")
    print(f"=== Phase 1: Discovering URLs from {category_url} ===")
    seed_result = await crawler.arun(url=category_url, config=seed_run_config)
    
    if not seed_result.success:
        print(f"Failed to crawl category {category_url}: {seed_result.error_message}")
        return

    urls_to_crawl = []
    if seed_result.extracted_content:
        try:
            extracted_data = json.loads(seed_result.extracted_content) if isinstance(seed_result.extracted_content, str) else seed_result.extracted_content
            items = extracted_data if isinstance(extracted_data, list) else [extracted_data]
            for item in items:
                if "url" in item:
                    urls_to_crawl.append(item["url"])
                elif isinstance(item, list):
                    for sub_item in item:
                        if isinstance(sub_item, dict) and "url" in sub_item:
                            urls_to_crawl.append(sub_item["url"])
        except Exception as e:
            print(f"Error parsing category extraction: {e}")
            return
    else:
        print("No structured data extracted from this category URL.")
        return

    urls_to_crawl = list(set(urls_to_crawl))
    print(f"Found {len(urls_to_crawl)} unique product URLs in {category_url}.")
    
    if not urls_to_crawl:
        print("No valid product URLs found. Skipping.")
        return

    # Bỏ comment dòng dưới nếu muốn test giới hạn số lượng sản phẩm mỗi danh mục
    # urls_to_crawl = urls_to_crawl[:2]

    print(f"\n=== Phase 2: Crawling & Extracting Product Details ===")
    detail_results = await crawler.arun_many(
        urls_to_crawl, 
        config=detail_run_config,
        dispatcher=dispatcher
    )

    print(f"\n=== Phase 3: Output Generation ===")
    success_count = 0
    for result in detail_results:
        if result.success:
            if result.extracted_content:
                try:
                    extracted_json = json.loads(result.extracted_content) if isinstance(result.extracted_content, str) else result.extracted_content
                    md_content = result.markdown.raw_markdown if result.markdown else ""
                    save_output(result.url, extracted_json, md_content, output_dir)
                    success_count += 1
                    print(f"✅ {result.url}")
                except Exception as e:
                    print(f"❌ {result.url} - Error parsing extraction: {e}")
            else:
                print(f"❌ {result.url} - No data extracted")
        else:
            print(f"❌ {result.url} - Error: {result.error_message}")
            
    print(f"\nCompleted category {category_url}. Successfully extracted details for {success_count}/{len(urls_to_crawl)} products.")


async def main():
    import argparse
    parser = argparse.ArgumentParser(description="Crawl products from category URLs.")
    parser.add_argument("url", nargs="?", help="A single category URL to crawl")
    parser.add_argument("--file", "-f", help="A file containing a list of category URLs (default: categories.txt)")
    args = parser.parse_args()

    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Warning: No OpenAI API key provided. Set OPENAI_API_KEY environment variable.")
        return

    output_dir = "output/pipeline"
    
    category_urls = []
    if args.url:
        category_urls.append(args.url)
    else:
        file_path = args.file if args.file else "categories.txt"
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                category_urls = [line.strip() for line in f if line.strip()]
        else:
            print(f"Error: {file_path} not found. Please provide a single URL or a valid file.")
            parser.print_help()
            return

    if not category_urls:
        print("No URLs found to process.")
        return

    print(f"Loaded {len(category_urls)} categories to process.")

    # Load prompts
    try:
        with open("prompts/extraction_prompt.txt", "r") as f:
            seed_instruction = f.read()
    except FileNotFoundError:
        seed_instruction = "Extract structured data in the Results heading 2 which has the URL started with https://trungtamthuoc.com/ theo đúng schema."

    try:
        with open("prompts/product_detail_prompt.txt", "r") as f:
            detail_instruction = f.read()
    except FileNotFoundError:
        detail_instruction = "Extract detailed product information from the provided content theo đúng schema."

    # Configure Strategies
    seed_strategy = LLMExtractionStrategy(
        llm_config=LLMConfig(provider="openai/gpt-4o", api_token=api_key),
        schema=ResultSchema.model_json_schema(),
        extraction_type="schema",
        instruction=seed_instruction,
        chunk_token_threshold=1000,
        apply_chunking=True,
        input_format="markdown",
        extra_args={"temperature": 0.0}
    )

    detail_strategy = LLMExtractionStrategy(
        llm_config=LLMConfig(provider="openai/gpt-4o", api_token=api_key),
        schema=ProductDetailSchema.model_json_schema(),
        extraction_type="schema",
        instruction=detail_instruction,
        apply_chunking=False,
        input_format="markdown",
        extra_args={"temperature": 0.0}
    )

    # Browser Config
    browser_config = BrowserConfig(headless=True, verbose=False)
    
    # Run Configs
    seed_run_config = CrawlerRunConfig(
        extraction_strategy=seed_strategy,
        cache_mode=CacheMode.BYPASS
    )

    detail_run_config = CrawlerRunConfig(
        extraction_strategy=detail_strategy,
        cache_mode=CacheMode.BYPASS,
        stream=False,
        check_robots_txt=True
    )

    # Dispatcher for rate limiting when crawling details
    dispatcher = SemaphoreDispatcher(
        semaphore_count=5,
        rate_limiter=RateLimiter(base_delay=(1.0, 2.0), max_delay=10.0)
    )

    async with AsyncWebCrawler(config=browser_config) as crawler:
        # Bỏ comment dòng dưới nếu muốn test 1 category
        # category_urls = category_urls[:1]
        
        for category_url in category_urls:
            await process_category(
                crawler=crawler,
                category_url=category_url,
                seed_run_config=seed_run_config,
                detail_run_config=detail_run_config,
                dispatcher=dispatcher,
                output_dir=output_dir
            )

    print(f"\n{'='*60}")
    print(f"All categories processed. Final results saved in {output_dir}")

if __name__ == "__main__":
    load_dotenv(override=True)
    asyncio.run(main())
