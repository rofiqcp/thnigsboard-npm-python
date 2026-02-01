"""
Tests for telemetry endpoints.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_telemetry_unauthorized(client: AsyncClient):
    """Test getting telemetry without auth."""
    response = await client.get(
        "/api/v1/telemetry",
        params={
            "entity_id": "00000000-0000-0000-0000-000000000000",
            "entity_type": "DEVICE"
        }
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_post_telemetry_invalid(client: AsyncClient):
    """Test posting invalid telemetry."""
    response = await client.post(
        "/api/v1/telemetry",
        json={
            "invalid": "data"
        }
    )
    assert response.status_code in [401, 422]


@pytest.mark.asyncio
async def test_get_latest_telemetry_unauthorized(client: AsyncClient):
    """Test getting latest telemetry without auth."""
    response = await client.get(
        "/api/v1/telemetry/latest",
        params={
            "entity_id": "00000000-0000-0000-0000-000000000000"
        }
    )
    assert response.status_code == 401
