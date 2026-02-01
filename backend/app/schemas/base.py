"""
Base Pydantic Schemas
"""

from datetime import datetime
from typing import Optional, List, Generic, TypeVar, Any
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID


class BaseSchema(BaseModel):
    """Base schema with common configuration"""
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        json_encoders={
            datetime: lambda v: v.isoformat() if v else None,
            UUID: lambda v: str(v) if v else None
        }
    )


class EntityId(BaseSchema):
    """Entity ID with type"""
    id: UUID
    entity_type: str


class PageLink(BaseSchema):
    """Page link for pagination"""
    page: int = Field(default=0, ge=0)
    page_size: int = Field(default=20, ge=1, le=100)
    text_search: Optional[str] = None
    sort_property: Optional[str] = None
    sort_order: Optional[str] = Field(default="ASC", pattern="^(ASC|DESC)$")


T = TypeVar('T')


class PageData(BaseSchema, Generic[T]):
    """Paginated response"""
    data: List[T]
    total_pages: int
    total_elements: int
    has_next: bool


class TimestampMixin(BaseSchema):
    """Timestamp mixin for response schemas"""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class TenantMixin(BaseSchema):
    """Tenant ID mixin"""
    tenant_id: UUID


class ErrorResponse(BaseSchema):
    """Error response schema"""
    status: int
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    error_code: Optional[str] = None


class SuccessResponse(BaseSchema):
    """Success response schema"""
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None
