"""
Rule Engine Background Tasks
"""

import logging
from typing import Dict, Any
from uuid import UUID

from app.celery_app import celery_app
from app.core.database import async_session_maker

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def process_message_async(
    self,
    tenant_id: str,
    message_data: Dict[str, Any]
):
    """
    Process a rule engine message asynchronously.
    
    Args:
        tenant_id: Tenant UUID string
        message_data: Message data dictionary
    """
    import asyncio
    
    async def _process():
        from app.rule_engine.engine import rule_engine
        from app.rule_engine.message import RuleEngineMessage
        
        async with async_session_maker() as db:
            message = RuleEngineMessage.from_dict(message_data)
            result = await rule_engine.process_message(db, UUID(tenant_id), message)
            
            logger.info(f"Processed rule engine message: {result.get('status')}")
            return result
    
    try:
        return asyncio.run(_process())
    except Exception as e:
        logger.error(f"Error processing rule engine message: {e}")
        raise self.retry(exc=e, countdown=5)


@celery_app.task(bind=True, max_retries=3)
def execute_delayed_action(
    self,
    node_id: str,
    message_data: Dict[str, Any],
    delay_seconds: int = 0
):
    """
    Execute a delayed action from rule engine.
    
    Args:
        node_id: Rule node UUID string
        message_data: Message data dictionary
        delay_seconds: Delay before execution
    """
    import asyncio
    import time
    
    if delay_seconds > 0:
        time.sleep(delay_seconds)
    
    async def _execute():
        from app.rule_engine.message import RuleEngineMessage
        
        async with async_session_maker() as db:
            message = RuleEngineMessage.from_dict(message_data)
            
            # Get node and execute
            from sqlalchemy import select
            from app.models.rule_chain import RuleNode
            
            result = await db.execute(
                select(RuleNode).where(RuleNode.id == UUID(node_id))
            )
            node = result.scalar_one_or_none()
            
            if node:
                from app.rule_engine.nodes import get_node_executor
                executor = get_node_executor(node.node_type)
                result = await executor.execute(db, node, message)
                
                logger.info(f"Executed delayed action for node {node_id}")
                return result.relation_type
    
    try:
        return asyncio.run(_execute())
    except Exception as e:
        logger.error(f"Error executing delayed action: {e}")
        raise self.retry(exc=e, countdown=5)


@celery_app.task
def reload_rule_chains():
    """
    Reload all rule chains into cache.
    Called when rule chains are modified.
    """
    from app.rule_engine.engine import rule_engine
    
    rule_engine.clear_cache()
    logger.info("Rule chain cache cleared")


@celery_app.task(bind=True, max_retries=3)
def execute_external_action(
    self,
    action_type: str,
    action_config: Dict[str, Any],
    message_data: Dict[str, Any]
):
    """
    Execute an external action (REST API, MQTT, etc.)
    
    Args:
        action_type: Type of external action
        action_config: Action configuration
        message_data: Message data to send
    """
    import asyncio
    
    async def _execute():
        if action_type == "rest_api":
            await _send_rest_api(action_config, message_data)
        elif action_type == "mqtt":
            await _send_mqtt(action_config, message_data)
        elif action_type == "email":
            await _send_email(action_config, message_data)
        elif action_type == "sms":
            await _send_sms(action_config, message_data)
    
    async def _send_rest_api(config: Dict, data: Dict):
        import aiohttp
        
        url = config.get("url")
        method = config.get("method", "POST")
        headers = config.get("headers", {"Content-Type": "application/json"})
        
        async with aiohttp.ClientSession() as session:
            async with session.request(method, url, json=data, headers=headers) as response:
                logger.info(f"REST API response: {response.status}")
    
    async def _send_mqtt(config: Dict, data: Dict):
        import json
        from app.transport.mqtt_client import mqtt_client
        
        topic = config.get("topic")
        qos = config.get("qos", 1)
        
        mqtt_client.publish(topic, json.dumps(data), qos)
    
    async def _send_email(config: Dict, data: Dict):
        # Email sending implementation
        logger.info(f"Email would be sent to {config.get('to')}")
    
    async def _send_sms(config: Dict, data: Dict):
        # SMS sending implementation
        logger.info(f"SMS would be sent to {config.get('phone')}")
    
    try:
        asyncio.run(_execute())
    except Exception as e:
        logger.error(f"Error executing external action: {e}")
        raise self.retry(exc=e, countdown=10)
