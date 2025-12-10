"""
Core workflow logic for scraping tenders.
Decoupled from CLI and File System for serverless usage.
"""

import uuid
import arrow
import requests
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from loguru import logger

from execution.llm_extractor import extract_with_llm
from execution.config import get_env

def fetch_page(url: str) -> str:
    """Fetch HTML content from URL."""
    headers = {"User-Agent": get_env("SCRAPE_USER_AGENT", "TenderScraper/1.0")}
    timeout = int(get_env("HTTP_TIMEOUT", "30"))
    response = requests.get(url, timeout=timeout, headers=headers)
    response.raise_for_status()
    return response.text

def normalize_records(extracted_data: list, base_url: str) -> list:
    """Normalize extracted data into standard record format."""
    records = []
    for item in extracted_data:
        # Fix relative URLs
        if item.get('url') and not item['url'].startswith('http'):
            item['url'] = urljoin(base_url, item['url'])
            
        records.append({
            "id": str(uuid.uuid4()),
            "source_url": base_url,
            "source_id": item.get('source_id'),
            "title": item.get('title'),
            "url": item.get('url'),
            "procuring_entity": item.get('procuring_entity'),
            "closing_date": item.get('closing_date'),
            "procedure": item.get('procedure'),
            "status": item.get('status', 'unknown'),
            "description": item.get('description'),
            "award_date": item.get('award_date'),
            "scraped_at": arrow.now().isoformat()
        })
    return records

def scrape_url(url: str, api_key: str = None) -> list:
    """
    Main entry point for scraping a single URL.
    Returns a list of normalized tender records.
    """
    try:
        # 1. Fetch
        logger.info(f"Fetching URL: {url}")
        html_content = fetch_page(url)
        
        # 2. Pre-process HTML to text
        soup = BeautifulSoup(html_content, 'html.parser')
        text_content = soup.get_text(separator="\n", strip=True)
        
        # 3. LLM Extraction
        logger.info("Sending content to LLM for extraction...")
        extracted_data = extract_with_llm(text_content, api_key=api_key)
        logger.success(f"LLM extracted {len(extracted_data)} items")
        
        # 4. Normalize
        records = normalize_records(extracted_data, base_url=url)
        return records
        
    except requests.RequestException as e:
        logger.error(f"Failed to fetch URL: {e}")
        raise
    except Exception as e:
        logger.exception(f"Scrape failed: {e}")
        raise
