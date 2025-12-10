import sys
from pathlib import Path

# Add parent directory to path so we can import execution modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from typing import Optional
import io
import csv
from execution.core_workflow import scrape_url

app = FastAPI()

class ScrapeRequest(BaseModel):
    url: str
    gemini_api_key: Optional[str] = None

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/scrape")
async def scrape_endpoint(request: ScrapeRequest):
    try:
        # data is a list of dicts
        records = scrape_url(request.url, api_key=request.gemini_api_key)
        
        if not records:
             # Return empty CSV
             return Response(content="", media_type="text/csv")
        
        # Convert to CSV string in memory
        output = io.StringIO()
        keys = records[0].keys()
        writer = csv.DictWriter(output, fieldnames=keys)
        writer.writeheader()
        writer.writerows(records)
        csv_content = output.getvalue()
        
        # Return as downloadable file
        headers = {
            "Content-Disposition": "attachment; filename=tenders.csv"
        }
        return Response(content=csv_content, media_type="text/csv", headers=headers)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
