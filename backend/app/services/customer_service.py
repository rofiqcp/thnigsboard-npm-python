"""
Customer Service
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate
from app.services.base_service import BaseService


class CustomerService(BaseService[Customer]):
    """Service for customer operations"""
    
    def __init__(self):
        super().__init__(Customer)
    
    async def get_by_title(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        title: str
    ) -> Optional[Customer]:
        """Get customer by title within tenant"""
        result = await db.execute(
            select(Customer).where(
                Customer.tenant_id == tenant_id,
                Customer.title == title
            )
        )
        return result.scalar_one_or_none()
    
    async def create_customer(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        customer_in: CustomerCreate
    ) -> Customer:
        """Create new customer"""
        customer = Customer(
            tenant_id=tenant_id,
            **customer_in.model_dump()
        )
        db.add(customer)
        await db.flush()
        await db.refresh(customer)
        return customer
    
    async def update_customer(
        self,
        db: AsyncSession,
        customer_id: UUID,
        customer_in: CustomerUpdate
    ) -> Optional[Customer]:
        """Update customer"""
        customer = await self.get_by_id(db, customer_id)
        if customer:
            update_data = customer_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(customer, key, value)
            await db.flush()
            await db.refresh(customer)
        return customer
    
    async def get_customers_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        page: int = 0,
        page_size: int = 20,
        text_search: Optional[str] = None
    ) -> tuple[List[Customer], int]:
        """Get paginated list of customers by tenant"""
        query = select(Customer).where(Customer.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(Customer).where(Customer.tenant_id == tenant_id)
        
        if text_search:
            search_filter = Customer.title.ilike(f"%{text_search}%")
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        customers = list(result.scalars().all())
        
        return customers, total
    
    async def get_public_customer(
        self,
        db: AsyncSession,
        tenant_id: UUID
    ) -> Optional[Customer]:
        """Get public customer for tenant"""
        result = await db.execute(
            select(Customer).where(
                Customer.tenant_id == tenant_id,
                Customer.is_public == True
            )
        )
        return result.scalar_one_or_none()


# Create singleton instance
customer_service = CustomerService()
