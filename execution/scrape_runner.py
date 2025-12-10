"""
Tender Scraping Runner - Main Entry Point

This script orchestrates the tender scraping workflow:
1. Fetches HTML from target URL
2. Extracts data using LLM
3. Exports to CSV (dry-run) or uploads to Google Sheets (commit)
"""

import argparse
import sys
import csv
import uuid
import yaml
import arrow
import requests
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from loguru import logger

# Local modules
from execution.config import RAW_DIR, EXPORTS_DIR, get_env, ensure_directories
from execution.llm_extractor import extract_with_llm
from execution.google_sheets import upload_to_sheets

# Project root is the parent of execution/
PROJECT_ROOT = Path(__file__).parent.parent


def load_targets(targets_file: str = "directives/targets.yaml") -> dict:
    """Load target configurations from YAML file."""
    targets_path = PROJECT_ROOT / targets_file
    if not targets_path.exists():
        logger.error(f"Targets file not found: {targets_path}")
        sys.exit(1)
    with open(targets_path, "r") as f:
        data = yaml.safe_load(f)
    if isinstance(data, list):
        return {t['id']: t for t in data if 'id' in t}
    return data


def fetch_page(url: str) -> str:
    """Fetch HTML content from URL."""
    headers = {"User-Agent": get_env("SCRAPE_USER_AGENT", "TenderScraper/1.0")}
    timeout = int(get_env("HTTP_TIMEOUT", "30"))
    response = requests.get(url, timeout=timeout, headers=headers)
    response.raise_for_status()
    return response.text


def normalize_records(extracted_data: list, target_id: str, base_url: str) -> list:
    """Normalize extracted data into standard record format."""
    records = []
    for item in extracted_data:
        # Fix relative URLs
        if item.get('url') and not item['url'].startswith('http'):
            item['url'] = urljoin(base_url, item['url'])
            
        records.append({
            "id": str(uuid.uuid4()),
            "source": target_id,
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


def export_to_csv(records: list, target_id: str) -> Path:
    """Export records to a CSV file."""
    timestamp = arrow.now().format("YYYY-MM-DD_HH-mm-ss")
    export_path = EXPORTS_DIR / f"{timestamp}_{target_id}_preview.csv"
    
    if not records:
        logger.warning("No records to export.")
        return None
        
    keys = records[0].keys()
    with open(export_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(records)
    logger.success(f"Preview saved to {export_path}")
    return export_path


def run_scrape(target_id: str, dry_run: bool, commit: bool):
    """Main scraping workflow."""
    # Ensure temp directories exist (no-op in serverless with /tmp)
    ensure_directories()
    
    logger.info(f"Starting LLM scrape run for: {target_id}")
    
    # Load target configuration
    targets = load_targets()
    target_config = targets.get(target_id)
    if not target_config:
        logger.error(f"Target ID '{target_id}' not found")
        sys.exit(1)
    
    # Validate flags
    if dry_run and commit:
        logger.error("Cannot specify both --dry-run and --commit")
        sys.exit(1)
    if not dry_run and not commit:
        dry_run = True

    try:
        # 1. Fetch
        logger.info(f"Fetching URL: {target_config['url']}")
        html_content = fetch_page(target_config['url'])
        
        # Save snapshot
        snapshot_filename = f"{arrow.now().format('YYYY-MM-DD_HH-mm-ss')}_{target_id}.html"
        (RAW_DIR / snapshot_filename).write_text(html_content, encoding='utf-8')
        
        # 2. Pre-process HTML to text
        soup = BeautifulSoup(html_content, 'html.parser')
        text_content = soup.get_text(separator="\n", strip=True)
        
        # 3. LLM Extraction
        logger.info("Sending content to LLM for extraction...")
        extracted_data = extract_with_llm(text_content)
        logger.success(f"LLM extracted {len(extracted_data)} items")
        
        # 4. Normalize
        records = normalize_records(extracted_data, target_id, target_config['url'])
        
    except requests.RequestException as e:
        logger.error(f"Failed to fetch URL: {e}")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Scrape failed: {e}")
        sys.exit(1)

    # 5. Export or Commit
    if dry_run:
        export_to_csv(records, target_id)
    elif commit:
        sheet_id = get_env("GSHEET_ID")
        sheet_name = get_env("GSHEET_SHEET_NAME", "Tenders")
        if not sheet_id:
            logger.error("GSHEET_ID not set in environment.")
            sys.exit(1)
        upload_to_sheets(records, sheet_id, sheet_name)


def main():
    parser = argparse.ArgumentParser(description="Tender Scraping Runner")
    parser.add_argument("--target", required=True, help="Target ID from targets.yaml")
    parser.add_argument("--dry-run", action="store_true", help="Export to CSV only")
    parser.add_argument("--commit", action="store_true", help="Upload to Google Sheets")
    args = parser.parse_args()
    run_scrape(args.target, args.dry_run, args.commit)


if __name__ == "__main__":
    main()
