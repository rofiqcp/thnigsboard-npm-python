"""
Alarm API Endpoints
"""

from typing import Optional, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload, SYS_ADMIN, TENANT_ADMIN
from app.schemas.alarm import AlarmCreate, AlarmUpdate, AlarmResponse, AlarmQuery
from app.schemas.base import PageData
from app.models.alarm import AlarmSeverity, AlarmStatus
from app.services.alarm_service import alarm_service

router = APIRouter()


def get_tenant_id(current_user: TokenPayload) -> UUID:
    """Get tenant ID from current user"""
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )
    return UUID(current_user.tenant_id)


@router.post("", response_model=AlarmResponse)
async def create_alarm(
    alarm_in: AlarmCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Create a new alarm
    """
    tenant_id = get_tenant_id(current_user)
    customer_id = UUID(current_user.customer_id) if current_user.customer_id else None
    
    alarm = await alarm_service.create_alarm(db, tenant_id, alarm_in, customer_id)
    return AlarmResponse.model_validate(alarm)


@router.get("/{alarm_id}", response_model=AlarmResponse)
async def get_alarm(
    alarm_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get alarm by ID
    """
    alarm = await alarm_service.get_by_id(db, alarm_id)
    if not alarm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alarm not found"
        )
    
    # Check permission
    if current_user.authority != SYS_ADMIN:
        if str(alarm.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return AlarmResponse.model_validate(alarm)


@router.put("/{alarm_id}", response_model=AlarmResponse)
async def update_alarm(
    alarm_id: UUID,
    alarm_in: AlarmUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Update alarm
    """
    alarm = await alarm_service.get_by_id(db, alarm_id)
    if not alarm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alarm not found"
        )
    
    # Check permission
    if current_user.authority != SYS_ADMIN:
        if str(alarm.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    alarm = await alarm_service.update_alarm(db, alarm_id, alarm_in)
    return AlarmResponse.model_validate(alarm)


@router.delete("/{alarm_id}")
async def delete_alarm(
    alarm_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete alarm
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    alarm = await alarm_service.get_by_id(db, alarm_id)
    if not alarm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alarm not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(alarm.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    await alarm_service.delete(db, alarm_id)
    return {"message": "Alarm deleted successfully"}


@router.post("/{alarm_id}/ack", response_model=AlarmResponse)
async def acknowledge_alarm(
    alarm_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Acknowledge alarm
    """
    alarm = await alarm_service.get_by_id(db, alarm_id)
    if not alarm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alarm not found"
        )
    
    # Check permission
    if current_user.authority != SYS_ADMIN:
        if str(alarm.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    user_id = UUID(current_user.user_id)
    alarm = await alarm_service.acknowledge_alarm(db, alarm_id, user_id)
    return AlarmResponse.model_validate(alarm)


@router.post("/{alarm_id}/clear", response_model=AlarmResponse)
async def clear_alarm(
    alarm_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Clear alarm
    """
    alarm = await alarm_service.get_by_id(db, alarm_id)
    if not alarm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alarm not found"
        )
    
    # Check permission
    if current_user.authority != SYS_ADMIN:
        if str(alarm.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    alarm = await alarm_service.clear_alarm(db, alarm_id)
    return AlarmResponse.model_validate(alarm)


@router.get("", response_model=PageData[AlarmResponse])
async def get_alarms(
    page: int = Query(default=0, ge=0),
    page_size: int = Query(default=20, ge=1, le=100),
    text_search: Optional[str] = None,
    status_list: Optional[List[AlarmStatus]] = Query(default=None),
    severity_list: Optional[List[AlarmSeverity]] = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get paginated list of alarms
    """
    tenant_id = get_tenant_id(current_user)
    
    query = AlarmQuery(
        page=page,
        page_size=page_size,
        text_search=text_search,
        status_list=status_list,
        severity_list=severity_list
    )
    
    alarms, total = await alarm_service.get_alarms_by_tenant(db, tenant_id, query)
    
    total_pages = (total + page_size - 1) // page_size
    
    return PageData(
        data=[AlarmResponse.model_validate(a) for a in alarms],
        total_pages=total_pages,
        total_elements=total,
        has_next=page < total_pages - 1
    )


@router.get("/count/active")
async def get_active_alarm_counts(
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get count of active alarms by severity
    """
    tenant_id = get_tenant_id(current_user)
    counts = await alarm_service.get_active_alarms_count(db, tenant_id)
    return counts
