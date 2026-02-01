"""
Tenant Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import Field, EmailStr
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin


class TenantBase(BaseSchema):
    """Base tenant schema"""
    title: str = Field(..., min_length=1, max_length=255)
    name: str = Field(..., min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    country: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=500)
    zip: Optional[str] = Field(None, max_length=20)
    region: Optional[str] = Field(None, max_length=50)


class TenantCreate(TenantBase):
    """Tenant creation schema"""
    tenant_profile_id: Optional[UUID] = None
    additional_info: Optional[Dict[str, Any]] = None


class TenantUpdate(BaseSchema):
    """Tenant update schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    country: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=500)
    zip: Optional[str] = Field(None, max_length=20)
    region: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None
    additional_info: Optional[Dict[str, Any]] = None


class TenantResponse(TenantBase, TimestampMixin):
    """Tenant response schema"""
    id: UUID
    tenant_profile_id: Optional[UUID] = None
    is_active: bool = True
    additional_info: Optional[Dict[str, Any]] = None


class TenantProfileCreate(BaseSchema):
    """Tenant profile creation schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    is_default: bool = False
    isolated_tb_core: bool = False
    isolated_tb_rule_engine: bool = False
    profile_data: Optional[Dict[str, Any]] = None


class TenantProfileResponse(BaseSchema, TimestampMixin):
    """Tenant profile response schema"""
    id: UUID
    name: str
    description: Optional[str] = None
    is_default: bool
    isolated_tb_core: bool
    isolated_tb_rule_engine: bool
    profile_data: Optional[Dict[str, Any]] = None
