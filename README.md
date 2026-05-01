Use this for `README.md`:

```text
# AMEX Portfolio Intelligence Prototype

This repository contains an early prototype of an analytics platform for exploring synthetic American Express-style portfolio transaction data.

## What it currently includes

- FastAPI backend
- DuckDB-based analytics layer
- React/Vite prototype UI
- Modular analytics routes for:
  - Overview
  - Cards
  - Categories
  - Segments
  - Holiday
  - Macro
  - Campaigns
- Initial AI/agent scaffolding for natural-language querying

## Current status

The backend is functional and loads the current CSV dataset into DuckDB. The analytics endpoints are working at the API level. The Overview section is connected in the UI.

This is still a prototype. The larger intended data model, full AI chat wiring, report generation, and several remaining sections are not yet fully implemented.

## Current dataset

The current implementation uses:

`data/amex_dec2025_dashboard_data_v3.csv`

This is an interim dataset and not yet the final intended full data foundation.

## Run backend

From the project root:

```bash
uvicorn backend.main:app --reload --port 8000
```

Backend docs:

- `http://localhost:8000/docs`
- `http://localhost:8000/health`

## Run frontend

From the frontend directory:

```bash
npm install
npm run dev
```

## Notes

- Chat/agent endpoint is not fully wired end-to-end yet
- Some agent tools are still stubs
- UI is partially scaffolded and not fully complete
- This repo is being shared as a prototype foundation / handoff state
```

If you want, I can also give you a **slightly more polished 6-line version** if you want it to look even cleaner.
