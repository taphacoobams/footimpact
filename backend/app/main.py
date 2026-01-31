"""
Main application file for the FootImpact API.
"""
from fastapi import FastAPI
import uvicorn

from app.api import api_router
from app.config import API_PREFIX, API_TITLE, API_DESCRIPTION, API_VERSION
from app.database import init_db
from app.middleware.cors_middleware import CustomCORSMiddleware

# Create FastAPI application
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION
)

# Add custom CORS middleware
app.add_middleware(CustomCORSMiddleware)

# Include API router
app.include_router(api_router, prefix=API_PREFIX)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to FootImpact API",
        "docs": "/docs",
        "version": API_VERSION
    }


@app.get("/api/v1/test")
async def test_api():
    """Test API endpoint."""
    return {
        "message": "API test successful",
        "status": "ok"
    }


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)