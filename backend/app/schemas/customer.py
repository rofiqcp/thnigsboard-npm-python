"""
Customer Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import Field, EmailStr
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin


class CustomerBase(BaseSchema):
    """Base customer schema"""
    title: str = Field(..., min_length=1, max_length=255)
    name: str = Field(..., min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    country: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=500)
    zip: Optional[str] = Field(None, max_length=20)


class CustomerCreate(CustomerBase):
    """Customer creation schema"""
    is_public: bool = False
    additional_info: Optional[Dict[str, Any]] = None


class CustomerUpdate(BaseSchema):
    """Customer update schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    country: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=500)
    zip: Optional[str] = Field(None, max_length=20)
    is_public: Optional[bool] = None
    additional_info: Optional[Dict[str, Any]] = None


class CustomerResponse(CustomerBase, TimestampMixin):
    """Customer response schema"""
    id: UUID
    tenant_id: UUID
    is_public: bool = False
    additional_info: Optional[Dict[str, Any]] = None
