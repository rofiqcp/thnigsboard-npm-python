"""
Time Series Model - Telemetry data storage (TimescaleDB)
"""

import uuid
from datetime import datetime
from typing import Optional, Any
from sqlalchemy import Column, String, Text, DateTime, Float, Boolean, BigInteger, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
import enum

from app.core.database import TimescaleBase


class DataType(str, enum.Enum):
    """Data type for key-value entries"""
    STRING = "STRING"
    LONG = "LONG"
    DOUBLE = "DOUBLE"
    BOOLEAN = "BOOLEAN"
    JSON = "JSON"


class TsKvEntry(TimescaleBase):
    """Time series key-value entry - main telemetry storage"""
    __tablename__ = "ts_kv"
    
    # Entity reference
    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False
    )
    
    # Key
    key: Mapped[str] = mapped_column(
        String(255),
        primary_key=True,
        nullable=False
    )
    
    # Timestamp
    ts: Mapped[datetime] = mapped_column(
        DateTime,
        primary_key=True,
        nullable=False
    )
    
    # Values (only one will be set based on type)
    bool_v: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    str_v: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    long_v: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    dbl_v: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    json_v: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Indexes
    __table_args__ = (
        Index("ix_ts_kv_entity_key_ts", "entity_id", "key", "ts"),
        Index("ix_ts_kv_entity_ts", "entity_id", "ts"),
    )
    
    @property
    def value(self) -> Any:
        """Get the actual value"""
        if self.bool_v is not None:
            return self.bool_v
        if self.str_v is not None:
            return self.str_v
        if self.long_v is not None:
            return self.long_v
        if self.dbl_v is not None:
            return self.dbl_v
        if self.json_v is not None:
            return self.json_v
        return None
    
    @classmethod
    def create(
        cls,
        entity_id: uuid.UUID,
        key: str,
        value: Any,
        ts: Optional[datetime] = None
    ) -> "TsKvEntry":
        """Create a new entry with automatic type detection"""
        entry = cls(
            entity_id=entity_id,
            key=key,
            ts=ts or datetime.utcnow()
        )
        
        if isinstance(value, bool):
            entry.bool_v = value
        elif isinstance(value, int):
            entry.long_v = value
        elif isinstance(value, float):
            entry.dbl_v = value
        elif isinstance(value, dict):
            entry.json_v = value
        else:
            entry.str_v = str(value)
        
        return entry
    
    def __repr__(self):
        return f"<TsKvEntry {self.entity_id}:{self.key}={self.value}>"


class TsKvLatest(TimescaleBase):
    """Latest time series values - for quick access"""
    __tablename__ = "ts_kv_latest"
    
    # Entity reference
    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False
    )
    
    # Key
    key: Mapped[str] = mapped_column(
        String(255),
        primary_key=True,
        nullable=False
    )
    
    # Timestamp of latest value
    ts: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    
    # Values (only one will be set based on type)
    bool_v: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    str_v: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    long_v: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    dbl_v: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    json_v: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    @property
    def value(self) -> Any:
        """Get the actual value"""
        if self.bool_v is not None:
            return self.bool_v
        if self.str_v is not None:
            return self.str_v
        if self.long_v is not None:
            return self.long_v
        if self.dbl_v is not None:
            return self.dbl_v
        if self.json_v is not None:
            return self.json_v
        return None
    
    def __repr__(self):
        return f"<TsKvLatest {self.entity_id}:{self.key}={self.value}>"


class AttributeKvEntry(TimescaleBase):
    """Attribute key-value entry - for device/asset attributes"""
    __tablename__ = "attribute_kv"
    
    # Entity reference
    entity_type: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
        nullable=False
    )
    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False
    )
    
    # Attribute scope (SERVER_SCOPE, CLIENT_SCOPE, SHARED_SCOPE)
    attribute_type: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
        nullable=False
    )
    
    # Key
    attribute_key: Mapped[str] = mapped_column(
        String(255),
        primary_key=True,
        nullable=False
    )
    
    # Last update timestamp
    last_update_ts: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow
    )
    
    # Values (only one will be set based on type)
    bool_v: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    str_v: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    long_v: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    dbl_v: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    json_v: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Indexes
    __table_args__ = (
        Index("ix_attribute_kv_entity", "entity_type", "entity_id"),
    )
    
    @property
    def value(self) -> Any:
        """Get the actual value"""
        if self.bool_v is not None:
            return self.bool_v
        if self.str_v is not None:
            return self.str_v
        if self.long_v is not None:
            return self.long_v
        if self.dbl_v is not None:
            return self.dbl_v
        if self.json_v is not None:
            return self.json_v
        return None
    
    def __repr__(self):
        return f"<AttributeKvEntry {self.entity_type}:{self.entity_id}:{self.attribute_key}={self.value}>"


class AttributeScope:
    """Attribute scope types"""
    SERVER_SCOPE = "SERVER_SCOPE"
    CLIENT_SCOPE = "CLIENT_SCOPE"
    SHARED_SCOPE = "SHARED_SCOPE"
