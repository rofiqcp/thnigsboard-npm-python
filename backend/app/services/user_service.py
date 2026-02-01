"""
User Service
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserCredentials, Authority
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password
from app.services.base_service import BaseService


class UserService(BaseService[User]):
    """Service for user operations"""
    
    def __init__(self):
        super().__init__(User)
    
    async def get_by_email(
        self,
        db: AsyncSession,
        email: str
    ) -> Optional[User]:
        """Get user by email"""
        result = await db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def create_user(
        self,
        db: AsyncSession,
        user_in: UserCreate
    ) -> User:
        """Create new user"""
        user_data = user_in.model_dump(exclude={"password"})
        user_data["hashed_password"] = get_password_hash(user_in.password)
        
        user = User(**user_data)
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user
    
    async def update_user(
        self,
        db: AsyncSession,
        user_id: UUID,
        user_in: UserUpdate
    ) -> Optional[User]:
        """Update user"""
        user = await self.get_by_id(db, user_id)
        if user:
            update_data = user_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(user, key, value)
            await db.flush()
            await db.refresh(user)
        return user
    
    async def authenticate(
        self,
        db: AsyncSession,
        email: str,
        password: str
    ) -> Optional[User]:
        """Authenticate user"""
        user = await self.get_by_email(db, email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
    
    async def get_users_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        page: int = 0,
        page_size: int = 20,
        text_search: Optional[str] = None
    ) -> tuple[List[User], int]:
        """Get paginated list of users by tenant"""
        query = select(User).where(User.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(User).where(User.tenant_id == tenant_id)
        
        if text_search:
            search_filter = (
                User.email.ilike(f"%{text_search}%") |
                User.first_name.ilike(f"%{text_search}%") |
                User.last_name.ilike(f"%{text_search}%")
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        users = list(result.scalars().all())
        
        return users, total
    
    async def get_users_by_customer(
        self,
        db: AsyncSession,
        customer_id: UUID,
        page: int = 0,
        page_size: int = 20
    ) -> tuple[List[User], int]:
        """Get paginated list of users by customer"""
        query = select(User).where(User.customer_id == customer_id)
        count_query = select(func.count()).select_from(User).where(User.customer_id == customer_id)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        users = list(result.scalars().all())
        
        return users, total
    
    async def change_password(
        self,
        db: AsyncSession,
        user_id: UUID,
        current_password: str,
        new_password: str
    ) -> bool:
        """Change user password"""
        user = await self.get_by_id(db, user_id)
        if not user:
            return False
        if not verify_password(current_password, user.hashed_password):
            return False
        
        user.hashed_password = get_password_hash(new_password)
        await db.flush()
        return True
    
    async def activate_user(
        self,
        db: AsyncSession,
        user_id: UUID
    ) -> Optional[User]:
        """Activate user"""
        user = await self.get_by_id(db, user_id)
        if user:
            user.is_active = True
            user.is_verified = True
            await db.flush()
            await db.refresh(user)
        return user
    
    async def deactivate_user(
        self,
        db: AsyncSession,
        user_id: UUID
    ) -> Optional[User]:
        """Deactivate user"""
        user = await self.get_by_id(db, user_id)
        if user:
            user.is_active = False
            await db.flush()
            await db.refresh(user)
        return user


# Create singleton instance
user_service = UserService()
