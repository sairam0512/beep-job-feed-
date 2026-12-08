"""FastAPI server exposing GET /jobs and serving the mobile-first fresher job feed."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"
INDEX_PATH = BASE_DIR / "index.html"

JOBS = load(str(DATA_PATH))

app = FastAPI(title="Beep Job Feed API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse(INDEX_PATH)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "total_raw": len(JOBS),
        "fresher_count": len(search(JOBS, fresher_only=True)),
    }


@app.get("/cities")
def list_cities(fresher_only: bool = Query(default=True)):
    results = search(JOBS, fresher_only=fresher_only)
    return sorted({j["city"] for j in results if j.get("city")})


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = Query(default=None, description="City name or alias (e.g. Pune, bangalore)"),
    q: Optional[str] = Query(default=None, description="Case-insensitive substring match on role title"),
    fresher_only: bool = Query(default=True, description="Only include 0-1 year / fresher / internship roles"),
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
