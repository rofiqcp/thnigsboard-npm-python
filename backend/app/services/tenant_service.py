"""
Tenant Service
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tenant import Tenant, TenantProfile
from app.schemas.tenant import TenantCreate, TenantUpdate
from app.services.base_service import BaseService


class TenantService(BaseService[Tenant]):
    """Service for tenant operations"""
    
    def __init__(self):
        super().__init__(Tenant)
    
    async def get_by_title(
        self,
        db: AsyncSession,
        title: str
    ) -> Optional[Tenant]:
        """Get tenant by title"""
        result = await db.execute(
            select(Tenant).where(Tenant.title == title)
        )
        return result.scalar_one_or_none()
    
    async def create_tenant(
        self,
        db: AsyncSession,
        tenant_in: TenantCreate
    ) -> Tenant:
        """Create new tenant"""
        tenant = Tenant(**tenant_in.model_dump())
        db.add(tenant)
        await db.flush()
        await db.refresh(tenant)
        return tenant
    
    async def update_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        tenant_in: TenantUpdate
    ) -> Optional[Tenant]:
        """Update tenant"""
        tenant = await self.get_by_id(db, tenant_id)
        if tenant:
            update_data = tenant_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(tenant, key, value)
            await db.flush()
            await db.refresh(tenant)
        return tenant
    
    async def get_tenants_page(
        self,
        db: AsyncSession,
        page: int = 0,
        page_size: int = 20,
        text_search: Optional[str] = None
    ) -> tuple[List[Tenant], int]:
        """Get paginated list of tenants"""
        query = select(Tenant)
        count_query = select(func.count()).select_from(Tenant)
        
        if text_search:
            search_filter = Tenant.title.ilike(f"%{text_search}%")
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        tenants = list(result.scalars().all())
        
        return tenants, total
    
    async def activate_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID
    ) -> Optional[Tenant]:
        """Activate tenant"""
        tenant = await self.get_by_id(db, tenant_id)
        if tenant:
            tenant.is_active = True
            await db.flush()
            await db.refresh(tenant)
        return tenant
    
    async def deactivate_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID
    ) -> Optional[Tenant]:
        """Deactivate tenant"""
        tenant = await self.get_by_id(db, tenant_id)
        if tenant:
            tenant.is_active = False
            await db.flush()
            await db.refresh(tenant)
        return tenant


# Tenant Profile Service
class TenantProfileService(BaseService[TenantProfile]):
    """Service for tenant profile operations"""
    
    def __init__(self):
        super().__init__(TenantProfile)
    
    async def get_default_profile(
        self,
        db: AsyncSession
    ) -> Optional[TenantProfile]:
        """Get default tenant profile"""
        result = await db.execute(
            select(TenantProfile).where(TenantProfile.is_default == True)
        )
        return result.scalar_one_or_none()
    
    async def set_default_profile(
        self,
        db: AsyncSession,
        profile_id: UUID
    ) -> Optional[TenantProfile]:
        """Set profile as default"""
        # First, unset current default
        await db.execute(
            select(TenantProfile).where(TenantProfile.is_default == True)
        )
        
        # Set new default
        profile = await self.get_by_id(db, profile_id)
        if profile:
            profile.is_default = True
            await db.flush()
            await db.refresh(profile)
        return profile


# Create singleton instances
tenant_service = TenantService()
tenant_profile_service = TenantProfileService()
