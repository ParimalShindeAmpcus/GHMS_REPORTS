"""
Main entry point for GHMS Backend API server.

Run this file to start the FastAPI server:
    python main.py

Or use uvicorn directly:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import uvicorn
from app.main import app

if __name__ == "__main__":
    # Run development server with auto-reload
    # Remove --reload flag for production
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on file changes
        log_level="info",
    )
