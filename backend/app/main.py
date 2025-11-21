"""
FastAPI Application Entry Point
Thunderbird SpamSmartAI Backend
"""

import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__, __api_version__
from app.core.config import settings
from app.core.constants import Thresholds
from app.core.database import init_db, close_db
from app.api.v1 import email as email_router
from app.api.v1 import feedback as feedback_router


# Startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    print(f"🚀 Starting Thunderbird SpamSmartAI v{__version__}")
    print(f"📊 Environment: {settings.env}")
    print(f"🗄️  Database: {settings.db_path}")
    print(f"🤖 Ollama: {settings.ollama_host} (model: {settings.ollama_model})")

    # Initialize database
    await init_db()
    print("✅ Database initialized")

    # Store start time
    app.state.start_time = time.time()

    yield

    # Shutdown
    print("🛑 Shutting down...")
    await close_db()
    print("✅ Cleanup complete")


# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=__version__,
    lifespan=lifespan,
)

# CORS middleware (for Thunderbird extension)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# Root Endpoints
# =============================================================================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Thunderbird SpamSmartAI API",
        "version": __version__,
        "api_version": __api_version__,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    Returns system health status and uptime
    """
    uptime_seconds = time.time() - app.state.start_time

    return {
        "status": "healthy",
        "version": __version__,
        "api_version": __api_version__,
        "uptime": round(uptime_seconds, 2),
        "environment": settings.env,
        "ollama": {
            "host": settings.ollama_host,
            "model": settings.ollama_model,
            "status": "not_checked"  # Phase 2: add actual Ollama health check
        },
        "database": {
            "path": settings.db_path,
            "status": "connected"  # Phase 2: add actual DB health check
        }
    }


@app.get("/api/v1/config")
async def get_config():
    """
    Get system configuration
    Returns non-sensitive configuration values
    """
    return {
        "version": __version__,
        "api_version": __api_version__,
        "embedding_model": settings.embedding_model,
        "ollama_model": settings.ollama_model,
        "features": {
            "categorization": True,
            "spam_detection": True,
            "priority_scoring": True,
            "action_extraction": False,  # Phase 3
            "auto_reply_suggestions": False,  # Phase 3
        },
        "thresholds": {
            "spam_auto_block": Thresholds.SPAM_AUTO_BLOCK_THRESHOLD,
            "spam_likely": Thresholds.SPAM_LIKELY_THRESHOLD,
            "priority_high": Thresholds.PRIORITY_HIGH_THRESHOLD,
            "priority_medium": Thresholds.PRIORITY_MEDIUM_THRESHOLD,
        }
    }


# =============================================================================
# API Routers
# =============================================================================

# Include v1 API routers
app.include_router(
    email_router.router,
    prefix=f"/api/{__api_version__}",
    tags=["email"]
)

app.include_router(
    feedback_router.router,
    prefix=f"/api/{__api_version__}",
    tags=["feedback"]
)


# =============================================================================
# Error Handlers
# =============================================================================

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler"""
    return JSONResponse(
        status_code=404,
        content={
            "status": "error",
            "error_type": "not_found",
            "message": "Endpoint not found",
            "path": str(request.url.path)
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 handler"""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "error_type": "internal_error",
            "message": "Internal server error",
            "details": str(exc) if settings.is_development else "An unexpected error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.is_development,
        log_level=settings.log_level.lower()
    )
