# Beep Job Feed (Fresher Job Feed API + Mobile-First UI)

A cleaned, deduplicated fresher job feed built on `data/jobs.json` (325 posts), fixing all 3 failing starter tests and adding both a FastAPI search backend and a mobile-first frontend page.

## Run Tests

```bash
pip install -r requirements.txt
pytest -q
```

## Run Backend API + Mobile-First UI Locally

```bash
uvicorn app:app --reload
```

- **Mobile-first UI:** `http://127.0.0.1:8000/`
- **Search API:** `GET http://127.0.0.1:8000/jobs?city=Pune&q=analyst`
  - Query params:
    - `city` — optional city name or alias (e.g. `Pune`, `bangalore`, `gurgaon`, `delhi`, `navi mumbai`)
    - `q` — optional case-insensitive substring match against role `title`
    - `fresher_only` — optional boolean (default `true`, keeps 0–1 yr / fresher / internship roles)
  - Returns JSON array sorted newest first (`posted_on` descending).
- **Cities endpoint:** `GET http://127.0.0.1:8000/cities`
- **Health endpoint:** `GET http://127.0.0.1:8000/health`

## Static Hosting (GitHub Pages / Netlify / Vercel)

`index.html` automatically detects when the FastAPI backend is absent and falls back to loading `./data/jobs.json` with the exact same normalization, fresher filter, deduplication, and newest-first sorting in the browser.
