"""
AI Agent Tools

Contains @tool decorated functions that the LangGraph agent can use to perform actions.
"""

import asyncio
from datetime import datetime
from typing import Optional

from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

logger = None # Delayed import or local logger if needed

@tool
def search_web(query: str) -> str:
    """
    Search the web for real-time information or facts using DuckDuckGo.
    Use this tool when you need up-to-date knowledge that you don't inherently possess.
    """
    try:
        search = DuckDuckGoSearchRun()
        return search.invoke(query)
    except Exception as e:
        return f"Web search failed: {str(e)}"

@tool
def get_current_date_and_time() -> str:
    """
    Returns the current local date and time.
    """
    now = datetime.now()
    return now.strftime("%A, %B %d, %Y, %I:%M %p")

@tool
def get_weather(location: str) -> str:
    """
    Get the current weather for a specific location.
    (This is currently a simulated tool).
    """
    # Simulated weather response for now
    return f"The current weather in {location} is 72°F (22°C) and partly cloudy."

# List of all available tools to bind to the LLM
AVAILABLE_TOOLS = [
    search_web,
    get_current_date_and_time,
    get_weather,
]
