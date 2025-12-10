# Serverless Tender Scraper API

## Purpose
To provide a scalable, serverless API endpoint that accepts a target URL and returns extracted tender data as a CSV file, removing the need for local infrastructure or persistent storage.

## Architecture
- **Provider**: Vercel (Python Runtime).
- **Framework**: FastAPI (via `api/index.py`).
- **Core Logic**: Reuses `execution/core_workflow.py` which is decoupled from the file system.
- **State**: Stateless. CSVs are generated in-memory (`io.StringIO`) and streamed to the client.

## API Specification

### Endpoint
`POST /scrape`

### Request Body (JSON)
```json
{
  "url": "https://example.com/tenders",
  "gemini_api_key": "optional-api-key-override"
}
```
- `url` (Required): The webpage to scrape.
- `gemini_api_key` (Optional): If provided, overrides the server's environment variable.

### Response
- **Status 200**: Returns a downloadable `.csv` file.
  - Header: `Content-Disposition: attachment; filename=tenders.csv`
  - Header: `Content-Type: text/csv`
- **Status 500**: Error message if scraping or validaton fails.

## Codebase Refactoring
To support this, the project was split into modular components:
1.  **`execution/core_workflow.py`**: The "pure" logic. Fetches HTML --> call LLM --> normalizes data --> returns list of dicts. No CLI or file writing dependencies.
2.  **`execution/llm_extractor.py`**: Updated to accept `api_key` as an argument (dependency injection).
3.  **`api/index.py`**: The Vercel/FastAPI entry point that handles HTTP requests and CSV serialization.
4.  **`vercel.json`**: Configures Vercel to route all traffic to `api/index.py`.

## Deployment Instructions

### Prerequisites
- Vercel CLI installed (`npm i -g vercel`) or GitHub integration.

### Steps
1.  **Deploy**:
    ```bash
    vercel
    ```
2.  **Environment Variables**:
    Ensure `GOOGLE_API_KEY` is set in Vercel project settings if you don't plan to send it in every request.

## Local Testing
1.  **Start Server**:
    ```bash
    uvicorn api.index:app --reload
    ```
2.  **Test Request**:
    ```bash
    curl -X POST "http://localhost:8000/scrape" \
      -H "Content-Type: application/json" \
      -d '{"url": "https://eprocure.zppa.org.zm/..."}' \
      --output tenders.csv
    ```

## Security Note
- `.gitignore` has been added to exclude sensitive files (`.env`, `credentials.json`, logs) from version control/deployment.
- The API expects the client to trust the server or provide their own API key.
