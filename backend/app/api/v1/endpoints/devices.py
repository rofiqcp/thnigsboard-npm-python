"""
Device API Endpoints
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload, SYS_ADMIN, TENANT_ADMIN, CUSTOMER_USER
from app.schemas.device import (
    DeviceCreate, DeviceUpdate, DeviceResponse,
    DeviceCredentialsResponse, DeviceCredentialsCreate
)
from app.schemas.base import PageData
from app.services.device_service import device_service

router = APIRouter()


def get_tenant_id(current_user: TokenPayload) -> UUID:
    """Get tenant ID from current user"""
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )
    return UUID(current_user.tenant_id)


@router.post("", response_model=DeviceResponse)
async def create_device(
    device_in: DeviceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Create a new device
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    tenant_id = get_tenant_id(current_user)
    
    # Check if device with same name exists
    existing = await device_service.get_by_name(db, tenant_id, device_in.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device with this name already exists"
        )
    
    device = await device_service.create_device(db, tenant_id, device_in)
    return DeviceResponse.model_validate(device)


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get device by ID
    """
    device = await device_service.get_by_id(db, device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Check permission
    if current_user.authority == SYS_ADMIN:
        pass
    elif current_user.authority == TENANT_ADMIN:
        if str(device.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    else:
        if str(device.customer_id) != current_user.customer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return DeviceResponse.model_validate(device)


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: UUID,
    device_in: DeviceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Update device
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    device = await device_service.get_by_id(db, device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(device.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    device = await device_service.update_device(db, device_id, device_in)
    return DeviceResponse.model_validate(device)


@router.delete("/{device_id}")
async def delete_device(
    device_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete device
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    device = await device_service.get_by_id(db, device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(device.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    await device_service.delete(db, device_id)
    return {"message": "Device deleted successfully"}


@router.get("", response_model=PageData[DeviceResponse])
async def get_devices(
    page: int = Query(default=0, ge=0),
    page_size: int = Query(default=20, ge=1, le=100),
    text_search: Optional[str] = None,
    device_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get paginated list of devices
    """
    if current_user.authority == SYS_ADMIN:
        tenant_id = get_tenant_id(current_user) if current_user.tenant_id else None
        if tenant_id:
            devices, total = await device_service.get_devices_by_tenant(
                db, tenant_id, page, page_size, text_search, device_type
            )
        else:
            devices = await device_service.get_all(db, page * page_size, page_size)
            total = await device_service.count(db)
    elif current_user.authority == TENANT_ADMIN:
        tenant_id = get_tenant_id(current_user)
        devices, total = await device_service.get_devices_by_tenant(
            db, tenant_id, page, page_size, text_search, device_type
        )
    else:
        # Customer user - get devices assigned to customer
        if current_user.customer_id:
            devices, total = await device_service.get_devices_by_customer(
                db, UUID(current_user.customer_id), page, page_size
            )
        else:
            devices, total = [], 0
    
    total_pages = (total + page_size - 1) // page_size
    
    return PageData(
        data=[DeviceResponse.model_validate(d) for d in devices],
        total_pages=total_pages,
        total_elements=total,
        has_next=page < total_pages - 1
    )


@router.get("/{device_id}/credentials", response_model=DeviceCredentialsResponse)
async def get_device_credentials(
    device_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get device credentials
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    device = await device_service.get_by_id(db, device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(device.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    credentials = await device_service.get_device_credentials(db, device_id)
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device credentials not found"
        )
    
    return DeviceCredentialsResponse.model_validate(credentials)


@router.post("/{device_id}/credentials", response_model=DeviceCredentialsResponse)
async def update_device_credentials(
    device_id: UUID,
    credentials_in: DeviceCredentialsCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Update device credentials
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    device = await device_service.get_by_id(db, device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(device.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    credentials = await device_service.update_credentials(db, device_id, credentials_in)
    return DeviceCredentialsResponse.model_validate(credentials)


@router.post("/{device_id}/customer/{customer_id}", response_model=DeviceResponse)
async def assign_device_to_customer(
    device_id: UUID,
    customer_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Assign device to customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    device = await device_service.assign_to_customer(db, device_id, customer_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    return DeviceResponse.model_validate(device)


@router.delete("/{device_id}/customer", response_model=DeviceResponse)
async def unassign_device_from_customer(
    device_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Unassign device from customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    device = await device_service.unassign_from_customer(db, device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    return DeviceResponse.model_validate(device)
