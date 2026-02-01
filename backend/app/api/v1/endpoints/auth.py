"""
Authentication API Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload
from app.schemas.auth import (
    LoginRequest, RefreshRequest, Token, AuthResponse,
    ChangePasswordRequest
)
from app.services.auth_service import auth_service

router = APIRouter()


@router.post("/login", response_model=AuthResponse)
async def login(
    login_request: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Login and get access token
    """
    result = await auth_service.authenticate(
        db, login_request.email, login_request.password
    )
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return result


@router.post("/token", response_model=Token)
async def refresh_token(
    request: RefreshRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token
    """
    token = await auth_service.refresh_token(db, request.refresh_token)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token


@router.post("/changePassword")
async def change_password(
    request: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Change password for current user
    """
    from uuid import UUID
    success = await auth_service.change_password(
        db,
        UUID(current_user.user_id),
        request.current_password,
        request.new_password
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    return {"message": "Password changed successfully"}


@router.get("/user")
async def get_current_user_info(
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get current user information
    """
    from uuid import UUID
    from app.services.user_service import user_service
    from app.schemas.user import UserResponse
    
    user = await user_service.get_by_id(db, UUID(current_user.user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return UserResponse.model_validate(user)


@router.post("/logout")
async def logout(
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Logout (invalidate token - client should discard tokens)
    """
    # In a stateless JWT setup, we just return success
    # In production, you might want to blacklist the token
    return {"message": "Successfully logged out"}
