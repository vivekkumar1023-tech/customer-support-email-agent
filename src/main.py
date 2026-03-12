"""Application entry-point – creates and configures the FastAPI app."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from src.api.routes import router
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)
_STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown logic."""
    # ── Startup: auto-build FAISS index if one doesn't exist ──
    from src.services.knowledge_base import ingest_knowledge_base

    logger.info("🔍 Checking FAISS knowledge-base index …")
    count = ingest_knowledge_base(force=False)
    if count:
        logger.info("✅ FAISS index created with %d chunks", count)
    else:
        logger.info("✅ FAISS index already up-to-date")

    yield  # ← app runs here

    # ── Shutdown ──
    logger.info("👋 Shutting down")


def create_app() -> FastAPI:
    """Factory that returns a fully-configured FastAPI application."""
    app = FastAPI(
        title="Customer Support Email Agent",
        description="LangGraph-powered agent that classifies, retrieves context, and drafts replies to customer emails.",
        version="0.1.0",
        lifespan=lifespan,
    )

    # ── API routes ───────────────────────────────────────────
    app.include_router(router, prefix="/api/v1")

    # ── Static assets (CSS, JS) ──────────────────────────────
    app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")

    # ── HTML page routes ─────────────────────────────────────
    @app.get("/", include_in_schema=False)
    async def serve_compose_page():
        """Serve the Compose / Test mock-email page."""
        return FileResponse(str(_STATIC_DIR / "index.html"))

    @app.get("/inbox", include_in_schema=False)
    async def serve_inbox_page():
        """Serve the Inbox viewer page."""
        return FileResponse(str(_STATIC_DIR / "inbox.html"))

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.APP_ENV == "development",
    )
