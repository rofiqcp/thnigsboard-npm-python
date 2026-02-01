"""
Tests for device endpoints.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_devices_unauthorized(client: AsyncClient):
    """Test listing devices without auth."""
    response = await client.get("/api/v1/devices")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_device_unauthorized(client: AsyncClient):
    """Test creating device without auth."""
    response = await client.post(
        "/api/v1/devices",
        json={
            "name": "Test Device",
            "type": "SENSOR"
        }
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_device_not_found(client: AsyncClient):
    """Test getting non-existent device."""
    response = await client.get(
        "/api/v1/devices/00000000-0000-0000-0000-000000000000"
    )
    assert response.status_code in [401, 404]


@pytest.mark.asyncio
async def test_device_telemetry_unauthorized(client: AsyncClient):
    """Test posting telemetry without valid token."""
    response = await client.post(
        "/api/v1/devices/invalid_token/telemetry",
        json={
            "temperature": 25.5,
            "humidity": 60
        }
    )
    assert response.status_code in [401, 404]
