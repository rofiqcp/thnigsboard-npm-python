"""
Entity Relation Service
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.relation import EntityRelation
from app.schemas.relation import EntityRelationCreate
from app.services.base_service import BaseService


class RelationService(BaseService[EntityRelation]):
    """Service for entity relation operations"""
    
    def __init__(self):
        super().__init__(EntityRelation)
    
    async def create_relation(
        self,
        db: AsyncSession,
        relation_in: EntityRelationCreate
    ) -> EntityRelation:
        """Create new relation"""
        relation = EntityRelation(**relation_in.model_dump())
        db.add(relation)
        await db.flush()
        await db.refresh(relation)
        return relation
    
    async def delete_relation(
        self,
        db: AsyncSession,
        from_id: UUID,
        from_type: str,
        to_id: UUID,
        to_type: str,
        relation_type: str,
        relation_type_group: str = "COMMON"
    ) -> bool:
        """Delete specific relation"""
        result = await db.execute(
            select(EntityRelation).where(
                EntityRelation.from_id == from_id,
                EntityRelation.from_type == from_type,
                EntityRelation.to_id == to_id,
                EntityRelation.to_type == to_type,
                EntityRelation.relation_type == relation_type,
                EntityRelation.relation_type_group == relation_type_group
            )
        )
        relation = result.scalar_one_or_none()
        
        if relation:
            await db.delete(relation)
            await db.flush()
            return True
        return False
    
    async def get_relations_from(
        self,
        db: AsyncSession,
        from_id: UUID,
        from_type: str,
        relation_type: Optional[str] = None,
        relation_type_group: Optional[str] = None
    ) -> List[EntityRelation]:
        """Get relations from entity"""
        query = select(EntityRelation).where(
            EntityRelation.from_id == from_id,
            EntityRelation.from_type == from_type
        )
        
        if relation_type:
            query = query.where(EntityRelation.relation_type == relation_type)
        
        if relation_type_group:
            query = query.where(EntityRelation.relation_type_group == relation_type_group)
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def get_relations_to(
        self,
        db: AsyncSession,
        to_id: UUID,
        to_type: str,
        relation_type: Optional[str] = None,
        relation_type_group: Optional[str] = None
    ) -> List[EntityRelation]:
        """Get relations to entity"""
        query = select(EntityRelation).where(
            EntityRelation.to_id == to_id,
            EntityRelation.to_type == to_type
        )
        
        if relation_type:
            query = query.where(EntityRelation.relation_type == relation_type)
        
        if relation_type_group:
            query = query.where(EntityRelation.relation_type_group == relation_type_group)
        
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def find_relation(
        self,
        db: AsyncSession,
        from_id: UUID,
        from_type: str,
        to_id: UUID,
        to_type: str,
        relation_type: str,
        relation_type_group: str = "COMMON"
    ) -> Optional[EntityRelation]:
        """Find specific relation"""
        result = await db.execute(
            select(EntityRelation).where(
                EntityRelation.from_id == from_id,
                EntityRelation.from_type == from_type,
                EntityRelation.to_id == to_id,
                EntityRelation.to_type == to_type,
                EntityRelation.relation_type == relation_type,
                EntityRelation.relation_type_group == relation_type_group
            )
        )
        return result.scalar_one_or_none()
    
    async def delete_relations_for_entity(
        self,
        db: AsyncSession,
        entity_id: UUID,
        entity_type: str
    ) -> int:
        """Delete all relations for entity (both from and to)"""
        # Count relations
        result = await db.execute(
            select(func.count()).select_from(EntityRelation).where(
                or_(
                    and_(
                        EntityRelation.from_id == entity_id,
                        EntityRelation.from_type == entity_type
                    ),
                    and_(
                        EntityRelation.to_id == entity_id,
                        EntityRelation.to_type == entity_type
                    )
                )
            )
        )
        count = result.scalar() or 0
        
        # Delete relations
        await db.execute(
            select(EntityRelation).where(
                or_(
                    and_(
                        EntityRelation.from_id == entity_id,
                        EntityRelation.from_type == entity_type
                    ),
                    and_(
                        EntityRelation.to_id == entity_id,
                        EntityRelation.to_type == entity_type
                    )
                )
            )
        )
        
        await db.flush()
        return count


# Create singleton instance
relation_service = RelationService()
