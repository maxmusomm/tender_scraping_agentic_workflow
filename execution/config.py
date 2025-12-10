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

# Check if we're in a serverless environment (Vercel, AWS Lambda, etc.)
IS_SERVERLESS = os.getenv("VERCEL") is not None or os.getenv("AWS_LAMBDA_FUNCTION_NAME") is not None

# Directory paths - use /tmp for serverless environments
if IS_SERVERLESS:
    # Serverless: only /tmp is writable
    TEMP_DIR = Path("/tmp")
    RAW_DIR = TEMP_DIR / "raw"
    LOGS_DIR = TEMP_DIR / "logs"
    EXPORTS_DIR = TEMP_DIR / "exports"
else:
    # Local: use project directory
    TEMP_DIR = Path("temp")
    RAW_DIR = TEMP_DIR / "raw"
    LOGS_DIR = TEMP_DIR / "logs"
    EXPORTS_DIR = TEMP_DIR / "exports"

def ensure_directories():
    """Create directories if they don't exist. Call this lazily when needed."""
    for d in [TEMP_DIR, RAW_DIR, LOGS_DIR, EXPORTS_DIR]:
        d.mkdir(parents=True, exist_ok=True)

# Configure logging (but don't create log file yet in serverless)
if not IS_SERVERLESS:
    ensure_directories()
    logger.add(LOGS_DIR / "scrape_runner_{time}.log", rotation="1 day")

# Google API Scopes
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

def get_env(key: str, default: str = None) -> str:
    """Get environment variable with optional default."""
    return os.getenv(key, default)
