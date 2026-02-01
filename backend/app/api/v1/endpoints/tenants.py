"""
Tenant API Endpoints
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload, SYS_ADMIN
from app.schemas.tenant import TenantCreate, TenantUpdate, TenantResponse
from app.schemas.base import PageData
from app.services.tenant_service import tenant_service

router = APIRouter()


def require_sys_admin(current_user: TokenPayload = Depends(get_current_user)) -> TokenPayload:
    """Require SYS_ADMIN authority"""
    if current_user.authority != SYS_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only system administrators can access this resource"
        )
    return current_user


@router.post("", response_model=TenantResponse)
async def create_tenant(
    tenant_in: TenantCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(require_sys_admin)
):
    """
    Create a new tenant (SYS_ADMIN only)
    """
    # Check if tenant with same title exists
    existing = await tenant_service.get_by_title(db, tenant_in.title)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant with this title already exists"
        )
    
    tenant = await tenant_service.create_tenant(db, tenant_in)
    return TenantResponse.model_validate(tenant)


@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get tenant by ID
    """
    # Check permission
    if current_user.authority != SYS_ADMIN:
        if str(tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    tenant = await tenant_service.get_by_id(db, tenant_id)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    return TenantResponse.model_validate(tenant)


@router.put("/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    tenant_id: UUID,
    tenant_in: TenantUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(require_sys_admin)
):
    """
    Update tenant (SYS_ADMIN only)
    """
    tenant = await tenant_service.update_tenant(db, tenant_id, tenant_in)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    return TenantResponse.model_validate(tenant)


@router.delete("/{tenant_id}")
async def delete_tenant(
    tenant_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(require_sys_admin)
):
    """
    Delete tenant (SYS_ADMIN only)
    """
    deleted = await tenant_service.delete(db, tenant_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    return {"message": "Tenant deleted successfully"}


@router.get("", response_model=PageData[TenantResponse])
async def get_tenants(
    page: int = Query(default=0, ge=0),
    page_size: int = Query(default=20, ge=1, le=100),
    text_search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(require_sys_admin)
):
    """
    Get paginated list of tenants (SYS_ADMIN only)
    """
    tenants, total = await tenant_service.get_tenants_page(
        db, page, page_size, text_search
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PageData(
        data=[TenantResponse.model_validate(t) for t in tenants],
        total_pages=total_pages,
        total_elements=total,
        has_next=page < total_pages - 1
    )
