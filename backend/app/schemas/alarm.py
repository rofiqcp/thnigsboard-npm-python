"""
Alarm Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import Field
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin, EntityId
from app.models.alarm import AlarmSeverity, AlarmStatus


class AlarmBase(BaseSchema):
    """Base alarm schema"""
    type: str = Field(..., min_length=1, max_length=255)
    severity: AlarmSeverity = AlarmSeverity.WARNING


class AlarmCreate(AlarmBase):
    """Alarm creation schema"""
    originator_id: UUID
    originator_type: str
    details: Optional[Dict[str, Any]] = None
    propagate: bool = False
    propagate_to_owner: bool = False
    propagate_to_tenant: bool = False
    propagate_relation_types: Optional[List[str]] = None


class AlarmUpdate(BaseSchema):
    """Alarm update schema"""
    severity: Optional[AlarmSeverity] = None
    details: Optional[Dict[str, Any]] = None
    propagate: Optional[bool] = None
    propagate_to_owner: Optional[bool] = None
    propagate_to_tenant: Optional[bool] = None
    propagate_relation_types: Optional[List[str]] = None


class AlarmResponse(AlarmBase, TimestampMixin):
    """Alarm response schema"""
    id: UUID
    tenant_id: UUID
    customer_id: Optional[UUID] = None
    originator_id: UUID
    originator_type: str
    status: AlarmStatus
    start_ts: datetime
    end_ts: Optional[datetime] = None
    ack_ts: Optional[datetime] = None
    clear_ts: Optional[datetime] = None
    details: Optional[Dict[str, Any]] = None
    propagate: bool = False
    propagate_to_owner: bool = False
    propagate_to_tenant: bool = False
    propagate_relation_types: Optional[List[str]] = None
    assignee_id: Optional[UUID] = None


class AlarmInfo(AlarmResponse):
    """Alarm info with originator details"""
    originator_name: Optional[str] = None
    originator_label: Optional[str] = None


class AlarmAcknowledge(BaseSchema):
    """Alarm acknowledgment schema"""
    alarm_id: UUID


class AlarmClear(BaseSchema):
    """Alarm clear schema"""
    alarm_id: UUID


class AlarmQuery(BaseSchema):
    """Alarm query schema"""
    page: int = Field(default=0, ge=0)
    page_size: int = Field(default=20, ge=1, le=100)
    text_search: Optional[str] = None
    status_list: Optional[List[AlarmStatus]] = None
    severity_list: Optional[List[AlarmSeverity]] = None
    type_list: Optional[List[str]] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    fetch_originator: bool = False
