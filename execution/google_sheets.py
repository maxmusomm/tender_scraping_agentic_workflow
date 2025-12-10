"""
Google Sheets authentication module.
Handles OAuth flow and gspread authorization.
"""

import os
import sys
import gspread
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from loguru import logger

from execution.config import SCOPES, get_env


def authenticate_google() -> gspread.Client:
    """
    Authenticate with Google Sheets API using OAuth.
    Returns an authorized gspread client.
    """
    creds = None
    token_file = get_env("GOOGLE_OAUTH_TOKEN_FILE", "token.json")
    client_secrets_file = get_env("GOOGLE_OAUTH_CLIENT_FILE", "credentials.json")
    
    # Check for files in execution directory if not found in root
    if not Path(client_secrets_file).exists():
        alt_path = Path(__file__).parent / client_secrets_file
        if alt_path.exists():
            client_secrets_file = str(alt_path)
            
    if not Path(token_file).exists():
        alt_token = Path(__file__).parent / token_file
        if alt_token.exists():
            token_file = str(alt_token)

    # Load existing credentials
    if os.path.exists(token_file):
        creds = Credentials.from_authorized_user_file(token_file, SCOPES)
        
    # Refresh or create new credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(client_secrets_file):
                logger.error(f"Client secrets file not found at {client_secrets_file}")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, SCOPES)
            creds = flow.run_local_server(port=0)
            
        # Save credentials for next run
        with open(token_file, 'w') as token:
            token.write(creds.to_json())
            
    return gspread.authorize(creds)


def upload_to_sheets(records: list, sheet_id: str, sheet_name: str = "Tenders"):
    """
    Upload records to a Google Sheet.
    Creates the worksheet if it doesn't exist.
    """
    if not records:
        logger.warning("No records to upload.")
        return
        
    logger.info("Uploading to Google Sheets...")
    try:
        gc = authenticate_google()
        sh = gc.open_by_key(sheet_id)
        
        try:
            worksheet = sh.worksheet(sheet_name)
        except gspread.WorksheetNotFound:
            worksheet = sh.add_worksheet(title=sheet_name, rows=1000, cols=20)
            worksheet.append_row(list(records[0].keys()))

        rows = [list(r.values()) for r in records]
        worksheet.append_rows(rows)
        logger.success(f"Uploaded {len(rows)} rows to '{sheet_name}'.")
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise
