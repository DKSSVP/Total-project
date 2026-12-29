import threading
import webbrowser
import json
import os
import re
import uuid
from pathlib import Path
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl

load_dotenv()

API_KEY = os.getenv("CONTEXT_DEV_API_KEY")
BASE_URL = "https://api.context.dev/v1"

PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "results"
FRONTEND_DIR = PROJECT_DIR / "frontend"

RESULTS_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Context.dev Web Scraping Dashboard")


class ScrapeRequest(BaseModel):
    url: HttpUrl


def context_headers():
    if not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Context.dev API key is not configured."
        )

    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "service": "Context.dev Web Scraping Dashboard",
        "api_key_configured": bool(API_KEY)
    }


@app.post("/api/scrape")
def submit_scrape(request: ScrapeRequest):
    parsed_url = urlparse(str(request.url))

    if parsed_url.scheme not in ("http", "https"):
        raise HTTPException(
            status_code=400,
            detail="Only HTTP and HTTPS URLs are supported."
        )

    payload = {
        "input": {
            "mode": "scrape",
            "data": {
                "formats": {
                    "markdown": True
                },
                "urls": [
                    {
                        "url": str(request.url),
                        "itemId": "page-1"
                    }
                ]
            }
        },
        "tags": ["day34-context-dev"]
    }

    idempotency_key = str(uuid.uuid4())

    headers = context_headers()
    headers["Idempotency-Key"] = idempotency_key

    try:
        response = requests.post(
            f"{BASE_URL}/batch/submit",
            headers=headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        batch = response.json()

        return {
            "message": "Scraping batch submitted successfully.",
            "batch_id": batch.get("id"),
            "status": batch.get("status"),
            "credits_reserved": batch.get("credits", {}).get("reserved"),
            "submitted": batch.get("input", {}).get("submitted")
        }

    except requests.RequestException as exc:
        detail = "Context.dev submission failed."

        if exc.response is not None:
            detail = exc.response.text[:1000]

        raise HTTPException(status_code=502, detail=detail)


@app.get("/api/batches/{batch_id}")
def get_batch_status(batch_id: str):
    try:
        response = requests.get(
            f"{BASE_URL}/batch/{batch_id}",
            headers=context_headers(),
            timeout=30
        )
        response.raise_for_status()
        batch = response.json()

        return {
            "batch_id": batch.get("id"),
            "status": batch.get("status"),
            "progress": batch.get("progress", {}),
            "credits": batch.get("credits", {}),
            "page_errors": batch.get("page_errors", [])
        }

    except requests.RequestException as exc:
        detail = "Unable to retrieve batch status."

        if exc.response is not None:
            detail = exc.response.text[:1000]

        raise HTTPException(status_code=502, detail=detail)


@app.get("/api/batches/{batch_id}/results")
def get_batch_results(batch_id: str):
    try:
        status_response = requests.get(
            f"{BASE_URL}/batch/{batch_id}",
            headers=context_headers(),
            timeout=30
        )
        status_response.raise_for_status()
        batch = status_response.json()

        if batch.get("status") not in (
            "completed", "cancelled", "failed"
        ):
            raise HTTPException(
                status_code=409,
                detail="Batch is not finished yet."
            )

        all_results = []
        cursor = None

        while True:
            params = {"limit": 100}

            if cursor:
                params["cursor"] = cursor

            response = requests.get(
                f"{BASE_URL}/batch/{batch_id}/results",
                headers=context_headers(),
                params=params,
                timeout=60
            )
            response.raise_for_status()

            page = response.json()
            all_results.extend(
                page.get("data", page.get("records", []))
            )

            if not page.get("has_more"):
                break

            cursor = page.get("next_cursor")

            if not cursor:
                break

        output_path = RESULTS_DIR / f"{batch_id}.json"

        with output_path.open("w", encoding="utf-8") as file:
            json.dump(all_results, file, indent=4, ensure_ascii=False)

        return {
            "message": "Raw scraping results retrieved successfully.",
            "batch_id": batch_id,
            "total_records": len(all_results),
            "results": all_results,
            "saved_file": output_path.name
        }

    except HTTPException:
        raise

    except requests.RequestException as exc:
        detail = "Unable to retrieve scraping results."

        if exc.response is not None:
            detail = exc.response.text[:1000]

        raise HTTPException(status_code=502, detail=detail)


@app.get("/api/download/{batch_id}")
def download_results(batch_id: str):
    from fastapi.responses import FileResponse

    if not re.fullmatch(r"[A-Za-z0-9_-]+", batch_id):
        raise HTTPException(status_code=400, detail="Invalid batch ID.")

    result_file = RESULTS_DIR / f"{batch_id}.json"

    if not result_file.is_file():
        raise HTTPException(
            status_code=404,
            detail="Results file not found."
        )

    return FileResponse(
        path=result_file,
        filename=f"{batch_id}_results.json",
        media_type="application/json"
    )


app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend"
)

if __name__ == "__main__":
    import uvicorn

    HOST = "127.0.0.1"
    PORT = 8000
    URL = f"http://{HOST}:{PORT}"

    print("\nStarting Day 34 Context.dev Web Scraping Dashboard...")
    print(f"Server URL: {URL}")
    print("Opening dashboard in your browser...")

    # Automatically open the browser after server startup begins
    threading.Timer(
        1.5,
        lambda: webbrowser.open(URL)
    ).start()

    # Start FastAPI server
    uvicorn.run(
        app,
        host=HOST,
        port=PORT,
        reload=False
    )