import pytest
from unittest.mock import patch
from httpx import AsyncClient

@pytest.mark.anyio
@patch('app.services.auth_service.AuthService.register_user')
async def test_register_user_success(mock_register, client: AsyncClient):
    """
    Test user registration endpoint with a mocked AuthService.
    """
    # Configure the mock to return a fake successful response
    mock_register.return_value = {
        "user": {
            "id": "fake_id",
            "email": "test@example.com",
            "full_name": "Test User",
            "is_active": True
        },
        "tokens": {
            "access_token": "fake_access_jwt",
            "refresh_token": "fake_refresh_jwt",
            "token_type": "bearer",
            "expires_in": 1800
        }
    }

    payload = {
        "email": "test@example.com",
        "password": "StrongPassword123!",
        "full_name": "Test User"
    }

    response = await client.post("/api/v1/auth/register", json=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["data"]["user"]["email"] == "test@example.com"
    assert data["data"]["tokens"]["access_token"] == "fake_access_jwt"

@pytest.mark.anyio
@patch('app.services.auth_service.AuthService.login_user')
async def test_login_user_success(mock_login, client: AsyncClient):
    """
    Test user login endpoint with a mocked AuthService.
    """
    mock_login.return_value = {
        "user": {
            "id": "fake_id",
            "email": "test@example.com",
            "full_name": "Test User",
            "is_active": True
        },
        "tokens": {
            "access_token": "fake_access_jwt",
            "refresh_token": "fake_refresh_jwt",
            "token_type": "bearer",
            "expires_in": 1800
        }
    }

    # FastAPI's OAuth2PasswordRequestForm requires Form data (x-www-form-urlencoded), not JSON
    payload = {
        "username": "test@example.com",
        "password": "StrongPassword123!"
    }

    response = await client.post("/api/v1/auth/login", data=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["user"]["email"] == "test@example.com"
