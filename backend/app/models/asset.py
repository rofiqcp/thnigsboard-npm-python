"""
Asset Model - Asset management
"""

import uuid
from typing import Optional, List
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class AssetProfile(Base, UUIDMixin, TimestampMixin):
    """Asset profile for configuration templates"""
    __tablename__ = "asset_profiles"
    
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Rule chain
    default_rule_chain_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    default_dashboard_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    
    # Default profile
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Additional data
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Relationships
    assets: Mapped[List["Asset"]] = relationship("Asset", back_populates="asset_profile")
    
    def __repr__(self):
        return f"<AssetProfile {self.name}>"


class Asset(Base, UUIDMixin, TimestampMixin):
    """Asset entity - physical or logical asset"""
    __tablename__ = "assets"
    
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
    
    # Asset profile
    asset_profile_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("asset_profiles.id", ondelete="SET NULL"),
        nullable=True
    )
    
    # Basic info
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    label: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    type: Mapped[str] = mapped_column(String(100), nullable=False, default="default")
    
    # Additional data
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="assets")
    customer: Mapped[Optional["Customer"]] = relationship("Customer", back_populates="assets")
    asset_profile: Mapped[Optional["AssetProfile"]] = relationship("AssetProfile", back_populates="assets")
    
    # Indexes
    __table_args__ = (
        Index("ix_assets_tenant_name", "tenant_id", "name", unique=True),
        Index("ix_assets_tenant_type", "tenant_id", "type"),
    )
    
    def __repr__(self):
        return f"<Asset {self.name}>"
