"""
Base Service Class
"""

from typing import TypeVar, Generic, Type, List, Optional, Any
from uuid import UUID
from sqlalchemy import select, func, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseService(Generic[ModelType]):
    """Base service with common CRUD operations"""
    
    def __init__(self, model: Type[ModelType]):
        self.model = model
    
    async def get_by_id(
        self,
        db: AsyncSession,
        id: UUID
    ) -> Optional[ModelType]:
        """Get entity by ID"""
        result = await db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """Get all entities with pagination"""
        result = await db.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
    
    async def create(
        self,
        db: AsyncSession,
        obj_in: dict
    ) -> ModelType:
        """Create new entity"""
        db_obj = self.model(**obj_in)
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj
    
    async def update(
        self,
        db: AsyncSession,
        id: UUID,
        obj_in: dict
    ) -> Optional[ModelType]:
        """Update entity"""
        db_obj = await self.get_by_id(db, id)
        if db_obj:
            for key, value in obj_in.items():
                if value is not None:
                    setattr(db_obj, key, value)
            await db.flush()
            await db.refresh(db_obj)
        return db_obj
    
    async def delete(
        self,
        db: AsyncSession,
        id: UUID
    ) -> bool:
        """Delete entity"""
        db_obj = await self.get_by_id(db, id)
        if db_obj:
            await db.delete(db_obj)
            await db.flush()
            return True
        return False
    
    async def count(
        self,
        db: AsyncSession,
        **filters
    ) -> int:
        """Count entities with optional filters"""
        query = select(func.count()).select_from(self.model)
        for key, value in filters.items():
            if hasattr(self.model, key) and value is not None:
                query = query.where(getattr(self.model, key) == value)
        result = await db.execute(query)
        return result.scalar() or 0
    
    async def exists(
        self,
        db: AsyncSession,
        id: UUID
    ) -> bool:
        """Check if entity exists"""
        result = await db.execute(
            select(func.count()).select_from(self.model).where(self.model.id == id)
        )
        return (result.scalar() or 0) > 0
