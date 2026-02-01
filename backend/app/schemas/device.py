"""
Device Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import Field
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin
from app.models.device import DeviceTransportType, CredentialsType


class DeviceBase(BaseSchema):
    """Base device schema"""
    name: str = Field(..., min_length=1, max_length=255)
    label: Optional[str] = Field(None, max_length=255)
    type: str = Field(default="default", max_length=100)


class DeviceCreate(DeviceBase):
    """Device creation schema"""
    device_profile_id: Optional[UUID] = None
    is_gateway: bool = False
    additional_info: Optional[Dict[str, Any]] = None
    # Optional credentials
    credentials_type: CredentialsType = CredentialsType.ACCESS_TOKEN
    credentials_id: Optional[str] = None  # If not provided, will be auto-generated


class DeviceUpdate(BaseSchema):
    """Device update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    label: Optional[str] = Field(None, max_length=255)
    type: Optional[str] = Field(None, max_length=100)
    device_profile_id: Optional[UUID] = None
    is_gateway: Optional[bool] = None
    is_active: Optional[bool] = None
    additional_info: Optional[Dict[str, Any]] = None


class DeviceResponse(DeviceBase, TimestampMixin):
    """Device response schema"""
    id: UUID
    tenant_id: UUID
    customer_id: Optional[UUID] = None
    device_profile_id: Optional[UUID] = None
    is_gateway: bool = False
    is_active: bool = True
    additional_info: Optional[Dict[str, Any]] = None


class DeviceInfo(DeviceResponse):
    """Device info with additional data"""
    customer_title: Optional[str] = None
    customer_is_public: Optional[bool] = None
    device_profile_name: Optional[str] = None


# Device Credentials
class DeviceCredentialsBase(BaseSchema):
    """Base device credentials schema"""
    credentials_type: CredentialsType = CredentialsType.ACCESS_TOKEN
    credentials_id: str = Field(..., min_length=1, max_length=255)
    credentials_value: Optional[str] = None


class DeviceCredentialsCreate(DeviceCredentialsBase):
    """Device credentials creation schema"""
    pass


class DeviceCredentialsUpdate(BaseSchema):
    """Device credentials update schema"""
    credentials_type: Optional[CredentialsType] = None
    credentials_id: Optional[str] = Field(None, min_length=1, max_length=255)
    credentials_value: Optional[str] = None


class DeviceCredentialsResponse(DeviceCredentialsBase, TimestampMixin):
    """Device credentials response schema"""
    id: UUID
    device_id: UUID


# Device Profile
class DeviceProfileBase(BaseSchema):
    """Base device profile schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    type: str = Field(default="DEFAULT", max_length=50)
    transport_type: DeviceTransportType = DeviceTransportType.DEFAULT


class DeviceProfileCreate(DeviceProfileBase):
    """Device profile creation schema"""
    image: Optional[str] = None
    profile_data: Optional[Dict[str, Any]] = None
    provision_device_key: Optional[str] = None
    default_rule_chain_id: Optional[UUID] = None
    default_dashboard_id: Optional[UUID] = None
    is_default: bool = False


class DeviceProfileUpdate(BaseSchema):
    """Device profile update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    type: Optional[str] = Field(None, max_length=50)
    transport_type: Optional[DeviceTransportType] = None
    image: Optional[str] = None
    profile_data: Optional[Dict[str, Any]] = None
    provision_device_key: Optional[str] = None
    default_rule_chain_id: Optional[UUID] = None
    default_dashboard_id: Optional[UUID] = None
    is_default: Optional[bool] = None


class DeviceProfileResponse(DeviceProfileBase, TimestampMixin):
    """Device profile response schema"""
    id: UUID
    tenant_id: UUID
    image: Optional[str] = None
    profile_data: Optional[Dict[str, Any]] = None
    provision_device_key: Optional[str] = None
    default_rule_chain_id: Optional[UUID] = None
    default_dashboard_id: Optional[UUID] = None
    is_default: bool = False


# Device assignment
class DeviceAssignment(BaseSchema):
    """Device assignment to customer schema"""
    device_id: UUID
    customer_id: UUID
