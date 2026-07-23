"""
API v1 Router Aggregator

Imports all individual feature routers and aggregates them under /api/v1.
This keeps the main app.py file clean and makes versioning simple.
"""

from fastapi import APIRouter

from app.api.v1 import auth, chat, health, voice

# Create the main v1 router
api_v1_router = APIRouter()

# Include feature routers
api_v1_router.include_router(auth.router)
api_v1_router.include_router(chat.router)
api_v1_router.include_router(voice.router)
api_v1_router.include_router(health.router)
