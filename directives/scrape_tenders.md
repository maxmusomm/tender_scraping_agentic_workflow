# Scrape Tenders — SOP & Runbook

## Purpose
- **Goal**: Collect, normalize, and publish tender notices to a Google Sheet for downstream analysis using AI-powered extraction.

## Scope
- **Sources**: Any website URL provided in `directives/targets.yaml`.
- **Output**: Google Sheet worksheet named `Tenders` (configurable via env var `GSHEET_SHEET_NAME`).
- **Intermediates**: HTML snapshots and logs stored in `/temp/`.

## Inputs
- `directives/targets.yaml` — list of source site configurations (URL only; no CSS selectors needed).
- Environment variables: see "Environment & Credentials" below.
- OAuth credentials for Google Sheets.
- **LLM Credentials**: `GOOGLE_API_KEY` for accessing the Gemini API.

## Outputs
- **Primary**: Google Sheet `Tenders` containing extracted data.
- **Secondary**: `/temp/raw/` (HTML snapshots), `/temp/logs/` (run logs), `/temp/exports/` (dry-run CSVs).

## Spreadsheet Schema
The LLM extracts these standard fields (use null if not found):
- `id`: Internal UUID (auto-generated).
- `source`: Target ID from targets.yaml.
- `source_id`: Native tender reference number.
- `title`: Tender title.
- `url`: Link to tender details.
- `procuring_entity`: The organization issuing the tender.
- `closing_date`: Submission deadline (ISO 8601).
- `procedure`: Procurement method.
- `status`: Current status (Open, Closed, etc.).
- `description`: Short description.
- `award_date`: Award date if available.
- `scraped_at`: Timestamp of extraction.

## Environment & Credentials
- **Detailed Setup Guide**: See `directives/setup_credentials.md`.
- Required env vars (in `execution/.env`):
  - `GOOGLE_API_KEY` — API key for Google Gemini (AI extraction).
  - `GOOGLE_OAUTH_CLIENT_FILE` — path to credentials.json.
  - `GOOGLE_OAUTH_TOKEN_FILE` — path to token.json.
  - `GSHEET_ID` — target Google Sheet ID.
  - `GSHEET_SHEET_NAME` — worksheet name.
  - `LLM_MODEL` — (optional) override model, default `gemini-2.0-flash`.

## Execution Steps
1. Ensure `GOOGLE_API_KEY` is set in `.env`.
2. Run dry-run:
   ```bash
   python execution/scrape_runner.py --target <target_id> --dry-run
   ```
   - Fetches the page, sends content to LLM, saves CSV preview.
3. Review the preview CSV in `temp/exports/`.
4. Commit upload:
   ```bash
   python execution/scrape_runner.py --target <target_id> --commit
   ```

## How to Add a New Source
1. Add an entry to `directives/targets.yaml`:
   ```yaml
   - id: new_source
     name: New Source Name
     url: "https://example.com/tenders"
     parser: llm
   ```
2. Run dry-run and review output.
3. Commit when satisfied.

## File Structure
```
execution/
├── config.py           # Environment, paths, logging
├── google_sheets.py    # Google OAuth & Sheets upload
├── llm_extractor.py    # LLM prompt & extraction
├── scrape_runner.py    # Main CLI entry point
├── .env                # Environment variables
├── credentials.json    # Google OAuth credentials
└── token.json          # OAuth token (auto-generated)
```

## Runbook Snippets
- Setup virtualenv:
  ```bash
  python -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  ```
- Dry run:
  ```bash
  python execution/scrape_runner.py --target sample_tenders --dry-run
  ```
- Commit:
  ```bash
  python execution/scrape_runner.py --target sample_tenders --commit
  ```

## Change Log
- 2025-12-09 - AI Assistant - Initial implementation with Google Sheets upload.
- 2025-12-09 - AI Assistant - Refactored to LLM-based extraction using Gemini API.
- 2025-12-09 - AI Assistant - Enhanced LLM prompt for tabular data extraction.
- 2025-12-09 - AI Assistant - Refactored codebase into modular files (config, google_sheets, llm_extractor, scrape_runner).
- (Date) - (Author) - Summary of changes
