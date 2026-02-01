"""
User API Endpoints
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload, SYS_ADMIN, TENANT_ADMIN
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.base import PageData
from app.services.user_service import user_service

router = APIRouter()


@router.post("", response_model=UserResponse)
async def create_user(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Create a new user
    """
    # Check permission
    if current_user.authority == SYS_ADMIN:
        pass  # Can create any user
    elif current_user.authority == TENANT_ADMIN:
        # Can only create users for their tenant
        if user_in.tenant_id and str(user_in.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot create user for another tenant"
            )
        user_in.tenant_id = UUID(current_user.tenant_id)
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    # Check if email exists
    existing = await user_service.get_by_email(db, user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    user = await user_service.create_user(db, user_in)
    return UserResponse.model_validate(user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get user by ID
    """
    user = await user_service.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check permission
    if current_user.authority == SYS_ADMIN:
        pass
    elif current_user.authority == TENANT_ADMIN:
        if str(user.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    else:
        if str(user_id) != current_user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return UserResponse.model_validate(user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    user_in: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Update user
    """
    user = await user_service.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check permission
    if current_user.authority == SYS_ADMIN:
        pass
    elif current_user.authority == TENANT_ADMIN:
        if str(user.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    else:
        if str(user_id) != current_user.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    user = await user_service.update_user(db, user_id, user_in)
    return UserResponse.model_validate(user)


@router.delete("/{user_id}")
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete user
    """
    user = await user_service.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check permission
    if current_user.authority == SYS_ADMIN:
        pass
    elif current_user.authority == TENANT_ADMIN:
        if str(user.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    await user_service.delete(db, user_id)
    return {"message": "User deleted successfully"}


@router.get("", response_model=PageData[UserResponse])
async def get_users(
    page: int = Query(default=0, ge=0),
    page_size: int = Query(default=20, ge=1, le=100),
    text_search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get paginated list of users
    """
    if current_user.authority == SYS_ADMIN:
        # Get all users
        users = await user_service.get_all(db, page * page_size, page_size)
        total = await user_service.count(db)
    elif current_user.authority == TENANT_ADMIN:
        users, total = await user_service.get_users_by_tenant(
            db, UUID(current_user.tenant_id), page, page_size, text_search
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PageData(
        data=[UserResponse.model_validate(u) for u in users],
        total_pages=total_pages,
        total_elements=total,
        has_next=page < total_pages - 1
    )
