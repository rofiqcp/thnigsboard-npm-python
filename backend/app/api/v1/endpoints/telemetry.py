"""
Telemetry API Endpoints
"""

from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_timescale_db
from app.core.security import get_current_user, TokenPayload
from app.schemas.telemetry import (
    TelemetryRequest, TelemetryQuery, TelemetryResponse,
    AttributeRequest
)
from app.services.telemetry_service import telemetry_service

router = APIRouter()


@router.post("/DEVICE/{device_id}/timeseries/any")
async def save_device_telemetry(
    device_id: UUID,
    telemetry: TelemetryRequest,
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Save device telemetry data
    """
    await telemetry_service.save_telemetry(db, device_id, telemetry)
    return {"message": "Telemetry saved successfully"}


@router.post("/ASSET/{asset_id}/timeseries/any")
async def save_asset_telemetry(
    asset_id: UUID,
    telemetry: TelemetryRequest,
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Save asset telemetry data
    """
    await telemetry_service.save_telemetry(db, asset_id, telemetry)
    return {"message": "Telemetry saved successfully"}


@router.get("/DEVICE/{device_id}/values/timeseries")
async def get_device_telemetry(
    device_id: UUID,
    keys: str = Query(..., description="Comma-separated list of keys"),
    start_ts: Optional[int] = Query(None, description="Start timestamp in milliseconds"),
    end_ts: Optional[int] = Query(None, description="End timestamp in milliseconds"),
    limit: int = Query(default=100, ge=1, le=10000),
    agg: Optional[str] = Query(None, description="Aggregation: NONE, MIN, MAX, AVG, SUM, COUNT"),
    order_by: str = Query(default="DESC", pattern="^(ASC|DESC)$"),
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get device telemetry time series data
    """
    key_list = [k.strip() for k in keys.split(",")]
    
    query = TelemetryQuery(
        keys=key_list,
        start_ts=datetime.utcfromtimestamp(start_ts / 1000) if start_ts else None,
        end_ts=datetime.utcfromtimestamp(end_ts / 1000) if end_ts else None,
        limit=limit,
        agg=agg,
        order_by=order_by
    )
    
    data = await telemetry_service.get_timeseries(db, device_id, query)
    return data


@router.get("/DEVICE/{device_id}/values/attributes")
async def get_device_attributes(
    device_id: UUID,
    keys: Optional[str] = Query(None, description="Comma-separated list of keys"),
    scope: Optional[str] = Query(None, description="Attribute scope"),
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get device attributes
    """
    key_list = [k.strip() for k in keys.split(",")] if keys else None
    
    data = await telemetry_service.get_attributes(
        db, device_id, "DEVICE", scope, key_list
    )
    return data


@router.post("/DEVICE/{device_id}/attributes/{scope}")
async def save_device_attributes(
    device_id: UUID,
    scope: str,
    attributes: Dict[str, Any],
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Save device attributes
    """
    await telemetry_service.save_attributes(
        db, device_id, "DEVICE", scope, attributes
    )
    return {"message": "Attributes saved successfully"}


@router.delete("/DEVICE/{device_id}/attributes/{scope}")
async def delete_device_attributes(
    device_id: UUID,
    scope: str,
    keys: str = Query(..., description="Comma-separated list of keys"),
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete device attributes
    """
    key_list = [k.strip() for k in keys.split(",")]
    
    count = await telemetry_service.delete_attributes(
        db, device_id, "DEVICE", scope, key_list
    )
    return {"message": f"Deleted {count} attributes"}


@router.delete("/DEVICE/{device_id}/timeseries/delete")
async def delete_device_telemetry(
    device_id: UUID,
    keys: str = Query(..., description="Comma-separated list of keys"),
    start_ts: Optional[int] = Query(None, description="Start timestamp in milliseconds"),
    end_ts: Optional[int] = Query(None, description="End timestamp in milliseconds"),
    delete_all: bool = Query(default=False),
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete device telemetry data
    """
    key_list = [k.strip() for k in keys.split(",")]
    
    count = await telemetry_service.delete_telemetry(
        db,
        device_id,
        key_list,
        datetime.utcfromtimestamp(start_ts / 1000) if start_ts else None,
        datetime.utcfromtimestamp(end_ts / 1000) if end_ts else None,
        delete_all
    )
    return {"message": f"Deleted {count} telemetry entries"}


# Latest telemetry
@router.get("/DEVICE/{device_id}/values/attributes/latest")
async def get_device_latest_telemetry(
    device_id: UUID,
    keys: Optional[str] = Query(None, description="Comma-separated list of keys"),
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get latest device telemetry values
    """
    key_list = [k.strip() for k in keys.split(",")] if keys else None
    
    data = await telemetry_service.get_latest_telemetry(db, device_id, key_list)
    return data


# Asset endpoints
@router.get("/ASSET/{asset_id}/values/timeseries")
async def get_asset_telemetry(
    asset_id: UUID,
    keys: str = Query(..., description="Comma-separated list of keys"),
    start_ts: Optional[int] = Query(None),
    end_ts: Optional[int] = Query(None),
    limit: int = Query(default=100, ge=1, le=10000),
    order_by: str = Query(default="DESC"),
    db: AsyncSession = Depends(get_timescale_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get asset telemetry time series data
    """
    key_list = [k.strip() for k in keys.split(",")]
    
    query = TelemetryQuery(
        keys=key_list,
        start_ts=datetime.utcfromtimestamp(start_ts / 1000) if start_ts else None,
        end_ts=datetime.utcfromtimestamp(end_ts / 1000) if end_ts else None,
        limit=limit,
        order_by=order_by
    )
    
    data = await telemetry_service.get_timeseries(db, asset_id, query)
    return data
