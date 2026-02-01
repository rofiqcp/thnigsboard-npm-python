"""
Dashboard Model - Dashboard and widget management
"""

import uuid
from typing import Optional, List
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class Dashboard(Base, UUIDMixin, TimestampMixin):
    """Dashboard entity"""
    __tablename__ = "dashboards"
    
    # Tenant relationship
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    # Basic info
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    image: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Configuration
    configuration: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Assigned customers (JSON array of customer IDs)
    assigned_customers: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    
    # Mobile settings
    mobile_hide: Mapped[bool] = mapped_column(Boolean, default=False)
    mobile_order: Mapped[Optional[int]] = mapped_column(default=None)
    
    # Additional data
    additional_info: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Relationships
    widgets: Mapped[List["DashboardWidget"]] = relationship(
        "DashboardWidget",
        back_populates="dashboard",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index("ix_dashboards_tenant_title", "tenant_id", "title"),
    )
    
    def __repr__(self):
        return f"<Dashboard {self.title}>"


class DashboardWidget(Base, UUIDMixin, TimestampMixin):
    """Dashboard widget entity"""
    __tablename__ = "dashboard_widgets"
    
    # Dashboard relationship
    dashboard_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("dashboards.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Widget info
    type_full_fqn: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Position and size
    row: Mapped[int] = mapped_column(default=0)
    col: Mapped[int] = mapped_column(default=0)
    size_x: Mapped[int] = mapped_column(default=6)
    size_y: Mapped[int] = mapped_column(default=4)
    
    # Configuration
    config: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Relationship
    dashboard: Mapped["Dashboard"] = relationship("Dashboard", back_populates="widgets")
    
    def __repr__(self):
        return f"<DashboardWidget {self.title}>"


class WidgetType(Base, UUIDMixin, TimestampMixin):
    """Widget type definition"""
    __tablename__ = "widget_types"
    
    # Tenant relationship (null for system widgets)
    tenant_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
        index=True
    )
    
    # Widget bundle
    bundle_alias: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Widget info
    alias: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Widget descriptor (JS, CSS, etc.)
    descriptor: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Indexes
    __table_args__ = (
        Index("ix_widget_types_bundle_alias", "bundle_alias", "alias", unique=True),
    )
    
    def __repr__(self):
        return f"<WidgetType {self.bundle_alias}/{self.alias}>"


class WidgetBundle(Base, UUIDMixin, TimestampMixin):
    """Widget bundle - collection of widget types"""
    __tablename__ = "widget_bundles"
    
    # Tenant relationship (null for system bundles)
    tenant_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
        index=True
    )
    
    # Bundle info
    alias: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Order
    order: Mapped[int] = mapped_column(default=0)
    
    def __repr__(self):
        return f"<WidgetBundle {self.alias}>"
