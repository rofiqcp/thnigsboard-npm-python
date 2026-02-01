"""
Entity Relation Model - Relations between entities
"""

import uuid
from typing import Optional
from datetime import datetime
from sqlalchemy import Column, String, Text, JSON, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class EntityRelation(Base, UUIDMixin, TimestampMixin):
    """Entity relation - defines relationships between entities"""
    __tablename__ = "entity_relations"
    
    # From entity
    from_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    from_type: Mapped[str] = mapped_column(String(50), nullable=False)
    
    # To entity
    to_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    to_type: Mapped[str] = mapped_column(String(50), nullable=False)
    
    # Relation info
    relation_type_group: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="COMMON"
    )
    relation_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )
    
    # Additional data
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Indexes
    __table_args__ = (
        Index("ix_relations_from", "from_type", "from_id"),
        Index("ix_relations_to", "to_type", "to_id"),
        Index("ix_relations_from_type", "from_type", "from_id", "relation_type"),
        Index("ix_relations_to_type", "to_type", "to_id", "relation_type"),
        Index(
            "ix_relations_unique",
            "from_type", "from_id", "to_type", "to_id", "relation_type", "relation_type_group",
            unique=True
        ),
    )
    
    def __repr__(self):
        return f"<EntityRelation {self.from_type}:{self.from_id} -> {self.to_type}:{self.to_id}>"


# Common relation types
class RelationType:
    """Predefined relation types"""
    CONTAINS = "Contains"
    MANAGES = "Manages"
    BELONGS_TO = "BelongsTo"
    MONITORS = "Monitors"
    CONTROLS = "Controls"
    LOCATED_AT = "LocatedAt"
    CONNECTED_TO = "ConnectedTo"
    DEPENDS_ON = "DependsOn"


class RelationTypeGroup:
    """Relation type groups"""
    COMMON = "COMMON"
    ALARM = "ALARM"
    DASHBOARD = "DASHBOARD"
    RULE_CHAIN = "RULE_CHAIN"
    RULE_NODE = "RULE_NODE"
