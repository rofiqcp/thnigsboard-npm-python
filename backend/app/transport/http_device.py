"""
HTTP Device API
ThingsBoard-compatible HTTP API for device communication
"""

import logging
from typing import Dict, Any, Optional, List
from uuid import UUID
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, get_timescale_db
from app.services.device_service import device_service
from app.services.telemetry_service import telemetry_service
from app.rule_engine.engine import rule_engine
from app.schemas.telemetry import TelemetryRequest

logger = logging.getLogger(__name__)

device_router = APIRouter(prefix="/api/v1", tags=["Device HTTP API"])


async def get_device_by_token(
    x_access_token: str = Header(None, alias="X-Access-Token"),
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get device by access token from header.
    Supports both X-Access-Token header and Bearer token.
    """
    token = x_access_token
    
    if not token and authorization:
        if authorization.startswith("Bearer "):
            token = authorization[7:]
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token required"
        )
    
    device = await device_service.get_by_access_token(db, token)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token"
        )
    
    return device


@device_router.post("/{device_token}/telemetry")
async def post_telemetry_by_token(
    device_token: str,
    telemetry: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
    ts_db: AsyncSession = Depends(get_timescale_db)
):
    """
    Post telemetry data using device token in URL.
    ThingsBoard compatible endpoint.
    """
    device = await device_service.get_by_access_token(db, device_token)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid device token"
        )
    
    # Save telemetry
    request = TelemetryRequest(values=telemetry)
    await telemetry_service.save_telemetry(ts_db, device.id, request)
    
    # Process through rule engine
    await rule_engine.process_telemetry(db, device.tenant_id, device.id, telemetry)
    
    return {"status": "ok"}


@device_router.post("/{device_token}/attributes")
async def post_attributes_by_token(
    device_token: str,
    attributes: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
    ts_db: AsyncSession = Depends(get_timescale_db)
):
    """
    Post client attributes using device token in URL.
    """
    device = await device_service.get_by_access_token(db, device_token)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid device token"
        )
    
    # Save attributes
    await telemetry_service.save_attributes(
        ts_db, device.id, "DEVICE", "CLIENT_SCOPE", attributes
    )
    
    return {"status": "ok"}


@device_router.get("/{device_token}/attributes")
async def get_attributes_by_token(
    device_token: str,
    client_keys: Optional[str] = None,
    shared_keys: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    ts_db: AsyncSession = Depends(get_timescale_db)
):
    """
    Get device attributes using device token in URL.
    """
    device = await device_service.get_by_access_token(db, device_token)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid device token"
        )
    
    result = {}
    
    # Get client attributes
    if client_keys:
        keys = [k.strip() for k in client_keys.split(",")]
        client_attrs = await telemetry_service.get_attributes(
            ts_db, device.id, "DEVICE", "CLIENT_SCOPE", keys
        )
        result["client"] = client_attrs
    
    # Get shared attributes
    if shared_keys:
        keys = [k.strip() for k in shared_keys.split(",")]
        shared_attrs = await telemetry_service.get_attributes(
            ts_db, device.id, "DEVICE", "SHARED_SCOPE", keys
        )
        result["shared"] = shared_attrs
    
    return result


# Alternative endpoints using header token
@device_router.post("/telemetry")
async def post_telemetry(
    telemetry: Dict[str, Any],
    device = Depends(get_device_by_token),
    db: AsyncSession = Depends(get_db),
    ts_db: AsyncSession = Depends(get_timescale_db)
):
    """
    Post telemetry data using access token in header.
    """
    # Handle both single and batch telemetry
    if isinstance(telemetry, list):
        for entry in telemetry:
            ts = entry.get("ts", int(datetime.utcnow().timestamp() * 1000))
            values = entry.get("values", {})
            request = TelemetryRequest(values=values, ts=ts)
            await telemetry_service.save_telemetry(ts_db, device.id, request)
            await rule_engine.process_telemetry(db, device.tenant_id, device.id, values)
    else:
        request = TelemetryRequest(values=telemetry)
        await telemetry_service.save_telemetry(ts_db, device.id, request)
        await rule_engine.process_telemetry(db, device.tenant_id, device.id, telemetry)
    
    return {"status": "ok"}


@device_router.post("/attributes")
async def post_attributes(
    attributes: Dict[str, Any],
    device = Depends(get_device_by_token),
    ts_db: AsyncSession = Depends(get_timescale_db)
):
    """
    Post client attributes using access token in header.
    """
    await telemetry_service.save_attributes(
        ts_db, device.id, "DEVICE", "CLIENT_SCOPE", attributes
    )
    return {"status": "ok"}


@device_router.get("/attributes")
async def get_attributes(
    client_keys: Optional[str] = None,
    shared_keys: Optional[str] = None,
    device = Depends(get_device_by_token),
    ts_db: AsyncSession = Depends(get_timescale_db)
):
    """
    Get device attributes using access token in header.
    """
    result = {}
    
    if client_keys:
        keys = [k.strip() for k in client_keys.split(",")]
        client_attrs = await telemetry_service.get_attributes(
            ts_db, device.id, "DEVICE", "CLIENT_SCOPE", keys
        )
        result["client"] = client_attrs
    
    if shared_keys:
        keys = [k.strip() for k in shared_keys.split(",")]
        shared_attrs = await telemetry_service.get_attributes(
            ts_db, device.id, "DEVICE", "SHARED_SCOPE", keys
        )
        result["shared"] = shared_attrs
    
    # If no specific keys, return all
    if not client_keys and not shared_keys:
        all_attrs = await telemetry_service.get_attributes(
            ts_db, device.id, "DEVICE", None, None
        )
        return all_attrs
    
    return result


# RPC endpoints
@device_router.get("/rpc")
async def subscribe_to_rpc(
    device = Depends(get_device_by_token),
    timeout: int = 30000
):
    """
    Subscribe to RPC commands (long polling).
    """
    # This would implement long polling for RPC commands
    # For real implementation, consider WebSockets or SSE
    return {"commands": []}


@device_router.post("/rpc/{request_id}")
async def respond_to_rpc(
    request_id: str,
    response: Dict[str, Any],
    device = Depends(get_device_by_token)
):
    """
    Respond to RPC request.
    """
    logger.info(f"RPC response from device {device.id}: {response}")
    return {"status": "ok"}


# Claim device endpoint
@device_router.post("/claim")
async def claim_device(
    claim_request: Dict[str, Any],
    device = Depends(get_device_by_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Claim a device.
    """
    secret_key = claim_request.get("secretKey")
    duration_ms = claim_request.get("durationMs", 60000)
    
    # Implement device claiming logic
    # This would update device's claiming state
    
    return {"status": "ok"}


# Firmware update endpoints
@device_router.get("/firmware")
async def get_firmware_info(
    device = Depends(get_device_by_token),
    title: Optional[str] = None,
    version: Optional[str] = None
):
    """
    Get firmware information.
    """
    # Return firmware update information if available
    return {"hasUpdate": False}


@device_router.get("/firmware/{chunk}")
async def get_firmware_chunk(
    chunk: int,
    device = Depends(get_device_by_token),
    size: int = 1024
):
    """
    Get firmware chunk for OTA update.
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="No firmware available"
    )


# Provision endpoint
@device_router.post("/provision")
async def provision_device(
    provision_request: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Provision a new device.
    """
    device_name = provision_request.get("deviceName")
    provision_key = provision_request.get("provisionDeviceKey")
    provision_secret = provision_request.get("provisionDeviceSecret")
    
    if not all([device_name, provision_key, provision_secret]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required fields"
        )
    
    # Validate provision credentials and create device
    # This would integrate with tenant's device profile settings
    
    # Return device credentials
    return {
        "status": "SUCCESS",
        "credentialsType": "ACCESS_TOKEN",
        "credentialsValue": "generated-access-token"
    }
