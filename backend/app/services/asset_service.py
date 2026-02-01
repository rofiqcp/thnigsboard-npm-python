"""
Asset Service
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.asset import Asset, AssetProfile
from app.schemas.asset import AssetCreate, AssetUpdate
from app.services.base_service import BaseService


class AssetService(BaseService[Asset]):
    """Service for asset operations"""
    
    def __init__(self):
        super().__init__(Asset)
    
    async def get_by_name(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        name: str
    ) -> Optional[Asset]:
        """Get asset by name within tenant"""
        result = await db.execute(
            select(Asset).where(
                Asset.tenant_id == tenant_id,
                Asset.name == name
            )
        )
        return result.scalar_one_or_none()
    
    async def create_asset(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        asset_in: AssetCreate
    ) -> Asset:
        """Create new asset"""
        asset = Asset(tenant_id=tenant_id, **asset_in.model_dump())
        db.add(asset)
        await db.flush()
        await db.refresh(asset)
        return asset
    
    async def update_asset(
        self,
        db: AsyncSession,
        asset_id: UUID,
        asset_in: AssetUpdate
    ) -> Optional[Asset]:
        """Update asset"""
        asset = await self.get_by_id(db, asset_id)
        if asset:
            update_data = asset_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(asset, key, value)
            await db.flush()
            await db.refresh(asset)
        return asset
    
    async def get_assets_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        page: int = 0,
        page_size: int = 20,
        text_search: Optional[str] = None,
        asset_type: Optional[str] = None
    ) -> tuple[List[Asset], int]:
        """Get paginated list of assets by tenant"""
        query = select(Asset).where(Asset.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(Asset).where(Asset.tenant_id == tenant_id)
        
        if text_search:
            search_filter = Asset.name.ilike(f"%{text_search}%")
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        if asset_type:
            query = query.where(Asset.type == asset_type)
            count_query = count_query.where(Asset.type == asset_type)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        assets = list(result.scalars().all())
        
        return assets, total
    
    async def get_assets_by_customer(
        self,
        db: AsyncSession,
        customer_id: UUID,
        page: int = 0,
        page_size: int = 20
    ) -> tuple[List[Asset], int]:
        """Get paginated list of assets by customer"""
        query = select(Asset).where(Asset.customer_id == customer_id)
        count_query = select(func.count()).select_from(Asset).where(Asset.customer_id == customer_id)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        assets = list(result.scalars().all())
        
        return assets, total
    
    async def assign_to_customer(
        self,
        db: AsyncSession,
        asset_id: UUID,
        customer_id: UUID
    ) -> Optional[Asset]:
        """Assign asset to customer"""
        asset = await self.get_by_id(db, asset_id)
        if asset:
            asset.customer_id = customer_id
            await db.flush()
            await db.refresh(asset)
        return asset
    
    async def unassign_from_customer(
        self,
        db: AsyncSession,
        asset_id: UUID
    ) -> Optional[Asset]:
        """Unassign asset from customer"""
        asset = await self.get_by_id(db, asset_id)
        if asset:
            asset.customer_id = None
            await db.flush()
            await db.refresh(asset)
        return asset


class AssetProfileService(BaseService[AssetProfile]):
    """Service for asset profile operations"""
    
    def __init__(self):
        super().__init__(AssetProfile)
    
    async def get_by_name(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        name: str
    ) -> Optional[AssetProfile]:
        """Get asset profile by name"""
        result = await db.execute(
            select(AssetProfile).where(
                AssetProfile.tenant_id == tenant_id,
                AssetProfile.name == name
            )
        )
        return result.scalar_one_or_none()
    
    async def get_default_profile(
        self,
        db: AsyncSession,
        tenant_id: UUID
    ) -> Optional[AssetProfile]:
        """Get default asset profile for tenant"""
        result = await db.execute(
            select(AssetProfile).where(
                AssetProfile.tenant_id == tenant_id,
                AssetProfile.is_default == True
            )
        )
        return result.scalar_one_or_none()
    
    async def get_profiles_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        page: int = 0,
        page_size: int = 20
    ) -> tuple[List[AssetProfile], int]:
        """Get paginated list of asset profiles by tenant"""
        query = select(AssetProfile).where(AssetProfile.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(AssetProfile).where(
            AssetProfile.tenant_id == tenant_id
        )
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        profiles = list(result.scalars().all())
        
        return profiles, total


# Create singleton instances
asset_service = AssetService()
asset_profile_service = AssetProfileService()
