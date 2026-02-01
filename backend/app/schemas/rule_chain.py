"""
Rule Chain Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import Field
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin


# Rule Node
class RuleNodeBase(BaseSchema):
    """Base rule node schema"""
    type: str = Field(..., max_length=255)
    name: str = Field(..., min_length=1, max_length=255)


class RuleNodeCreate(RuleNodeBase):
    """Rule node creation schema"""
    configuration: Optional[Dict[str, Any]] = None
    debug_mode: bool = False
    singleton_mode: bool = False
    layout_x: int = 0
    layout_y: int = 0
    additional_info: Optional[Dict[str, Any]] = None


class RuleNodeUpdate(BaseSchema):
    """Rule node update schema"""
    type: Optional[str] = Field(None, max_length=255)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    configuration: Optional[Dict[str, Any]] = None
    debug_mode: Optional[bool] = None
    singleton_mode: Optional[bool] = None
    layout_x: Optional[int] = None
    layout_y: Optional[int] = None
    additional_info: Optional[Dict[str, Any]] = None


class RuleNodeResponse(RuleNodeBase, TimestampMixin):
    """Rule node response schema"""
    id: UUID
    rule_chain_id: UUID
    configuration: Optional[Dict[str, Any]] = None
    debug_mode: bool = False
    singleton_mode: bool = False
    layout_x: int = 0
    layout_y: int = 0
    additional_info: Optional[Dict[str, Any]] = None


# Rule Node Connection
class RuleNodeConnectionCreate(BaseSchema):
    """Rule node connection creation schema"""
    from_node_id: UUID
    to_node_id: UUID
    relation_type: str = Field(..., max_length=100)


class RuleNodeConnectionResponse(BaseSchema):
    """Rule node connection response schema"""
    id: UUID
    rule_chain_id: UUID
    from_node_id: UUID
    to_node_id: UUID
    relation_type: str


# Rule Chain
class RuleChainBase(BaseSchema):
    """Base rule chain schema"""
    name: str = Field(..., min_length=1, max_length=255)
    type: str = Field(default="CORE", max_length=50)


class RuleChainCreate(RuleChainBase):
    """Rule chain creation schema"""
    is_root: bool = False
    is_debug_mode: bool = False
    configuration: Optional[Dict[str, Any]] = None
    additional_info: Optional[Dict[str, Any]] = None
    # Optional: create with nodes and connections
    nodes: Optional[List[RuleNodeCreate]] = None
    connections: Optional[List[RuleNodeConnectionCreate]] = None


class RuleChainUpdate(BaseSchema):
    """Rule chain update schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    type: Optional[str] = Field(None, max_length=50)
    first_rule_node_id: Optional[UUID] = None
    is_root: Optional[bool] = None
    is_debug_mode: Optional[bool] = None
    configuration: Optional[Dict[str, Any]] = None
    additional_info: Optional[Dict[str, Any]] = None


class RuleChainResponse(RuleChainBase, TimestampMixin):
    """Rule chain response schema"""
    id: UUID
    tenant_id: UUID
    first_rule_node_id: Optional[UUID] = None
    is_root: bool = False
    is_debug_mode: bool = False
    configuration: Optional[Dict[str, Any]] = None
    additional_info: Optional[Dict[str, Any]] = None


class RuleChainMetadata(BaseSchema):
    """Rule chain metadata with nodes and connections"""
    rule_chain_id: UUID
    first_node_index: Optional[int] = None
    nodes: List[RuleNodeResponse]
    connections: List[RuleNodeConnectionResponse]


class RuleChainData(RuleChainResponse):
    """Rule chain with full data including nodes"""
    nodes: Optional[List[RuleNodeResponse]] = None
    connections: Optional[List[RuleNodeConnectionResponse]] = None


# Rule Engine Message
class RuleEngineMessage(BaseSchema):
    """Rule engine message schema"""
    id: UUID
    ts: datetime
    type: str  # Message type (POST_TELEMETRY, POST_ATTRIBUTES, etc.)
    originator_id: UUID
    originator_type: str
    customer_id: Optional[UUID] = None
    metadata: Dict[str, Any]
    data: Dict[str, Any]


class RuleEngineMessageType:
    """Rule engine message types"""
    POST_TELEMETRY_REQUEST = "POST_TELEMETRY_REQUEST"
    POST_ATTRIBUTES_REQUEST = "POST_ATTRIBUTES_REQUEST"
    GET_ATTRIBUTES_REQUEST = "GET_ATTRIBUTES_REQUEST"
    ATTRIBUTE_UPDATED = "ATTRIBUTE_UPDATED"
    ATTRIBUTE_DELETED = "ATTRIBUTE_DELETED"
    ACTIVITY_EVENT = "ACTIVITY_EVENT"
    INACTIVITY_EVENT = "INACTIVITY_EVENT"
    CONNECT_EVENT = "CONNECT_EVENT"
    DISCONNECT_EVENT = "DISCONNECT_EVENT"
    RPC_REQUEST_FROM_DEVICE = "RPC_REQUEST_FROM_DEVICE"
    RPC_REQUEST_TO_DEVICE = "RPC_REQUEST_TO_DEVICE"
    ALARM = "ALARM"
    ALARM_ACK = "ALARM_ACK"
    ALARM_CLEAR = "ALARM_CLEAR"
    ENTITY_CREATED = "ENTITY_CREATED"
    ENTITY_UPDATED = "ENTITY_UPDATED"
    ENTITY_DELETED = "ENTITY_DELETED"
    ENTITY_ASSIGNED = "ENTITY_ASSIGNED"
    ENTITY_UNASSIGNED = "ENTITY_UNASSIGNED"
    TIMESERIES_UPDATED = "TIMESERIES_UPDATED"
    TIMESERIES_DELETED = "TIMESERIES_DELETED"
