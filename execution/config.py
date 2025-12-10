"""
Configuration module for the tender scraping workflow.
Handles environment variables, paths, and logging setup.
"""

import os
from pathlib import Path
from loguru import logger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Directory paths
TEMP_DIR = Path("temp")
RAW_DIR = TEMP_DIR / "raw"
LOGS_DIR = TEMP_DIR / "logs"
EXPORTS_DIR = TEMP_DIR / "exports"

# Ensure directories exist
for d in [TEMP_DIR, RAW_DIR, LOGS_DIR, EXPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Configure logging
logger.add(LOGS_DIR / "scrape_runner_{time}.log", rotation="1 day")

# Google API Scopes
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

def get_env(key: str, default: str = None) -> str:
    """Get environment variable with optional default."""
    return os.getenv(key, default)
