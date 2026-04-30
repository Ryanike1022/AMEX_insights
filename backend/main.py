"""
main.py — FastAPI application entry point

Responsibilities:
  - Creates the FastAPI app
  - Loads DuckDB on startup via init_db()
  - Registers all routers
  - Closes DuckDB on shutdown via close_db()
  - Adds CORS so the React frontend can talk to the backend

Run with:
  uvicorn backend.main:app --reload --port 8000

Then visit:
  http://localhost:8000/health        → health check
  http://localhost:8000/docs          → interactive API docs (Swagger UI)
  http://localhost:8000/redoc         → alternative API docs
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import init_db, close_db
from backend.routers import overview, cards, categories, segments, holiday, macro, campaigns, chat

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
log = logging.getLogger(__name__)


# ── Lifespan — startup and shutdown ──────────────────────────────────────────
# Modern FastAPI pattern — replaces deprecated @app.on_event("startup")

@asynccontextmanager
async def lifespan(app: FastAPI):

    # ── Startup ───────────────────────────────────────────────────────────────
    log.info("Starting Amex Portfolio Intelligence API...")
    init_db()           # Load CSV into DuckDB once at startup
    log.info("API ready.")

    yield               # App runs here

    # ── Shutdown ──────────────────────────────────────────────────────────────
    log.info("Shutting down...")
    close_db()          # Close DuckDB cleanly
    log.info("Shutdown complete.")


# ── FastAPI app ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="Amex Portfolio Intelligence API",
    description="Backend API for the Amex spend analytics dashboard.",
    version="1.0.0",
    lifespan=lifespan,
)


# ── CORS ──────────────────────────────────────────────────────────────────────
# Allows the React dev server (port 5173) to call the API (port 8000)
# In production replace the origins list with your actual frontend domain

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",    # Vite dev server default port
        "http://localhost:3000",    # React dev server default port
        "http://localhost:5174",    # fallback
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routers ───────────────────────────────────────────────────────────────────
# Add each router here as you build them
# Each one mounts its own /api/... prefix

app.include_router(overview.router)

# Uncomment as you build each router:
# from backend.routers import cards, categories, segments, holiday, macro, campaigns
app.include_router(cards.router)
app.include_router(categories.router)
app.include_router(segments.router)
app.include_router(holiday.router)
app.include_router(macro.router)
app.include_router(campaigns.router)
app.include_router(chat.router)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health_check():
    """
    Confirms the API is running and DuckDB is loaded.
    Hit this first after starting the server.
    """
    from backend.database import get_db
    try:
        db = get_db()
        row_count = db.execute("SELECT COUNT(*) FROM portfolio").fetchone()[0]
        return {
            "status":       "ok",
            "rows_loaded":  row_count,
            "message":      "API is running and DuckDB is ready.",
        }
    except Exception as e:
        return {
            "status":   "error",
            "message":  str(e),
        }