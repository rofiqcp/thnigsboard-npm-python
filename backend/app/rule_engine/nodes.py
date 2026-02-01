"""
Rule Engine Nodes
"""

import logging
import json
import re
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.rule_engine.message import RuleEngineMessage, NodeExecutionResult, MessageType

logger = logging.getLogger(__name__)


class RuleNodeExecutor(ABC):
    """Base class for all rule node executors"""
    
    @abstractmethod
    async def execute(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage
    ) -> NodeExecutionResult:
        """Execute the node logic"""
        pass


class FilterNode(RuleNodeExecutor):
    """
    Filter node - checks condition and routes message.
    
    Returns True/False based on configured condition.
    """
    
    async def execute(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage
    ) -> NodeExecutionResult:
        try:
            config = node.configuration or {}
            
            # Get filter script/condition
            condition = config.get("condition", "return true;")
            condition_type = config.get("conditionType", "js")
            
            if condition_type == "js":
                # Simple JavaScript-like evaluation
                result = self._evaluate_condition(condition, message)
            else:
                # Key-value based filter
                key = config.get("key")
                operator = config.get("operator", "eq")
                value = config.get("value")
                
                result = self._evaluate_key_value(message.data, key, operator, value)
            
            if result:
                return NodeExecutionResult.true_result(message)
            else:
                return NodeExecutionResult.false_result(message)
                
        except Exception as e:
            logger.error(f"Filter node error: {e}")
            return NodeExecutionResult.failure(message, str(e))
    
    def _evaluate_condition(self, condition: str, message: RuleEngineMessage) -> bool:
        """Evaluate a simple condition expression"""
        try:
            # Very basic expression evaluation
            # In production, use a proper JS engine or expression parser
            
            # Replace message references
            expr = condition.replace("msg.", "data.")
            expr = expr.replace("metadata.", "meta.")
            
            data = message.data
            meta = message.metadata
            
            # Simple evaluations
            if "return true" in condition.lower():
                return True
            if "return false" in condition.lower():
                return False
            
            # Try to evaluate simple comparisons
            # This is very simplified - real implementation would use a proper parser
            return True
        except:
            return True
    
    def _evaluate_key_value(
        self,
        data: Dict,
        key: str,
        operator: str,
        value: Any
    ) -> bool:
        """Evaluate key-value based condition"""
        if not key or key not in data:
            return False
        
        data_value = data[key]
        
        if operator == "eq":
            return data_value == value
        elif operator == "ne":
            return data_value != value
        elif operator == "gt":
            return float(data_value) > float(value)
        elif operator == "ge":
            return float(data_value) >= float(value)
        elif operator == "lt":
            return float(data_value) < float(value)
        elif operator == "le":
            return float(data_value) <= float(value)
        elif operator == "contains":
            return str(value) in str(data_value)
        elif operator == "startswith":
            return str(data_value).startswith(str(value))
        elif operator == "endswith":
            return str(data_value).endswith(str(value))
        elif operator == "regex":
            return bool(re.match(str(value), str(data_value)))
        else:
            return False


class TransformNode(RuleNodeExecutor):
    """
    Transform node - modifies message data/metadata.
    
    Supports field mapping, calculations, and data enrichment.
    """
    
    async def execute(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage
    ) -> NodeExecutionResult:
        try:
            config = node.configuration or {}
            transform_type = config.get("transformType", "script")
            
            if transform_type == "script":
                new_data = self._transform_with_script(
                    config.get("script", "return msg;"),
                    message
                )
            elif transform_type == "rename":
                new_data = self._rename_keys(message.data, config.get("renameMap", {}))
            elif transform_type == "add":
                new_data = message.data.copy()
                new_data.update(config.get("addFields", {}))
            elif transform_type == "remove":
                new_data = self._remove_keys(message.data, config.get("removeKeys", []))
            elif transform_type == "calculate":
                new_data = self._calculate_fields(message.data, config.get("calculations", []))
            else:
                new_data = message.data
            
            new_message = message.with_data(new_data)
            return NodeExecutionResult.success(new_message)
            
        except Exception as e:
            logger.error(f"Transform node error: {e}")
            return NodeExecutionResult.failure(message, str(e))
    
    def _transform_with_script(
        self,
        script: str,
        message: RuleEngineMessage
    ) -> Dict[str, Any]:
        """Apply transformation script"""
        # Simplified - in production use proper script engine
        if "return msg" in script:
            return message.data
        return message.data
    
    def _rename_keys(self, data: Dict, rename_map: Dict[str, str]) -> Dict[str, Any]:
        """Rename keys in data"""
        result = {}
        for key, value in data.items():
            new_key = rename_map.get(key, key)
            result[new_key] = value
        return result
    
    def _remove_keys(self, data: Dict, keys: List[str]) -> Dict[str, Any]:
        """Remove keys from data"""
        return {k: v for k, v in data.items() if k not in keys}
    
    def _calculate_fields(
        self,
        data: Dict,
        calculations: List[Dict]
    ) -> Dict[str, Any]:
        """Perform calculations on fields"""
        result = data.copy()
        
        for calc in calculations:
            output = calc.get("output")
            operation = calc.get("operation")
            operands = calc.get("operands", [])
            
            if not output or not operation:
                continue
            
            values = [data.get(op, op) for op in operands]
            
            try:
                if operation == "add":
                    result[output] = sum(float(v) for v in values)
                elif operation == "subtract":
                    result[output] = float(values[0]) - sum(float(v) for v in values[1:])
                elif operation == "multiply":
                    r = 1
                    for v in values:
                        r *= float(v)
                    result[output] = r
                elif operation == "divide":
                    result[output] = float(values[0]) / float(values[1]) if float(values[1]) != 0 else 0
                elif operation == "avg":
                    result[output] = sum(float(v) for v in values) / len(values)
                elif operation == "min":
                    result[output] = min(float(v) for v in values)
                elif operation == "max":
                    result[output] = max(float(v) for v in values)
            except (ValueError, TypeError, IndexError):
                pass
        
        return result


class SwitchNode(RuleNodeExecutor):
    """
    Switch node - routes messages based on conditions.
    
    Evaluates multiple conditions and outputs to different paths.
    """
    
    async def execute(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage
    ) -> NodeExecutionResult:
        try:
            config = node.configuration or {}
            cases = config.get("cases", [])
            default_relation = config.get("defaultRelation", "Other")
            
            for case in cases:
                condition = case.get("condition", {})
                relation = case.get("relation", "Default")
                
                if self._evaluate_case(message, condition):
                    return NodeExecutionResult(message=message, relation_type=relation)
            
            # No case matched - use default
            return NodeExecutionResult(message=message, relation_type=default_relation)
            
        except Exception as e:
            logger.error(f"Switch node error: {e}")
            return NodeExecutionResult.failure(message, str(e))
    
    def _evaluate_case(self, message: RuleEngineMessage, condition: Dict) -> bool:
        """Evaluate a single case condition"""
        condition_type = condition.get("type", "key")
        
        if condition_type == "key":
            key = condition.get("key")
            return key in message.data
        elif condition_type == "value":
            key = condition.get("key")
            operator = condition.get("operator", "eq")
            value = condition.get("value")
            return FilterNode()._evaluate_key_value(message.data, key, operator, value)
        elif condition_type == "messageType":
            return message.message_type.value == condition.get("messageType")
        else:
            return False


class ActionNode(RuleNodeExecutor):
    """
    Action node - performs actions like saving data, sending notifications.
    
    Types: save_timeseries, save_attributes, create_alarm, send_notification, etc.
    """
    
    async def execute(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage
    ) -> NodeExecutionResult:
        try:
            config = node.configuration or {}
            action_type = config.get("actionType", "log")
            
            if action_type == "save_timeseries":
                await self._save_timeseries(db, message, config)
            elif action_type == "save_attributes":
                await self._save_attributes(db, message, config)
            elif action_type == "create_alarm":
                await self._create_alarm(db, message, config)
            elif action_type == "clear_alarm":
                await self._clear_alarm(db, message, config)
            elif action_type == "send_rest_api":
                await self._send_rest_api(message, config)
            elif action_type == "send_mqtt":
                await self._send_mqtt(message, config)
            elif action_type == "log":
                logger.info(f"Rule Engine Log: {message.data}")
            elif action_type == "delay":
                import asyncio
                delay_ms = config.get("delay", 1000)
                await asyncio.sleep(delay_ms / 1000)
            
            return NodeExecutionResult.success(message)
            
        except Exception as e:
            logger.error(f"Action node error: {e}")
            return NodeExecutionResult.failure(message, str(e))
    
    async def _save_timeseries(
        self,
        db: AsyncSession,
        message: RuleEngineMessage,
        config: Dict
    ):
        """Save telemetry data"""
        from app.services.telemetry_service import telemetry_service
        from app.schemas.telemetry import TelemetryRequest
        
        if message.originator_id:
            request = TelemetryRequest(values=message.data)
            await telemetry_service.save_telemetry(db, message.originator_id, request)
    
    async def _save_attributes(
        self,
        db: AsyncSession,
        message: RuleEngineMessage,
        config: Dict
    ):
        """Save attributes"""
        from app.services.telemetry_service import telemetry_service
        
        if message.originator_id:
            scope = config.get("scope", "SERVER_SCOPE")
            await telemetry_service.save_attributes(
                db,
                message.originator_id,
                message.originator_type,
                scope,
                message.data
            )
    
    async def _create_alarm(
        self,
        db: AsyncSession,
        message: RuleEngineMessage,
        config: Dict
    ):
        """Create an alarm"""
        from app.services.alarm_service import alarm_service
        from app.schemas.alarm import AlarmCreate
        from app.models.alarm import AlarmSeverity
        
        if message.originator_id:
            alarm_data = AlarmCreate(
                alarm_type=config.get("alarmType", "General"),
                originator_id=message.originator_id,
                originator_type=message.originator_type,
                severity=AlarmSeverity(config.get("severity", "WARNING")),
                details=config.get("details", {})
            )
            # Note: tenant_id would need to be passed from the message context
    
    async def _clear_alarm(
        self,
        db: AsyncSession,
        message: RuleEngineMessage,
        config: Dict
    ):
        """Clear an alarm"""
        from app.services.alarm_service import alarm_service
        
        alarm_type = config.get("alarmType")
        if message.originator_id and alarm_type:
            await alarm_service.clear_alarm_by_originator(
                db,
                message.originator_id,
                message.originator_type,
                alarm_type
            )
    
    async def _send_rest_api(self, message: RuleEngineMessage, config: Dict):
        """Send REST API request"""
        import aiohttp
        
        url = config.get("url")
        method = config.get("method", "POST")
        headers = config.get("headers", {})
        
        if not url:
            return
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.request(
                    method,
                    url,
                    json=message.data,
                    headers=headers
                ) as response:
                    logger.info(f"REST API response: {response.status}")
            except Exception as e:
                logger.error(f"REST API error: {e}")
    
    async def _send_mqtt(self, message: RuleEngineMessage, config: Dict):
        """Send MQTT message"""
        # This would integrate with the MQTT transport module
        topic = config.get("topic")
        qos = config.get("qos", 0)
        
        if not topic:
            return
        
        logger.info(f"MQTT publish to {topic}: {message.data}")


class AlarmNode(RuleNodeExecutor):
    """
    Alarm node - specifically for creating/clearing alarms.
    
    More specialized than generic action node for alarm handling.
    """
    
    async def execute(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage
    ) -> NodeExecutionResult:
        try:
            config = node.configuration or {}
            
            alarm_type = config.get("alarmType", "General")
            severity = config.get("severity", "WARNING")
            propagate = config.get("propagate", False)
            
            # Determine if we should create or clear alarm
            # based on the message and configuration
            create_condition = config.get("createCondition", {})
            clear_condition = config.get("clearCondition", {})
            
            should_create = self._evaluate_alarm_condition(message, create_condition)
            should_clear = self._evaluate_alarm_condition(message, clear_condition)
            
            if should_clear:
                await self._clear_alarm(db, message, alarm_type)
                return NodeExecutionResult(message=message, relation_type="Cleared")
            elif should_create:
                await self._create_alarm(db, message, alarm_type, severity)
                return NodeExecutionResult(message=message, relation_type="Created")
            else:
                return NodeExecutionResult.success(message)
                
        except Exception as e:
            logger.error(f"Alarm node error: {e}")
            return NodeExecutionResult.failure(message, str(e))
    
    def _evaluate_alarm_condition(
        self,
        message: RuleEngineMessage,
        condition: Dict
    ) -> bool:
        """Evaluate alarm condition"""
        if not condition:
            return False
        
        key = condition.get("key")
        operator = condition.get("operator", "gt")
        threshold = condition.get("threshold")
        
        if not key or threshold is None:
            return False
        
        return FilterNode()._evaluate_key_value(message.data, key, operator, threshold)
    
    async def _create_alarm(
        self,
        db: AsyncSession,
        message: RuleEngineMessage,
        alarm_type: str,
        severity: str
    ):
        """Create alarm"""
        logger.info(f"Creating alarm: type={alarm_type}, severity={severity}, originator={message.originator_id}")
    
    async def _clear_alarm(
        self,
        db: AsyncSession,
        message: RuleEngineMessage,
        alarm_type: str
    ):
        """Clear alarm"""
        logger.info(f"Clearing alarm: type={alarm_type}, originator={message.originator_id}")


class MessageTypeFilterNode(RuleNodeExecutor):
    """Filter messages by message type"""
    
    async def execute(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage
    ) -> NodeExecutionResult:
        config = node.configuration or {}
        allowed_types = config.get("messageTypes", [])
        
        if not allowed_types:
            return NodeExecutionResult.true_result(message)
        
        if message.message_type.value in allowed_types:
            return NodeExecutionResult.true_result(message)
        
        return NodeExecutionResult.false_result(message)


class OriginatorFilterNode(RuleNodeExecutor):
    """Filter messages by originator type or ID"""
    
    async def execute(
        self,
        db: AsyncSession,
        node: Any,
        message: RuleEngineMessage
    ) -> NodeExecutionResult:
        config = node.configuration or {}
        allowed_types = config.get("originatorTypes", [])
        allowed_ids = config.get("originatorIds", [])
        
        type_match = not allowed_types or message.originator_type in allowed_types
        id_match = not allowed_ids or str(message.originator_id) in allowed_ids
        
        if type_match and id_match:
            return NodeExecutionResult.true_result(message)
        
        return NodeExecutionResult.false_result(message)


# Node type registry
NODE_TYPES: Dict[str, type] = {
    "filter": FilterNode,
    "transform": TransformNode,
    "switch": SwitchNode,
    "action": ActionNode,
    "alarm": AlarmNode,
    "message_type_filter": MessageTypeFilterNode,
    "originator_filter": OriginatorFilterNode,
    # Add more node types as needed
}


def get_node_executor(node_type: str) -> RuleNodeExecutor:
    """Get node executor by type"""
    executor_class = NODE_TYPES.get(node_type.lower(), ActionNode)
    return executor_class()
