"""
Rule Chain Model - Rule engine configuration
"""

import uuid
from typing import Optional, List
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class RuleChain(Base, UUIDMixin, TimestampMixin):
    """Rule chain entity - defines data processing workflow"""
    __tablename__ = "rule_chains"
    
    # Tenant relationship
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    # Basic info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(50), default="CORE")
    
    # First rule node
    first_rule_node_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True
    )
    
    # Status
    is_root: Mapped[bool] = mapped_column(Boolean, default=False)
    is_debug_mode: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Configuration
    configuration: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Additional data
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Relationships
    rule_nodes: Mapped[List["RuleNode"]] = relationship(
        "RuleNode",
        back_populates="rule_chain",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_rule_chains_tenant_name", "tenant_id", "name"),
        Index("ix_rule_chains_tenant_root", "tenant_id", "is_root"),
    )
    
    def __repr__(self):
        return f"<RuleChain {self.name}>"


class RuleNode(Base, UUIDMixin, TimestampMixin):
    """Rule node entity - single node in rule chain"""
    __tablename__ = "rule_nodes"
    
    # Rule chain relationship
    rule_chain_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rule_chains.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Node info
    type: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Configuration
    configuration: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Debug mode
    debug_mode: Mapped[bool] = mapped_column(Boolean, default=False)
    singleton_mode: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Layout position
    layout_x: Mapped[int] = mapped_column(default=0)
    layout_y: Mapped[int] = mapped_column(default=0)
    
    # Additional data
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Relationship
    rule_chain: Mapped["RuleChain"] = relationship("RuleChain", back_populates="rule_nodes")
    
    def __repr__(self):
        return f"<RuleNode {self.name} ({self.type})>"


class RuleNodeConnection(Base, UUIDMixin):
    """Connection between rule nodes"""
    __tablename__ = "rule_node_connections"
    
    # Rule chain
    rule_chain_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rule_chains.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # From node
    from_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rule_nodes.id", ondelete="CASCADE"),
        nullable=False
    )
    
    # To node
    to_node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rule_nodes.id", ondelete="CASCADE"),
        nullable=False
    )
    
    # Relation type (True, False, Success, Failure, etc.)
    relation_type: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Indexes
    __table_args__ = (
        Index("ix_rule_connections_chain", "rule_chain_id"),
        Index("ix_rule_connections_from", "from_node_id"),
        Index("ix_rule_connections_to", "to_node_id"),
    )
    
    def __repr__(self):
        return f"<RuleNodeConnection {self.from_node_id} -> {self.to_node_id}>"


# Rule node types
class RuleNodeType:
    """Predefined rule node types"""
    # Filter nodes
    FILTER_SCRIPT = "org.iotplatform.rule.engine.filter.TbMsgTypeFilterNode"
    FILTER_SWITCH = "org.iotplatform.rule.engine.filter.TbMsgTypeSwitchNode"
    FILTER_ORIGINATOR = "org.iotplatform.rule.engine.filter.TbOriginatorTypeFilterNode"
    
    # Action nodes
    ACTION_LOG = "org.iotplatform.rule.engine.action.TbLogNode"
    ACTION_CREATE_ALARM = "org.iotplatform.rule.engine.action.TbCreateAlarmNode"
    ACTION_CLEAR_ALARM = "org.iotplatform.rule.engine.action.TbClearAlarmNode"
    ACTION_SAVE_TELEMETRY = "org.iotplatform.rule.engine.telemetry.TbMsgTimeseriesNode"
    ACTION_SAVE_ATTRIBUTES = "org.iotplatform.rule.engine.telemetry.TbMsgAttributesNode"
    
    # Transform nodes
    TRANSFORM_SCRIPT = "org.iotplatform.rule.engine.transform.TbTransformMsgNode"
    TRANSFORM_CHANGE_ORIGINATOR = "org.iotplatform.rule.engine.transform.TbChangeOriginatorNode"
    
    # External nodes
    EXTERNAL_REST_API = "org.iotplatform.rule.engine.external.TbRestApiCallNode"
    EXTERNAL_MQTT = "org.iotplatform.rule.engine.external.TbMqttNode"
    EXTERNAL_KAFKA = "org.iotplatform.rule.engine.external.TbKafkaNode"
