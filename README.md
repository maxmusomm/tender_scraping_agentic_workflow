# Tender Scraping Workflow

An AI-powered tender scraping system that extracts procurement notices from government websites and delivers them as structured CSV data. Built with LLM-based extraction using Google Gemini, this tool can intelligently parse tender listings without requiring custom CSS selectors for each website.

## 🎯 Purpose

This project solves the problem of aggregating tender notices from various procurement portals. Instead of manually checking multiple websites or writing brittle web scrapers with hardcoded selectors, this system:

1. **Uses AI to understand page structure**: The LLM analyzes the HTML and identifies tender listings, even when layouts change
2. **Extracts structured data**: Automatically pulls title, organization, deadlines, procedure type, and more
3. **Delivers clean CSV output**: Returns normalized data ready for analysis or import into other systems
4. **Works as both CLI and API**: Run locally for testing or deploy as a serverless function

## 🚀 Features

- **AI-Powered Extraction**: Uses Google Gemini to intelligently parse tender listings
- **Serverless API**: Deployed on Vercel with global edge distribution
- **Local CLI Tool**: Run scrapes from the command line and export to CSV or Google Sheets
- **Zero Configuration**: No CSS selectors needed - just provide a URL
- **Flexible Output**: Export to CSV (local/download) or push to Google Sheets

## 📋 Usage

### Option 1: Use the Serverless API (Recommended)

Simply send a POST request with the target URL:

```bash
curl -X POST "https://tender-screaping-workflow-jvn6vwdqr-maxmusomms-projects.vercel.app/scrape" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://eprocure.zppa.org.zm/epps/quickSearchAction.do?searchSelect=6"}' \
     --output tenders.csv
```

**Optional: Provide your own Gemini API key**
```bash
curl -X POST "https://tender-screaping-workflow-jvn6vwdqr-maxmusomms-projects.vercel.app/scrape" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com/tenders", "gemini_api_key": "YOUR_KEY"}' \
     --output tenders.csv
```

### Option 2: Run Locally

#### Prerequisites
- Python 3.9+
- Google Gemini API Key ([Get one here](https://aistudio.google.com/))
- (Optional) Google Cloud OAuth credentials for Sheets integration

#### Installation

1. **Clone the repository**
```bash
git clone https://github.com/maxmusomm/tender_scraping_agentic_workflow.git
cd tender_scraping_agentic_workflow
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Create `execution/.env`:
```bash
# Required
GOOGLE_API_KEY=your-gemini-api-key

# Optional: For Google Sheets integration
GOOGLE_OAUTH_CLIENT_FILE=credentials.json
GOOGLE_OAUTH_TOKEN_FILE=token.json
GSHEET_ID=your-sheet-id
GSHEET_SHEET_NAME=Tenders

# Optional: Scraping config
SCRAPE_USER_AGENT=TenderScraper/1.0
HTTP_TIMEOUT=30
LLM_MODEL=gemini-2.5-flash-lite
```

#### Local CLI Usage

**1. Add a target to `directives/targets.yaml`:**
```yaml
- id: my_source
  name: My Tender Portal
  url: "https://example.com/tenders"
  parser: llm
```

**2. Run a dry-run (exports to CSV):**
```bash
python execution/scrape_runner.py --target my_source --dry-run
```
Output will be saved to `temp/exports/`

**3. Commit to Google Sheets:**
```bash
python execution/scrape_runner.py --target my_source --commit
```

**4. Run the API locally:**
```bash
uvicorn api.index:app --reload
```
Then test:
```bash
curl -X POST "http://localhost:8000/scrape" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com/tenders"}' \
     --output tenders.csv
```

## 📊 Output Schema

The CSV contains the following columns:

| Column | Description |
|--------|-------------|
| `id` | Unique UUID for the record |
| `source_url` | The URL that was scraped |
| `source_id` | Native ID/reference from the source (if available) |
| `title` | Tender title/name |
| `url` | Link to tender details page |
| `procuring_entity` | Organization issuing the tender |
| `closing_date` | Submission deadline (ISO 8601) |
| `procedure` | Procurement method (e.g., "Open Bidding National") |
| `status` | Current status (e.g., "Bid Submission", "Closed") |
| `description` | Brief description (if available) |
| `award_date` | Award date (if available) |
| `scraped_at` | Timestamp of extraction |

## 🏗️ Architecture

```
├── api/
│   └── index.py              # FastAPI serverless function
├── execution/
│   ├── config.py             # Environment & paths
│   ├── core_workflow.py      # Main scraping logic
│   ├── llm_extractor.py      # Gemini API integration
│   ├── google_sheets.py      # Google Sheets upload
│   └── scrape_runner.py      # CLI entry point
├── directives/
│   ├── targets.yaml          # Target configurations
│   ├── scrape_tenders.md     # CLI workflow documentation
│   └── serverless_api.md     # API documentation
├── vercel.json               # Vercel deployment config
└── requirements.txt          # Python dependencies
```

## 🔧 Google Sheets Integration (Optional)

To upload results to Google Sheets:

1. **Create a Google Cloud Project** and enable the Sheets API
2. **Download OAuth credentials** as `execution/credentials.json`
3. **Set environment variables** in `execution/.env`
4. **Run the first time** - it will open a browser for OAuth consent

See `directives/setup_credentials.md` for detailed steps.

## 🚀 Deployment

The project is configured for Vercel deployment:

1. **Install Vercel CLI**
```bash
npm install -g vercel
# or with bun
bun install -g vercel
```

2. **Deploy**
```bash
vercel --prod
```

3. **Add environment variables** in Vercel dashboard:
   - Go to Project Settings → Environment Variables
   - Add `GOOGLE_API_KEY`

## 🧪 Example

Scraping the Zambia Public Procurement Authority portal:

```bash
curl -X POST "https://tender-screaping-workflow-jvn6vwdqr-maxmusomms-projects.vercel.app/scrape" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://eprocure.zppa.org.zm/epps/quickSearchAction.do?searchSelect=6"}' \
     --output zambia_tenders.csv
```

Result:
```csv
id,source_url,title,procuring_entity,closing_date,procedure,status
bf2f044f...,https://...,TENDER FOR COMPLETION OF...,Provincial Health Office,2026-01-08T10:00:00,Open Bidding National,Bid Submission
```

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please open an issue or PR.

## 🔗 Links

- [Live API](https://tender-screaping-workflow-jvn6vwdqr-maxmusomms-projects.vercel.app)
- [GitHub Repository](https://github.com/maxmusomm/tender_scraping_agentic_workflow)
- [Google Gemini API](https://ai.google.dev/)
