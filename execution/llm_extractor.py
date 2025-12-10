"""
LLM-based data extraction module.
Uses Google Gemini API to extract structured data from HTML/text.
"""

import os
import sys
import json
import google.generativeai as genai
from loguru import logger

from execution.config import get_env


# The extraction prompt
EXTRACTION_PROMPT = """
You are a highly skilled data extraction assistant specializing in parsing structured information from raw HTML or text content.

**Your Task:**
Extract ALL tender/bid notices from the provided content and return them as a JSON array.

**Critical Instructions:**
1.  **Look for Tabular Data:** The data is often presented in an HTML `<table>`. Identify the table headers (e.g., Title, Organization, Deadline, Status, Procedure) to understand what each column represents.
2.  **Extract ALL Available Fields:** For each tender row found, extract as many details as possible. Do not skip columns just because they weren't in a predefined list.
3.  **Map to Standard Keys:** Use the following standard keys where applicable. If a column doesn't fit, create a new descriptive key (e.g., `procedure`, `procuring_entity`).

**Standard Keys (use null if not found):**
- `title` (string): The name/title of the tender.
- `url` (string): The link to the tender details page (can be relative like `/epps/cft/...`).
- `procuring_entity` (string): The organization issuing the tender (often called PE, Authority, Buyer).
- `closing_date` (string): The submission deadline. Convert to ISO 8601 format (YYYY-MM-DDTHH:MM:SS) if possible.
- `procedure` (string): The procurement method (e.g., "Open Bidding National", "Request for Quotations").
- `status` (string): The current status (e.g., "Bid Submission", "Open", "Closed", "Awarded").
- `source_id` (string): Any unique reference number or ID (often in the URL like `resourceId=12345`).
- `award_date` (string): The award date, if available.
- `description` (string): A short description or info text if available.

**Output Format:**
Return ONLY a valid JSON array. No explanatory text before or after.
Example: `[{"title": "...", "url": "...", ...}, ...]`
If no tenders are found, return an empty array: `[]`

**Input Content:**
"""


def extract_with_llm(text_content: str, model_name: str = None, api_key: str = None) -> list:
    """
    Send text content to Gemini API and extract structured data.
    
    Args:
        text_content: The text/HTML content to extract from.
        model_name: Optional model override (defaults to env or gemini-2.0-flash).
        api_key: Optional API key override.
    
    Returns:
        A list of extracted items as dictionaries.
    """
    if not api_key:
        api_key = get_env("GOOGLE_API_KEY")
        
    if not api_key:
        logger.error("GOOGLE_API_KEY not found in environment variables or arguments.")
        sys.exit(1)
        
    genai.configure(api_key=api_key)
    
    # Allow model override via env or parameter
    model_name = model_name or get_env("LLM_MODEL", "gemini-2.5-flash-lite")
    model = genai.GenerativeModel(model_name)
    
    # Truncate content if too large (token safeguard)
    max_chars = int(get_env("LLM_MAX_CONTENT_CHARS", "30000"))
    safe_content = text_content[:max_chars]
    
    try:
        response = model.generate_content(EXTRACTION_PROMPT + "\n\n" + safe_content)
        json_str = response.text.strip()
        
        # Strip markdown code fences if present
        if json_str.startswith("```"):
            json_str = json_str.split("```")[1].strip()
            if json_str.startswith("json"):
                json_str = json_str[4:].strip()
        
        data = json.loads(json_str)
        if isinstance(data, list):
            return data
        else:
            logger.warning("LLM did not return a list.")
            return []
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LLM JSON response: {e}")
        return []
    except Exception as e:
        logger.error(f"LLM Extraction failed: {e}")
        return []
