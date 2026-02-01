"""
Authentication Schemas
"""

from datetime import datetime
from typing import Optional
from pydantic import Field, EmailStr
from uuid import UUID

from app.schemas.base import BaseSchema


class LoginRequest(BaseSchema):
    """Login request schema"""
    email: EmailStr
    password: str = Field(..., min_length=1)


class RefreshRequest(BaseSchema):
    """Token refresh request schema"""
    refresh_token: str


class Token(BaseSchema):
    """Token response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # Seconds until expiration


class TokenData(BaseSchema):
    """Token data schema"""
    sub: str
    user_id: str
    tenant_id: Optional[str] = None
    customer_id: Optional[str] = None
    authority: str
    exp: datetime
    iat: datetime
    jti: str


class AuthResponse(BaseSchema):
    """Authentication response with user info"""
    token: Token
    user_id: UUID
    email: str
    authority: str
    tenant_id: Optional[UUID] = None
    customer_id: Optional[UUID] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class ChangePasswordRequest(BaseSchema):
    """Change password request schema"""
    current_password: str
    new_password: str = Field(..., min_length=6)


class ResetPasswordRequest(BaseSchema):
    """Reset password request schema"""
    email: EmailStr


class ResetPasswordConfirm(BaseSchema):
    """Reset password confirmation schema"""
    reset_token: str
    new_password: str = Field(..., min_length=6)


class ActivateUserRequest(BaseSchema):
    """Activate user request schema"""
    activation_token: str
    password: str = Field(..., min_length=6)
