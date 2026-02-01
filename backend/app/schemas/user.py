"""
User Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import Field, EmailStr
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin
from app.models.user import Authority


class UserBase(BaseSchema):
    """Base user schema"""
    email: EmailStr
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=50)


class UserCreate(UserBase):
    """User creation schema"""
    password: str = Field(..., min_length=6)
    tenant_id: Optional[UUID] = None
    customer_id: Optional[UUID] = None
    authority: Authority = Authority.CUSTOMER_USER
    additional_info: Optional[Dict[str, Any]] = None


class UserUpdate(BaseSchema):
    """User update schema"""
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None
    additional_info: Optional[Dict[str, Any]] = None


class UserResponse(UserBase, TimestampMixin):
    """User response schema"""
    id: UUID
    tenant_id: Optional[UUID] = None
    customer_id: Optional[UUID] = None
    authority: Authority
    is_active: bool = True
    is_verified: bool = False
    additional_info: Optional[Dict[str, Any]] = None
    
    @property
    def full_name(self) -> str:
        """Get full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.email


class UserLogin(BaseSchema):
    """User login schema"""
    email: EmailStr
    password: str


class PasswordChange(BaseSchema):
    """Password change schema"""
    current_password: str
    new_password: str = Field(..., min_length=6)


class PasswordReset(BaseSchema):
    """Password reset request schema"""
    email: EmailStr


class PasswordResetConfirm(BaseSchema):
    """Password reset confirmation schema"""
    token: str
    new_password: str = Field(..., min_length=6)


class UserActivation(BaseSchema):
    """User activation schema"""
    activation_token: str
    password: str = Field(..., min_length=6)
