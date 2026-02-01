"""
Rule Chain Service
"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.rule_chain import RuleChain, RuleNode, RuleNodeConnection
from app.schemas.rule_chain import RuleChainCreate, RuleChainUpdate, RuleNodeCreate
from app.services.base_service import BaseService


class RuleChainService(BaseService[RuleChain]):
    """Service for rule chain operations"""
    
    def __init__(self):
        super().__init__(RuleChain)
    
    async def get_by_name(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        name: str
    ) -> Optional[RuleChain]:
        """Get rule chain by name"""
        result = await db.execute(
            select(RuleChain).where(
                RuleChain.tenant_id == tenant_id,
                RuleChain.name == name
            )
        )
        return result.scalar_one_or_none()
    
    async def get_with_nodes(
        self,
        db: AsyncSession,
        rule_chain_id: UUID
    ) -> Optional[RuleChain]:
        """Get rule chain with nodes loaded"""
        result = await db.execute(
            select(RuleChain)
            .options(selectinload(RuleChain.rule_nodes))
            .where(RuleChain.id == rule_chain_id)
        )
        return result.scalar_one_or_none()
    
    async def create_rule_chain(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        rule_chain_in: RuleChainCreate
    ) -> RuleChain:
        """Create new rule chain"""
        rule_chain_data = rule_chain_in.model_dump(exclude={"nodes", "connections"})
        rule_chain = RuleChain(tenant_id=tenant_id, **rule_chain_data)
        db.add(rule_chain)
        await db.flush()
        
        # Create nodes if provided
        node_id_map = {}
        if rule_chain_in.nodes:
            for i, node_in in enumerate(rule_chain_in.nodes):
                node = RuleNode(
                    rule_chain_id=rule_chain.id,
                    **node_in.model_dump()
                )
                db.add(node)
                await db.flush()
                node_id_map[i] = node.id
                
                # Set first node
                if i == 0:
                    rule_chain.first_rule_node_id = node.id
        
        # Create connections if provided
        if rule_chain_in.connections:
            for conn_in in rule_chain_in.connections:
                from_id = node_id_map.get(conn_in.from_node_id)
                to_id = node_id_map.get(conn_in.to_node_id)
                if from_id and to_id:
                    connection = RuleNodeConnection(
                        rule_chain_id=rule_chain.id,
                        from_node_id=from_id,
                        to_node_id=to_id,
                        relation_type=conn_in.relation_type
                    )
                    db.add(connection)
        
        await db.flush()
        await db.refresh(rule_chain)
        return rule_chain
    
    async def update_rule_chain(
        self,
        db: AsyncSession,
        rule_chain_id: UUID,
        rule_chain_in: RuleChainUpdate
    ) -> Optional[RuleChain]:
        """Update rule chain"""
        rule_chain = await self.get_by_id(db, rule_chain_id)
        if rule_chain:
            update_data = rule_chain_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(rule_chain, key, value)
            await db.flush()
            await db.refresh(rule_chain)
        return rule_chain
    
    async def get_rule_chains_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        page: int = 0,
        page_size: int = 20,
        text_search: Optional[str] = None
    ) -> tuple[List[RuleChain], int]:
        """Get paginated list of rule chains by tenant"""
        query = select(RuleChain).where(RuleChain.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(RuleChain).where(
            RuleChain.tenant_id == tenant_id
        )
        
        if text_search:
            search_filter = RuleChain.name.ilike(f"%{text_search}%")
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        rule_chains = list(result.scalars().all())
        
        return rule_chains, total
    
    async def get_root_rule_chain(
        self,
        db: AsyncSession,
        tenant_id: UUID
    ) -> Optional[RuleChain]:
        """Get root rule chain for tenant"""
        result = await db.execute(
            select(RuleChain).where(
                RuleChain.tenant_id == tenant_id,
                RuleChain.is_root == True
            )
        )
        return result.scalar_one_or_none()
    
    async def set_root_rule_chain(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        rule_chain_id: UUID
    ) -> Optional[RuleChain]:
        """Set rule chain as root"""
        # Unset current root
        result = await db.execute(
            select(RuleChain).where(
                RuleChain.tenant_id == tenant_id,
                RuleChain.is_root == True
            )
        )
        current_root = result.scalar_one_or_none()
        if current_root:
            current_root.is_root = False
        
        # Set new root
        rule_chain = await self.get_by_id(db, rule_chain_id)
        if rule_chain:
            rule_chain.is_root = True
            await db.flush()
            await db.refresh(rule_chain)
        return rule_chain
    
    # Node operations
    async def add_node(
        self,
        db: AsyncSession,
        rule_chain_id: UUID,
        node_in: RuleNodeCreate
    ) -> RuleNode:
        """Add node to rule chain"""
        node = RuleNode(
            rule_chain_id=rule_chain_id,
            **node_in.model_dump()
        )
        db.add(node)
        await db.flush()
        await db.refresh(node)
        return node
    
    async def update_node(
        self,
        db: AsyncSession,
        node_id: UUID,
        node_in: RuleNodeCreate
    ) -> Optional[RuleNode]:
        """Update node"""
        result = await db.execute(
            select(RuleNode).where(RuleNode.id == node_id)
        )
        node = result.scalar_one_or_none()
        
        if node:
            update_data = node_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                if value is not None:
                    setattr(node, key, value)
            await db.flush()
            await db.refresh(node)
        return node
    
    async def delete_node(
        self,
        db: AsyncSession,
        node_id: UUID
    ) -> bool:
        """Delete node"""
        result = await db.execute(
            select(RuleNode).where(RuleNode.id == node_id)
        )
        node = result.scalar_one_or_none()
        
        if node:
            await db.delete(node)
            await db.flush()
            return True
        return False
    
    async def get_node_connections(
        self,
        db: AsyncSession,
        rule_chain_id: UUID
    ) -> List[RuleNodeConnection]:
        """Get all connections for rule chain"""
        result = await db.execute(
            select(RuleNodeConnection).where(
                RuleNodeConnection.rule_chain_id == rule_chain_id
            )
        )
        return list(result.scalars().all())
    
    async def add_connection(
        self,
        db: AsyncSession,
        rule_chain_id: UUID,
        from_node_id: UUID,
        to_node_id: UUID,
        relation_type: str
    ) -> RuleNodeConnection:
        """Add connection between nodes"""
        connection = RuleNodeConnection(
            rule_chain_id=rule_chain_id,
            from_node_id=from_node_id,
            to_node_id=to_node_id,
            relation_type=relation_type
        )
        db.add(connection)
        await db.flush()
        await db.refresh(connection)
        return connection
    
    async def delete_connection(
        self,
        db: AsyncSession,
        connection_id: UUID
    ) -> bool:
        """Delete connection"""
        result = await db.execute(
            select(RuleNodeConnection).where(RuleNodeConnection.id == connection_id)
        )
        connection = result.scalar_one_or_none()
        
        if connection:
            await db.delete(connection)
            await db.flush()
            return True
        return False


# Create singleton instance
rule_chain_service = RuleChainService()
