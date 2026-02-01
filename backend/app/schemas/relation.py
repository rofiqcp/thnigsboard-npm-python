"""
Entity Relation Schemas
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import Field
from uuid import UUID

from app.schemas.base import BaseSchema, TimestampMixin


class EntityRelationBase(BaseSchema):
    """Base entity relation schema"""
    from_id: UUID
    from_type: str = Field(..., max_length=50)
    to_id: UUID
    to_type: str = Field(..., max_length=50)
    relation_type: str = Field(..., max_length=100)
    relation_type_group: str = Field(default="COMMON", max_length=50)


class EntityRelationCreate(EntityRelationBase):
    """Entity relation creation schema"""
    additional_info: Optional[Dict[str, Any]] = None


class EntityRelationUpdate(BaseSchema):
    """Entity relation update schema"""
    additional_info: Optional[Dict[str, Any]] = None


class EntityRelationResponse(EntityRelationBase, TimestampMixin):
    """Entity relation response schema"""
    id: UUID
    additional_info: Optional[Dict[str, Any]] = None


class EntityRelationInfo(EntityRelationResponse):
    """Entity relation info with entity names"""
    from_name: Optional[str] = None
    to_name: Optional[str] = None


class EntityRelationQuery(BaseSchema):
    """Entity relation query schema"""
    entity_id: UUID
    entity_type: str
    direction: str = Field(default="FROM", pattern="^(FROM|TO|BOTH)$")
    relation_type_group: Optional[str] = None
    relation_types: Optional[List[str]] = None
    max_level: int = Field(default=1, ge=1, le=10)


class EntityRelationsRequest(BaseSchema):
    """Request to get all relations for an entity"""
    from_id: Optional[UUID] = None
    from_type: Optional[str] = None
    to_id: Optional[UUID] = None
    to_type: Optional[str] = None
    relation_type: Optional[str] = None
    relation_type_group: Optional[str] = None
