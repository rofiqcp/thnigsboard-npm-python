"""
Asset Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import Field
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin


class AssetBase(BaseSchema):
    """Base asset schema"""
    name: str = Field(..., min_length=1, max_length=255)
    label: Optional[str] = Field(None, max_length=255)
    type: str = Field(default="default", max_length=100)


class AssetCreate(AssetBase):
    """Asset creation schema"""
    asset_profile_id: Optional[UUID] = None
    additional_info: Optional[Dict[str, Any]] = None


class AssetUpdate(BaseSchema):
    """Asset update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    label: Optional[str] = Field(None, max_length=255)
    type: Optional[str] = Field(None, max_length=100)
    asset_profile_id: Optional[UUID] = None
    additional_info: Optional[Dict[str, Any]] = None


class AssetResponse(AssetBase, TimestampMixin):
    """Asset response schema"""
    id: UUID
    tenant_id: UUID
    customer_id: Optional[UUID] = None
    asset_profile_id: Optional[UUID] = None
    additional_info: Optional[Dict[str, Any]] = None


class AssetInfo(AssetResponse):
    """Asset info with additional data"""
    customer_title: Optional[str] = None
    customer_is_public: Optional[bool] = None
    asset_profile_name: Optional[str] = None


# Asset Profile
class AssetProfileBase(BaseSchema):
    """Base asset profile schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class AssetProfileCreate(AssetProfileBase):
    """Asset profile creation schema"""
    image: Optional[str] = None
    default_rule_chain_id: Optional[UUID] = None
    default_dashboard_id: Optional[UUID] = None
    is_default: bool = False
    additional_info: Optional[Dict[str, Any]] = None


class AssetProfileUpdate(BaseSchema):
    """Asset profile update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    image: Optional[str] = None
    default_rule_chain_id: Optional[UUID] = None
    default_dashboard_id: Optional[UUID] = None
    is_default: Optional[bool] = None
    additional_info: Optional[Dict[str, Any]] = None


class AssetProfileResponse(AssetProfileBase, TimestampMixin):
    """Asset profile response schema"""
    id: UUID
    tenant_id: UUID
    image: Optional[str] = None
    default_rule_chain_id: Optional[UUID] = None
    default_dashboard_id: Optional[UUID] = None
    is_default: bool = False
    additional_info: Optional[Dict[str, Any]] = None


# Asset assignment
class AssetAssignment(BaseSchema):
    """Asset assignment to customer schema"""
    asset_id: UUID
    customer_id: UUID
