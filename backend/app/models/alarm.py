"""
Alarm Model - Alarm management
"""

import uuid
from typing import Optional
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON, BigInteger, ForeignKey, Enum as SQLEnum, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class AlarmSeverity(str, enum.Enum):
    """Alarm severity levels"""
    CRITICAL = "CRITICAL"
    MAJOR = "MAJOR"
    MINOR = "MINOR"
    WARNING = "WARNING"
    INDETERMINATE = "INDETERMINATE"


class AlarmStatus(str, enum.Enum):
    """Alarm status"""
    ACTIVE_UNACK = "ACTIVE_UNACK"
    ACTIVE_ACK = "ACTIVE_ACK"
    CLEARED_UNACK = "CLEARED_UNACK"
    CLEARED_ACK = "CLEARED_ACK"


class Alarm(Base, UUIDMixin, TimestampMixin):
    """Alarm entity"""
    __tablename__ = "alarms"
    
    # Tenant relationship
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    # Customer relationship (optional)
    customer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
        index=True
    )
    
    # Originator (device, asset, etc.)
    originator_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    originator_type: Mapped[str] = mapped_column(String(50), nullable=False)
    
    # Alarm info
    type: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    severity: Mapped[AlarmSeverity] = mapped_column(
        SQLEnum(AlarmSeverity),
        default=AlarmSeverity.WARNING,
        nullable=False
    )
    status: Mapped[AlarmStatus] = mapped_column(
        SQLEnum(AlarmStatus),
        default=AlarmStatus.ACTIVE_UNACK,
        nullable=False
    )
    
    # Timestamps
    start_ts: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    end_ts: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    ack_ts: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    clear_ts: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Details
    details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Propagation
    propagate: Mapped[bool] = mapped_column(Boolean, default=False)
    propagate_to_owner: Mapped[bool] = mapped_column(Boolean, default=False)
    propagate_to_tenant: Mapped[bool] = mapped_column(Boolean, default=False)
    propagate_relation_types: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    
    # User who acknowledged
    assignee_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # Indexes
    __table_args__ = (
        Index("ix_alarms_originator", "originator_type", "originator_id"),
        Index("ix_alarms_tenant_type", "tenant_id", "type"),
        Index("ix_alarms_tenant_status", "tenant_id", "status"),
        Index("ix_alarms_tenant_severity", "tenant_id", "severity"),
    )
    
    @property
    def is_acknowledged(self) -> bool:
        """Check if alarm is acknowledged"""
        return self.status in [AlarmStatus.ACTIVE_ACK, AlarmStatus.CLEARED_ACK]
    
    @property
    def is_cleared(self) -> bool:
        """Check if alarm is cleared"""
        return self.status in [AlarmStatus.CLEARED_UNACK, AlarmStatus.CLEARED_ACK]
    
    def acknowledge(self, user_id: Optional[uuid.UUID] = None):
        """Acknowledge the alarm"""
        self.ack_ts = datetime.utcnow()
        self.assignee_id = user_id
        if self.status == AlarmStatus.ACTIVE_UNACK:
            self.status = AlarmStatus.ACTIVE_ACK
        elif self.status == AlarmStatus.CLEARED_UNACK:
            self.status = AlarmStatus.CLEARED_ACK
    
    def clear(self):
        """Clear the alarm"""
        self.clear_ts = datetime.utcnow()
        self.end_ts = datetime.utcnow()
        if self.status == AlarmStatus.ACTIVE_UNACK:
            self.status = AlarmStatus.CLEARED_UNACK
        elif self.status == AlarmStatus.ACTIVE_ACK:
            self.status = AlarmStatus.CLEARED_ACK
    
    def __repr__(self):
        return f"<Alarm {self.type} - {self.severity}>"
