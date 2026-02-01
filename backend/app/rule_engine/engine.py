"""
Rule Engine Core
"""

import logging
from typing import Dict, Any, Optional, List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.rule_chain_service import rule_chain_service
from app.rule_engine.nodes import RuleNodeExecutor, get_node_executor
from app.rule_engine.message import RuleEngineMessage, MessageType

logger = logging.getLogger(__name__)


class RuleEngine:
    """
    Rule Engine for processing IoT messages through rule chains.
    
    Mimics ThingsBoard's rule engine with:
    - Message processing through node chains
    - Node types: Filter, Transform, Action, Switch, Alarm
    - Connection-based message routing
    """
    
    def __init__(self):
        self._node_cache: Dict[UUID, RuleNodeExecutor] = {}
        self._rule_chain_cache: Dict[UUID, Any] = {}
    
    async def process_message(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        message: RuleEngineMessage
    ) -> Dict[str, Any]:
        """
        Process a message through the tenant's root rule chain.
        
        Args:
            db: Database session
            tenant_id: Tenant ID
            message: Message to process
            
        Returns:
            Processing result
        """
        try:
            # Get root rule chain for tenant
            rule_chain = await rule_chain_service.get_root_rule_chain(db, tenant_id)
            if not rule_chain:
                logger.warning(f"No root rule chain for tenant {tenant_id}")
                return {"status": "no_rule_chain", "message_id": str(message.id)}
            
            # Process through rule chain
            return await self._process_rule_chain(db, rule_chain.id, message)
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return {"status": "error", "error": str(e), "message_id": str(message.id)}
    
    async def _process_rule_chain(
        self,
        db: AsyncSession,
        rule_chain_id: UUID,
        message: RuleEngineMessage
    ) -> Dict[str, Any]:
        """Process message through a specific rule chain"""
        # Get rule chain with nodes
        rule_chain = await rule_chain_service.get_with_nodes(db, rule_chain_id)
        if not rule_chain:
            return {"status": "rule_chain_not_found"}
        
        # Find first node
        first_node = await rule_chain_service.get_first_node(db, rule_chain_id)
        if not first_node:
            logger.warning(f"No first node in rule chain {rule_chain_id}")
            return {"status": "no_first_node"}
        
        # Get connections
        connections = await rule_chain_service.get_node_connections(db, rule_chain_id)
        
        # Build connection map
        connection_map: Dict[UUID, List[Dict]] = {}
        for conn in connections:
            if conn.from_node_id not in connection_map:
                connection_map[conn.from_node_id] = []
            connection_map[conn.from_node_id].append({
                "to_node_id": conn.to_node_id,
                "relation_type": conn.relation_type
            })
        
        # Build node map
        node_map = {node.id: node for node in rule_chain.rule_nodes}
        
        # Process starting from first node
        return await self._process_node(
            db, first_node, message, connection_map, node_map
        )
    
    async def _process_node(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage,
        connection_map: Dict[UUID, List[Dict]],
        node_map: Dict[UUID, Any],
        depth: int = 0
    ) -> Dict[str, Any]:
        """Process message through a single node and its connections"""
        if depth > 100:
            logger.error("Max rule chain depth exceeded")
            return {"status": "max_depth_exceeded"}
        
        try:
            # Get node executor
            executor = get_node_executor(node.node_type)
            
            # Execute node
            result = await executor.execute(db, node, message)
            
            logger.debug(f"Node {node.name} ({node.node_type}) result: {result.relation_type}")
            
            # Find next nodes based on result relation type
            next_connections = connection_map.get(node.id, [])
            next_nodes = [
                node_map[conn["to_node_id"]]
                for conn in next_connections
                if conn["relation_type"] == result.relation_type
            ]
            
            # Process next nodes
            results = []
            for next_node in next_nodes:
                next_result = await self._process_node(
                    db,
                    next_node,
                    result.message,
                    connection_map,
                    node_map,
                    depth + 1
                )
                results.append(next_result)
            
            return {
                "status": "processed",
                "node_id": str(node.id),
                "relation_type": result.relation_type,
                "next_results": results
            }
            
        except Exception as e:
            logger.error(f"Error processing node {node.id}: {e}")
            return {"status": "error", "node_id": str(node.id), "error": str(e)}
    
    async def process_telemetry(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        device_id: UUID,
        telemetry: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Process telemetry data through rule engine.
        
        Args:
            db: Database session
            tenant_id: Tenant ID
            device_id: Device ID
            telemetry: Telemetry data
            
        Returns:
            Processing result
        """
        message = RuleEngineMessage.create_telemetry_message(
            device_id=device_id,
            telemetry=telemetry
        )
        return await self.process_message(db, tenant_id, message)
    
    async def process_device_event(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        device_id: UUID,
        event_type: str,
        event_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Process device lifecycle event through rule engine.
        
        Args:
            db: Database session
            tenant_id: Tenant ID
            device_id: Device ID
            event_type: Event type (connect, disconnect, etc.)
            event_data: Event data
            
        Returns:
            Processing result
        """
        if event_type == "connect":
            message_type = MessageType.CONNECT
        elif event_type == "disconnect":
            message_type = MessageType.DISCONNECT
        elif event_type == "inactivity":
            message_type = MessageType.INACTIVITY
        else:
            message_type = MessageType.ACTIVITY
        
        message = RuleEngineMessage.create_event_message(
            device_id=device_id,
            event_type=message_type,
            event_data=event_data
        )
        return await self.process_message(db, tenant_id, message)
    
    def clear_cache(self):
        """Clear all caches"""
        self._node_cache.clear()
        self._rule_chain_cache.clear()


# Global rule engine instance
rule_engine = RuleEngine()
