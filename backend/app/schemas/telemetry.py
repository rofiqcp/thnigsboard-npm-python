"""
Telemetry and Attribute Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any, List, Union
from pydantic import Field
from uuid import UUID

from app.schemas.base import BaseSchema


# Telemetry (Time Series)
class TelemetryValue(BaseSchema):
    """Single telemetry value"""
    ts: datetime
    value: Any


class TelemetryKeyData(BaseSchema):
    """Telemetry data for a single key"""
    key: str
    values: List[TelemetryValue]


class TelemetryData(BaseSchema):
    """Telemetry data for multiple keys"""
    entity_id: UUID
    entity_type: str
    data: Dict[str, List[TelemetryValue]]


class TelemetryRequest(BaseSchema):
    """Telemetry request schema - for posting telemetry"""
    ts: Optional[int] = None  # Timestamp in milliseconds, if not provided uses server time
    values: Dict[str, Any]  # Key-value pairs


class TelemetryBatchRequest(BaseSchema):
    """Batch telemetry request schema"""
    data: List[TelemetryRequest]


class TelemetryResponse(BaseSchema):
    """Telemetry response schema"""
    entity_id: UUID
    entity_type: str
    latest: Optional[Dict[str, Any]] = None  # Latest values
    timeseries: Optional[Dict[str, List[TelemetryValue]]] = None  # Historical data


class TelemetryQuery(BaseSchema):
    """Telemetry query schema"""
    keys: List[str]
    start_ts: Optional[datetime] = None
    end_ts: Optional[datetime] = None
    interval: Optional[int] = None  # Aggregation interval in milliseconds
    limit: int = Field(default=100, ge=1, le=10000)
    agg: Optional[str] = None  # Aggregation type: NONE, MIN, MAX, AVG, SUM, COUNT
    order_by: str = Field(default="DESC", pattern="^(ASC|DESC)$")


class TelemetryDelete(BaseSchema):
    """Telemetry delete schema"""
    keys: List[str]
    start_ts: Optional[datetime] = None
    end_ts: Optional[datetime] = None
    delete_all_data_for_keys: bool = False


# Attributes
class AttributeValue(BaseSchema):
    """Single attribute value"""
    key: str
    value: Any
    last_update_ts: Optional[datetime] = None


class AttributeData(BaseSchema):
    """Attribute data for multiple keys"""
    entity_id: UUID
    entity_type: str
    scope: str  # SERVER_SCOPE, CLIENT_SCOPE, SHARED_SCOPE
    attributes: List[AttributeValue]


class AttributeRequest(BaseSchema):
    """Attribute request schema - for posting attributes"""
    scope: str = Field(default="SERVER_SCOPE", pattern="^(SERVER_SCOPE|CLIENT_SCOPE|SHARED_SCOPE)$")
    attributes: Dict[str, Any]  # Key-value pairs


class AttributeResponse(BaseSchema):
    """Attribute response schema"""
    entity_id: UUID
    entity_type: str
    client_attributes: Optional[List[AttributeValue]] = None
    shared_attributes: Optional[List[AttributeValue]] = None
    server_attributes: Optional[List[AttributeValue]] = None


class AttributeQuery(BaseSchema):
    """Attribute query schema"""
    keys: Optional[List[str]] = None  # If not provided, returns all
    scope: Optional[str] = None  # If not provided, returns all scopes


class AttributeDelete(BaseSchema):
    """Attribute delete schema"""
    scope: str = Field(..., pattern="^(SERVER_SCOPE|CLIENT_SCOPE|SHARED_SCOPE)$")
    keys: List[str]


# Combined key-value entry
class KvEntry(BaseSchema):
    """Key-value entry"""
    key: str
    value: Any
    ts: Optional[datetime] = None


# Latest telemetry
class LatestTelemetry(BaseSchema):
    """Latest telemetry for an entity"""
    entity_id: UUID
    entity_type: str
    values: Dict[str, KvEntry]  # key -> latest KvEntry
