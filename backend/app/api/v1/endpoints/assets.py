"""
Asset API Endpoints
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload, SYS_ADMIN, TENANT_ADMIN
from app.schemas.asset import AssetCreate, AssetUpdate, AssetResponse
from app.schemas.base import PageData
from app.services.asset_service import asset_service

router = APIRouter()


def get_tenant_id(current_user: TokenPayload) -> UUID:
    """Get tenant ID from current user"""
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )
    return UUID(current_user.tenant_id)


@router.post("", response_model=AssetResponse)
async def create_asset(
    asset_in: AssetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Create a new asset
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    tenant_id = get_tenant_id(current_user)
    
    # Check if asset with same name exists
    existing = await asset_service.get_by_name(db, tenant_id, asset_in.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Asset with this name already exists"
        )
    
    asset = await asset_service.create_asset(db, tenant_id, asset_in)
    return AssetResponse.model_validate(asset)


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get asset by ID
    """
    asset = await asset_service.get_by_id(db, asset_id)
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    # Check permission
    if current_user.authority == SYS_ADMIN:
        pass
    elif current_user.authority == TENANT_ADMIN:
        if str(asset.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    else:
        if str(asset.customer_id) != current_user.customer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return AssetResponse.model_validate(asset)


@router.put("/{asset_id}", response_model=AssetResponse)
async def update_asset(
    asset_id: UUID,
    asset_in: AssetUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Update asset
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    asset = await asset_service.get_by_id(db, asset_id)
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(asset.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    asset = await asset_service.update_asset(db, asset_id, asset_in)
    return AssetResponse.model_validate(asset)


@router.delete("/{asset_id}")
async def delete_asset(
    asset_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete asset
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    asset = await asset_service.get_by_id(db, asset_id)
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(asset.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    await asset_service.delete(db, asset_id)
    return {"message": "Asset deleted successfully"}


@router.get("", response_model=PageData[AssetResponse])
async def get_assets(
    page: int = Query(default=0, ge=0),
    page_size: int = Query(default=20, ge=1, le=100),
    text_search: Optional[str] = None,
    asset_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get paginated list of assets
    """
    if current_user.authority in [SYS_ADMIN, TENANT_ADMIN]:
        tenant_id = get_tenant_id(current_user)
        assets, total = await asset_service.get_assets_by_tenant(
            db, tenant_id, page, page_size, text_search, asset_type
        )
    else:
        # Customer user - get assets assigned to customer
        if current_user.customer_id:
            assets, total = await asset_service.get_assets_by_customer(
                db, UUID(current_user.customer_id), page, page_size
            )
        else:
            assets, total = [], 0
    
    total_pages = (total + page_size - 1) // page_size
    
    return PageData(
        data=[AssetResponse.model_validate(a) for a in assets],
        total_pages=total_pages,
        total_elements=total,
        has_next=page < total_pages - 1
    )


@router.post("/{asset_id}/customer/{customer_id}", response_model=AssetResponse)
async def assign_asset_to_customer(
    asset_id: UUID,
    customer_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Assign asset to customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    asset = await asset_service.assign_to_customer(db, asset_id, customer_id)
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    return AssetResponse.model_validate(asset)


@router.delete("/{asset_id}/customer", response_model=AssetResponse)
async def unassign_asset_from_customer(
    asset_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Unassign asset from customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    asset = await asset_service.unassign_from_customer(db, asset_id)
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    return AssetResponse.model_validate(asset)
