"""
AI Voice Assistant — FastAPI Entrypoint

Run locally for development:
    uvicorn main:app --reload --port 8000

Run for production:
    uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
"""

from app.core.app import create_app

# The FastAPI application instance created by the factory.
# This is what Uvicorn / Gunicorn imports and runs.
app = create_app()
