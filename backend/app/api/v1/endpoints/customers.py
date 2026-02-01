"""
Customer API Endpoints
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload, SYS_ADMIN, TENANT_ADMIN
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from app.schemas.base import PageData
from app.services.customer_service import customer_service

router = APIRouter()


def get_tenant_id(current_user: TokenPayload) -> UUID:
    """Get tenant ID from current user"""
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )
    return UUID(current_user.tenant_id)


@router.post("", response_model=CustomerResponse)
async def create_customer(
    customer_in: CustomerCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Create a new customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    tenant_id = get_tenant_id(current_user)
    
    # Check if customer with same title exists
    existing = await customer_service.get_by_title(db, tenant_id, customer_in.title)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Customer with this title already exists"
        )
    
    customer = await customer_service.create_customer(db, tenant_id, customer_in)
    return CustomerResponse.model_validate(customer)


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get customer by ID
    """
    customer = await customer_service.get_by_id(db, customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # Check permission
    if current_user.authority == SYS_ADMIN:
        pass
    elif current_user.authority == TENANT_ADMIN:
        if str(customer.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    else:
        if str(customer_id) != current_user.customer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return CustomerResponse.model_validate(customer)


@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: UUID,
    customer_in: CustomerUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Update customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    customer = await customer_service.get_by_id(db, customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(customer.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    customer = await customer_service.update_customer(db, customer_id, customer_in)
    return CustomerResponse.model_validate(customer)


@router.delete("/{customer_id}")
async def delete_customer(
    customer_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete customer
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    customer = await customer_service.get_by_id(db, customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(customer.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    await customer_service.delete(db, customer_id)
    return {"message": "Customer deleted successfully"}


@router.get("", response_model=PageData[CustomerResponse])
async def get_customers(
    page: int = Query(default=0, ge=0),
    page_size: int = Query(default=20, ge=1, le=100),
    text_search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get paginated list of customers
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    tenant_id = get_tenant_id(current_user)
    customers, total = await customer_service.get_customers_by_tenant(
        db, tenant_id, page, page_size, text_search
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PageData(
        data=[CustomerResponse.model_validate(c) for c in customers],
        total_pages=total_pages,
        total_elements=total,
        has_next=page < total_pages - 1
    )
