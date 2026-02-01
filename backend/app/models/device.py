"""
Device Model - IoT Device management
"""

import uuid
from typing import Optional, List
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON, ForeignKey, Enum as SQLEnum, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class DeviceTransportType(str, enum.Enum):
    """Device transport type"""
    DEFAULT = "DEFAULT"
    MQTT = "MQTT"
    COAP = "COAP"
    LWM2M = "LWM2M"
    SNMP = "SNMP"


class CredentialsType(str, enum.Enum):
    """Device credentials type"""
    ACCESS_TOKEN = "ACCESS_TOKEN"
    X509_CERTIFICATE = "X509_CERTIFICATE"
    MQTT_BASIC = "MQTT_BASIC"
    LWM2M_CREDENTIALS = "LWM2M_CREDENTIALS"


class DeviceProfile(Base, UUIDMixin, TimestampMixin):
    """Device profile for configuration templates"""
    __tablename__ = "device_profiles"
    
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    type: Mapped[str] = mapped_column(String(50), default="DEFAULT")
    image: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Transport configuration
    transport_type: Mapped[DeviceTransportType] = mapped_column(
        SQLEnum(DeviceTransportType),
        default=DeviceTransportType.DEFAULT
    )
    
    # Profile configuration
    profile_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    provision_device_key: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Rule chain
    default_rule_chain_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    default_dashboard_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    
    # Firmware
    firmware_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    software_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    
    # Default profile
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Relationships
    devices: Mapped[List["Device"]] = relationship("Device", back_populates="device_profile")
    
    def __repr__(self):
        return f"<DeviceProfile {self.name}>"


class Device(Base, UUIDMixin, TimestampMixin):
    """Device entity - IoT device"""
    __tablename__ = "devices"
    
    # Tenant relationship
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Customer relationship (optional)
    customer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("customers.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    
    # Device profile
    device_profile_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("device_profiles.id", ondelete="SET NULL"),
        nullable=True
    )
    
    # Basic info
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    label: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    type: Mapped[str] = mapped_column(String(100), nullable=False, default="default")
    
    # Status
    is_gateway: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Firmware info
    firmware_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    software_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    
    # Additional data
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="devices")
    customer: Mapped[Optional["Customer"]] = relationship("Customer", back_populates="devices")
    device_profile: Mapped[Optional["DeviceProfile"]] = relationship("DeviceProfile", back_populates="devices")
    credentials: Mapped[Optional["DeviceCredentials"]] = relationship(
        "DeviceCredentials", back_populates="device", uselist=False
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_devices_tenant_name", "tenant_id", "name", unique=True),
        Index("ix_devices_tenant_type", "tenant_id", "type"),
    )
    
    def __repr__(self):
        return f"<Device {self.name}>"


class DeviceCredentials(Base, UUIDMixin, TimestampMixin):
    """Device credentials for authentication"""
    __tablename__ = "device_credentials"
    
    device_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("devices.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    
    # Credentials type
    credentials_type: Mapped[CredentialsType] = mapped_column(
        SQLEnum(CredentialsType),
        default=CredentialsType.ACCESS_TOKEN
    )
    
    # Credentials value (access token, certificate hash, etc.)
    credentials_id: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    credentials_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Relationship
    device: Mapped["Device"] = relationship("Device", back_populates="credentials")
    
    def __repr__(self):
        return f"<DeviceCredentials device_id={self.device_id}>"
