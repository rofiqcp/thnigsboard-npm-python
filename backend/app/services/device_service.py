"""
Device Service
"""

from typing import List, Optional
from uuid import UUID, uuid4
import secrets
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.device import Device, DeviceCredentials, DeviceProfile, CredentialsType
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceCredentialsCreate
from app.services.base_service import BaseService


class DeviceService(BaseService[Device]):
    """Service for device operations"""
    
    def __init__(self):
        super().__init__(Device)
    
    async def get_by_name(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        name: str
    ) -> Optional[Device]:
        """Get device by name within tenant"""
        result = await db.execute(
            select(Device).where(
                Device.tenant_id == tenant_id,
                Device.name == name
            )
        )
        return result.scalar_one_or_none()
    
    async def get_with_credentials(
        self,
        db: AsyncSession,
        device_id: UUID
    ) -> Optional[Device]:
        """Get device with credentials loaded"""
        result = await db.execute(
            select(Device)
            .options(selectinload(Device.credentials))
            .where(Device.id == device_id)
        )
        return result.scalar_one_or_none()
    
    async def create_device(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        device_in: DeviceCreate
    ) -> Device:
        """Create new device with credentials"""
        # Create device
        device_data = device_in.model_dump(exclude={"credentials_type", "credentials_id"})
        device = Device(tenant_id=tenant_id, **device_data)
        db.add(device)
        await db.flush()
        
        # Create credentials
        credentials_id = device_in.credentials_id or secrets.token_urlsafe(20)
        credentials = DeviceCredentials(
            device_id=device.id,
            credentials_type=device_in.credentials_type,
            credentials_id=credentials_id
        )
        db.add(credentials)
        await db.flush()
        await db.refresh(device)
        
        return device
    
    async def update_device(
        self,
        db: AsyncSession,
        device_id: UUID,
        device_in: DeviceUpdate
    ) -> Optional[Device]:
        """Update device"""
        device = await self.get_by_id(db, device_id)
        if device:
            update_data = device_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(device, key, value)
            await db.flush()
            await db.refresh(device)
        return device
    
    async def get_devices_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        page: int = 0,
        page_size: int = 20,
        text_search: Optional[str] = None,
        device_type: Optional[str] = None
    ) -> tuple[List[Device], int]:
        """Get paginated list of devices by tenant"""
        query = select(Device).where(Device.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(Device).where(Device.tenant_id == tenant_id)
        
        if text_search:
            search_filter = Device.name.ilike(f"%{text_search}%")
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        if device_type:
            query = query.where(Device.type == device_type)
            count_query = count_query.where(Device.type == device_type)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        devices = list(result.scalars().all())
        
        return devices, total
    
    async def get_devices_by_customer(
        self,
        db: AsyncSession,
        customer_id: UUID,
        page: int = 0,
        page_size: int = 20
    ) -> tuple[List[Device], int]:
        """Get paginated list of devices by customer"""
        query = select(Device).where(Device.customer_id == customer_id)
        count_query = select(func.count()).select_from(Device).where(Device.customer_id == customer_id)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        devices = list(result.scalars().all())
        
        return devices, total
    
    async def assign_to_customer(
        self,
        db: AsyncSession,
        device_id: UUID,
        customer_id: UUID
    ) -> Optional[Device]:
        """Assign device to customer"""
        device = await self.get_by_id(db, device_id)
        if device:
            device.customer_id = customer_id
            await db.flush()
            await db.refresh(device)
        return device
    
    async def unassign_from_customer(
        self,
        db: AsyncSession,
        device_id: UUID
    ) -> Optional[Device]:
        """Unassign device from customer"""
        device = await self.get_by_id(db, device_id)
        if device:
            device.customer_id = None
            await db.flush()
            await db.refresh(device)
        return device
    
    async def get_device_credentials(
        self,
        db: AsyncSession,
        device_id: UUID
    ) -> Optional[DeviceCredentials]:
        """Get device credentials"""
        result = await db.execute(
            select(DeviceCredentials).where(DeviceCredentials.device_id == device_id)
        )
        return result.scalar_one_or_none()
    
    async def get_device_by_credentials(
        self,
        db: AsyncSession,
        credentials_id: str
    ) -> Optional[Device]:
        """Get device by credentials ID (access token)"""
        result = await db.execute(
            select(Device)
            .join(DeviceCredentials)
            .where(DeviceCredentials.credentials_id == credentials_id)
        )
        return result.scalar_one_or_none()
    
    async def update_credentials(
        self,
        db: AsyncSession,
        device_id: UUID,
        credentials_in: DeviceCredentialsCreate
    ) -> Optional[DeviceCredentials]:
        """Update device credentials"""
        credentials = await self.get_device_credentials(db, device_id)
        if credentials:
            credentials.credentials_type = credentials_in.credentials_type
            credentials.credentials_id = credentials_in.credentials_id
            credentials.credentials_value = credentials_in.credentials_value
            await db.flush()
            await db.refresh(credentials)
        return credentials


class DeviceProfileService(BaseService[DeviceProfile]):
    """Service for device profile operations"""
    
    def __init__(self):
        super().__init__(DeviceProfile)
    
    async def get_by_name(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        name: str
    ) -> Optional[DeviceProfile]:
        """Get device profile by name"""
        result = await db.execute(
            select(DeviceProfile).where(
                DeviceProfile.tenant_id == tenant_id,
                DeviceProfile.name == name
            )
        )
        return result.scalar_one_or_none()
    
    async def get_default_profile(
        self,
        db: AsyncSession,
        tenant_id: UUID
    ) -> Optional[DeviceProfile]:
        """Get default device profile for tenant"""
        result = await db.execute(
            select(DeviceProfile).where(
                DeviceProfile.tenant_id == tenant_id,
                DeviceProfile.is_default == True
            )
        )
        return result.scalar_one_or_none()
    
    async def get_profiles_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        page: int = 0,
        page_size: int = 20
    ) -> tuple[List[DeviceProfile], int]:
        """Get paginated list of device profiles by tenant"""
        query = select(DeviceProfile).where(DeviceProfile.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(DeviceProfile).where(
            DeviceProfile.tenant_id == tenant_id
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
device_service = DeviceService()
device_profile_service = DeviceProfileService()
