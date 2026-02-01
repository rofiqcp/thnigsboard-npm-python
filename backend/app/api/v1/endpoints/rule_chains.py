"""
Rule Chain API Endpoints
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload, SYS_ADMIN, TENANT_ADMIN
from app.schemas.rule_chain import (
    RuleChainCreate, RuleChainUpdate, RuleChainResponse, RuleChainData,
    RuleNodeCreate, RuleNodeResponse
)
from app.schemas.base import PageData
from app.services.rule_chain_service import rule_chain_service

router = APIRouter()


def get_tenant_id(current_user: TokenPayload) -> UUID:
    """Get tenant ID from current user"""
    if not current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID required"
        )
    return UUID(current_user.tenant_id)


@router.post("", response_model=RuleChainResponse)
async def create_rule_chain(
    rule_chain_in: RuleChainCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Create a new rule chain
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    tenant_id = get_tenant_id(current_user)
    rule_chain = await rule_chain_service.create_rule_chain(db, tenant_id, rule_chain_in)
    return RuleChainResponse.model_validate(rule_chain)


@router.get("/{rule_chain_id}", response_model=RuleChainData)
async def get_rule_chain(
    rule_chain_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get rule chain by ID with nodes
    """
    rule_chain = await rule_chain_service.get_with_nodes(db, rule_chain_id)
    if not rule_chain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule chain not found"
        )
    
    # Check permission
    if current_user.authority != SYS_ADMIN:
        if str(rule_chain.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    # Get connections
    connections = await rule_chain_service.get_node_connections(db, rule_chain_id)
    
    return RuleChainData(
        **RuleChainResponse.model_validate(rule_chain).model_dump(),
        nodes=[RuleNodeResponse.model_validate(n) for n in rule_chain.rule_nodes],
        connections=[{"id": c.id, "rule_chain_id": c.rule_chain_id, 
                     "from_node_id": c.from_node_id, "to_node_id": c.to_node_id,
                     "relation_type": c.relation_type} for c in connections]
    )


@router.put("/{rule_chain_id}", response_model=RuleChainResponse)
async def update_rule_chain(
    rule_chain_id: UUID,
    rule_chain_in: RuleChainUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Update rule chain
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    rule_chain = await rule_chain_service.get_by_id(db, rule_chain_id)
    if not rule_chain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule chain not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(rule_chain.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    rule_chain = await rule_chain_service.update_rule_chain(db, rule_chain_id, rule_chain_in)
    return RuleChainResponse.model_validate(rule_chain)


@router.delete("/{rule_chain_id}")
async def delete_rule_chain(
    rule_chain_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete rule chain
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    rule_chain = await rule_chain_service.get_by_id(db, rule_chain_id)
    if not rule_chain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule chain not found"
        )
    
    if current_user.authority == TENANT_ADMIN:
        if str(rule_chain.tenant_id) != current_user.tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    await rule_chain_service.delete(db, rule_chain_id)
    return {"message": "Rule chain deleted successfully"}


@router.get("", response_model=PageData[RuleChainResponse])
async def get_rule_chains(
    page: int = Query(default=0, ge=0),
    page_size: int = Query(default=20, ge=1, le=100),
    text_search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get paginated list of rule chains
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    tenant_id = get_tenant_id(current_user)
    rule_chains, total = await rule_chain_service.get_rule_chains_by_tenant(
        db, tenant_id, page, page_size, text_search
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return PageData(
        data=[RuleChainResponse.model_validate(r) for r in rule_chains],
        total_pages=total_pages,
        total_elements=total,
        has_next=page < total_pages - 1
    )


@router.post("/{rule_chain_id}/root")
async def set_root_rule_chain(
    rule_chain_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Set rule chain as root
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    tenant_id = get_tenant_id(current_user)
    rule_chain = await rule_chain_service.set_root_rule_chain(db, tenant_id, rule_chain_id)
    
    if not rule_chain:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule chain not found"
        )
    
    return RuleChainResponse.model_validate(rule_chain)


# Node endpoints
@router.post("/{rule_chain_id}/nodes", response_model=RuleNodeResponse)
async def add_rule_node(
    rule_chain_id: UUID,
    node_in: RuleNodeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Add node to rule chain
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    node = await rule_chain_service.add_node(db, rule_chain_id, node_in)
    return RuleNodeResponse.model_validate(node)


@router.delete("/nodes/{node_id}")
async def delete_rule_node(
    node_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete rule node
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    deleted = await rule_chain_service.delete_node(db, node_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )
    
    return {"message": "Node deleted successfully"}


# Connection endpoints
@router.post("/{rule_chain_id}/connections")
async def add_connection(
    rule_chain_id: UUID,
    from_node_id: UUID = Query(...),
    to_node_id: UUID = Query(...),
    relation_type: str = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Add connection between nodes
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    connection = await rule_chain_service.add_connection(
        db, rule_chain_id, from_node_id, to_node_id, relation_type
    )
    
    return {
        "id": connection.id,
        "rule_chain_id": connection.rule_chain_id,
        "from_node_id": connection.from_node_id,
        "to_node_id": connection.to_node_id,
        "relation_type": connection.relation_type
    }


@router.delete("/connections/{connection_id}")
async def delete_connection(
    connection_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete connection
    """
    if current_user.authority not in [SYS_ADMIN, TENANT_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    deleted = await rule_chain_service.delete_connection(db, connection_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Connection not found"
        )
    
    return {"message": "Connection deleted successfully"}
