import pytest
from httpx import AsyncClient, ASGITransport
from typing import AsyncGenerator

from app.core.app import create_app
from app.config.settings import get_settings

# Create the FastAPI app instance for testing
app = create_app()

@pytest.fixture(scope="session")
def anyio_backend():
    """Specify that we use asyncio for async tests."""
    return "asyncio"

@pytest.fixture(scope="session")
async def client() -> AsyncGenerator[AsyncClient, None]:
    """
    Provide an AsyncClient for FastAPI endpoint testing.
    Since app uses lifespan events, ASGITransport will handle them if we use httpx >= 0.23.0
    For fully mocked tests, you'd typically override DB dependencies.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
