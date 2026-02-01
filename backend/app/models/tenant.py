"""
Tenant Model - Multi-tenancy support
"""

import uuid
from typing import Optional, List
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class Tenant(Base, UUIDMixin, TimestampMixin):
    """Tenant entity for multi-tenancy"""
    __tablename__ = "tenants"
    
    # Basic info
    title: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Contact info
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    zip: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    
    # Configuration
    region: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    tenant_profile_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Additional data
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Relationships
    users: Mapped[List["User"]] = relationship("User", back_populates="tenant")
    customers: Mapped[List["Customer"]] = relationship("Customer", back_populates="tenant")
    devices: Mapped[List["Device"]] = relationship("Device", back_populates="tenant")
    assets: Mapped[List["Asset"]] = relationship("Asset", back_populates="tenant")
    
    def __repr__(self):
        return f"<Tenant {self.title}>"


class TenantProfile(Base, UUIDMixin, TimestampMixin):
    """Tenant profile for configuration"""
    __tablename__ = "tenant_profiles"
    
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    isolated_tb_core: Mapped[bool] = mapped_column(Boolean, default=False)
    isolated_tb_rule_engine: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Configuration
    profile_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    def __repr__(self):
        return f"<TenantProfile {self.name}>"
