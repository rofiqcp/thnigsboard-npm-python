"""
Pydantic Schemas Module
"""

from app.schemas.base import BaseSchema, PageLink, PageData, EntityId
from app.schemas.tenant import TenantCreate, TenantUpdate, TenantResponse
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserLogin
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from app.schemas.device import (
    DeviceCreate, DeviceUpdate, DeviceResponse,
    DeviceCredentialsCreate, DeviceCredentialsResponse,
    DeviceProfileCreate, DeviceProfileResponse
)
from app.schemas.asset import AssetCreate, AssetUpdate, AssetResponse, AssetProfileCreate, AssetProfileResponse
from app.schemas.alarm import AlarmCreate, AlarmUpdate, AlarmResponse
from app.schemas.telemetry import (
    TelemetryData, TelemetryRequest, TelemetryResponse,
    AttributeData, AttributeRequest, AttributeResponse
)
from app.schemas.dashboard import DashboardCreate, DashboardUpdate, DashboardResponse
from app.schemas.rule_chain import RuleChainCreate, RuleChainUpdate, RuleChainResponse, RuleNodeCreate, RuleNodeResponse
from app.schemas.auth import Token, TokenData, LoginRequest, RefreshRequest

__all__ = [
    "BaseSchema", "PageLink", "PageData", "EntityId",
    "TenantCreate", "TenantUpdate", "TenantResponse",
    "UserCreate", "UserUpdate", "UserResponse", "UserLogin",
    "CustomerCreate", "CustomerUpdate", "CustomerResponse",
    "DeviceCreate", "DeviceUpdate", "DeviceResponse",
    "DeviceCredentialsCreate", "DeviceCredentialsResponse",
    "DeviceProfileCreate", "DeviceProfileResponse",
    "AssetCreate", "AssetUpdate", "AssetResponse",
    "AssetProfileCreate", "AssetProfileResponse",
    "AlarmCreate", "AlarmUpdate", "AlarmResponse",
    "TelemetryData", "TelemetryRequest", "TelemetryResponse",
    "AttributeData", "AttributeRequest", "AttributeResponse",
    "DashboardCreate", "DashboardUpdate", "DashboardResponse",
    "RuleChainCreate", "RuleChainUpdate", "RuleChainResponse",
    "RuleNodeCreate", "RuleNodeResponse",
    "Token", "TokenData", "LoginRequest", "RefreshRequest"
]
