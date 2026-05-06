"""
BigO Performance Analyzer — FastAPI Application
================================================
Serves the API (at /api/v1/) and the frontend SPA (at /).
Uses SQLite for zero-config local development.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.api.router import api_router
from backend.db.database import engine, Base
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create all database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BigO Performance Analyzer",
    description="Analyze time & space complexity of your code",
    version="1.0.0",
)

# CORS — allow any origin for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check (must be before catch-all)
@app.get("/health")
def health_check():
    return {"status": "ok", "version": "1.0.0"}

# API routes
app.include_router(api_router, prefix="/api/v1")

# ---------------------------------------------------------------------------
# Serve the frontend SPA — must be LAST so it doesn't intercept API routes
# ---------------------------------------------------------------------------
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
ASSETS_DIR = os.path.join(FRONTEND_DIR, "assets")

if os.path.isdir(FRONTEND_DIR) and os.path.isdir(ASSETS_DIR):
    logger.info(f"Serving frontend from: {FRONTEND_DIR}")
    app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")

    @app.get("/")
    async def serve_root():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

    @app.get("/{catch_all:path}")
    async def serve_spa(catch_all: str):
        """Fallback: return index.html for SPA client-side routing."""
        # Don't intercept API or health routes
        if catch_all.startswith("api/") or catch_all == "health":
            return None
        file_path = os.path.join(FRONTEND_DIR, catch_all)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
else:
    logger.warning(f"Frontend directory not found at: {FRONTEND_DIR}")
