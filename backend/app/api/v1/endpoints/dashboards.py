"""
Dashboard API Endpoints
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload, SYS_ADMIN, TENANT_ADMIN
from app.schemas.dashboard import DashboardCreate, DashboardUpdate, DashboardResponse, DashboardInfo
from app.schemas.base import PageData
from app.services.dashboard_service import dashboard_service

router = APIRouter()


def get_tenant_id(current_user: TokenPayload) -> UUID:
    """Get tenant ID from current user"""
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )
    return UUID(current_user.tenant_id)


@router.post("", response_model=DashboardResponse)
async def create_dashboard(
    dashboard_in: DashboardCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Create a new dashboard
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    tenant_id = get_tenant_id(current_user)
    dashboard = await dashboard_service.create_dashboard(db, tenant_id, dashboard_in)
    return DashboardResponse.model_validate(dashboard)


@router.get("/{dashboard_id}", response_model=DashboardInfo)
async def get_dashboard(
    dashboard_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get dashboard by ID with widgets
    """
    dashboard = await dashboard_service.get_with_widgets(db, dashboard_id)
    if not dashboard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dashboard not found"
        )
    
    # Check permission
    if current_user.authority == SYS_ADMIN:
        pass
    elif current_user.authority == TENANT_ADMIN:
        if str(dashboard.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    else:
        # Customer user - check if dashboard is assigned
        if dashboard.assigned_customers:
            if current_user.customer_id not in [str(c) for c in dashboard.assigned_customers]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied"
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return DashboardInfo.model_validate(dashboard)


@router.put("/{dashboard_id}", response_model=DashboardResponse)
async def update_dashboard(
    dashboard_id: UUID,
    dashboard_in: DashboardUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Update dashboard
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    dashboard = await dashboard_service.get_by_id(db, dashboard_id)
    if not dashboard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dashboard not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(dashboard.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    dashboard = await dashboard_service.update_dashboard(db, dashboard_id, dashboard_in)
    return DashboardResponse.model_validate(dashboard)


@router.delete("/{dashboard_id}")
async def delete_dashboard(
    dashboard_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete dashboard
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    dashboard = await dashboard_service.get_by_id(db, dashboard_id)
    if not dashboard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dashboard not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(dashboard.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    await dashboard_service.delete(db, dashboard_id)
    return {"message": "Dashboard deleted successfully"}


@router.get("", response_model=PageData[DashboardResponse])
async def get_dashboards(
    page: int = Query(default=0, ge=0),
    page_size: int = Query(default=20, ge=1, le=100),
    text_search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get paginated list of dashboards
    """
    tenant_id = get_tenant_id(current_user)
    dashboards, total = await dashboard_service.get_dashboards_by_tenant(
        db, tenant_id, page, page_size, text_search
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PageData(
        data=[DashboardResponse.model_validate(d) for d in dashboards],
        total_pages=total_pages,
        total_elements=total,
        has_next=page < total_pages - 1
    )


@router.post("/{dashboard_id}/customer/{customer_id}", response_model=DashboardResponse)
async def assign_dashboard_to_customer(
    dashboard_id: UUID,
    customer_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Assign dashboard to customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    dashboard = await dashboard_service.assign_to_customer(db, dashboard_id, customer_id)
    if not dashboard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dashboard not found"
        )
    
    return DashboardResponse.model_validate(dashboard)


@router.delete("/{dashboard_id}/customer/{customer_id}", response_model=DashboardResponse)
async def unassign_dashboard_from_customer(
    dashboard_id: UUID,
    customer_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Unassign dashboard from customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    dashboard = await dashboard_service.unassign_from_customer(db, dashboard_id, customer_id)
    if not dashboard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dashboard not found"
        )
    
    return DashboardResponse.model_validate(dashboard)
