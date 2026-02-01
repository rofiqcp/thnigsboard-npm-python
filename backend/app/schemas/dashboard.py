"""
Dashboard Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import Field
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin


# Dashboard Widget
class DashboardWidgetBase(BaseSchema):
    """Base dashboard widget schema"""
    type_full_fqn: str = Field(..., max_length=255)
    title: str = Field(..., min_length=1, max_length=255)
    row: int = Field(default=0, ge=0)
    col: int = Field(default=0, ge=0)
    size_x: int = Field(default=6, ge=1)
    size_y: int = Field(default=4, ge=1)


class DashboardWidgetCreate(DashboardWidgetBase):
    """Dashboard widget creation schema"""
    config: Optional[Dict[str, Any]] = None


class DashboardWidgetUpdate(BaseSchema):
    """Dashboard widget update schema"""
    type_full_fqn: Optional[str] = Field(None, max_length=255)
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    row: Optional[int] = Field(None, ge=0)
    col: Optional[int] = Field(None, ge=0)
    size_x: Optional[int] = Field(None, ge=1)
    size_y: Optional[int] = Field(None, ge=1)
    config: Optional[Dict[str, Any]] = None


class DashboardWidgetResponse(DashboardWidgetBase, TimestampMixin):
    """Dashboard widget response schema"""
    id: UUID
    dashboard_id: UUID
    config: Optional[Dict[str, Any]] = None


# Dashboard
class DashboardBase(BaseSchema):
    """Base dashboard schema"""
    title: str = Field(..., min_length=1, max_length=255)
    name: str = Field(..., min_length=1, max_length=255)


class DashboardCreate(DashboardBase):
    """Dashboard creation schema"""
    image: Optional[str] = None
    configuration: Optional[Dict[str, Any]] = None
    mobile_hide: bool = False
    mobile_order: Optional[int] = None
    additional_info: Optional[Dict[str, Any]] = None
    widgets: Optional[List[DashboardWidgetCreate]] = None


class DashboardUpdate(BaseSchema):
    """Dashboard update schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    image: Optional[str] = None
    configuration: Optional[Dict[str, Any]] = None
    mobile_hide: Optional[bool] = None
    mobile_order: Optional[int] = None
    additional_info: Optional[Dict[str, Any]] = None


class DashboardResponse(DashboardBase, TimestampMixin):
    """Dashboard response schema"""
    id: UUID
    tenant_id: UUID
    image: Optional[str] = None
    configuration: Optional[Dict[str, Any]] = None
    assigned_customers: Optional[List[UUID]] = None
    mobile_hide: bool = False
    mobile_order: Optional[int] = None
    additional_info: Optional[Dict[str, Any]] = None


class DashboardInfo(DashboardResponse):
    """Dashboard info with widgets"""
    widgets: Optional[List[DashboardWidgetResponse]] = None


class DashboardAssignment(BaseSchema):
    """Dashboard assignment to customer schema"""
    dashboard_id: UUID
    customer_id: UUID


# Widget Type
class WidgetTypeBase(BaseSchema):
    """Base widget type schema"""
    bundle_alias: str = Field(..., max_length=255)
    alias: str = Field(..., max_length=255)
    name: str = Field(..., min_length=1, max_length=255)


class WidgetTypeCreate(WidgetTypeBase):
    """Widget type creation schema"""
    description: Optional[str] = None
    image: Optional[str] = None
    descriptor: Optional[Dict[str, Any]] = None


class WidgetTypeResponse(WidgetTypeBase, TimestampMixin):
    """Widget type response schema"""
    id: UUID
    tenant_id: Optional[UUID] = None
    description: Optional[str] = None
    image: Optional[str] = None
    descriptor: Optional[Dict[str, Any]] = None


# Widget Bundle
class WidgetBundleBase(BaseSchema):
    """Base widget bundle schema"""
    alias: str = Field(..., max_length=255)
    title: str = Field(..., min_length=1, max_length=255)


class WidgetBundleCreate(WidgetBundleBase):
    """Widget bundle creation schema"""
    description: Optional[str] = None
    image: Optional[str] = None
    order: int = 0


class WidgetBundleResponse(WidgetBundleBase, TimestampMixin):
    """Widget bundle response schema"""
    id: UUID
    tenant_id: Optional[UUID] = None
    description: Optional[str] = None
    image: Optional[str] = None
    order: int = 0
