"""
Rule Engine Message Types
"""

from enum import Enum
from typing import Dict, Any, Optional
from uuid import UUID, uuid4
from datetime import datetime
from dataclasses import dataclass, field


class MessageType(str, Enum):
    """Types of messages processed by rule engine"""
    POST_TELEMETRY = "POST_TELEMETRY_REQUEST"
    POST_ATTRIBUTES = "POST_ATTRIBUTES_REQUEST"
    GET_ATTRIBUTES = "GET_ATTRIBUTES_REQUEST"
    RPC_REQUEST = "RPC_REQUEST"
    RPC_RESPONSE = "RPC_RESPONSE"
    CONNECT = "CONNECT_EVENT"
    DISCONNECT = "DISCONNECT_EVENT"
    ACTIVITY = "ACTIVITY_EVENT"
    INACTIVITY = "INACTIVITY_EVENT"
    ALARM = "ALARM_EVENT"
    ENTITY_CREATED = "ENTITY_CREATED"
    ENTITY_UPDATED = "ENTITY_UPDATED"
    ENTITY_DELETED = "ENTITY_DELETED"
    RELATION_ADDED = "RELATION_ADD_OR_UPDATE"
    RELATION_DELETED = "RELATION_DELETED"


@dataclass
class RuleEngineMessage:
    """
    Message structure for rule engine processing.
    
    Similar to ThingsBoard's TbMsg class.
    """
    id: UUID = field(default_factory=uuid4)
    message_type: MessageType = MessageType.POST_TELEMETRY
    originator_id: Optional[UUID] = None
    originator_type: str = "DEVICE"
    metadata: Dict[str, Any] = field(default_factory=dict)
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def copy(self) -> "RuleEngineMessage":
        """Create a copy of the message"""
        return RuleEngineMessage(
            id=uuid4(),
            message_type=self.message_type,
            originator_id=self.originator_id,
            originator_type=self.originator_type,
            metadata=self.metadata.copy(),
            data=self.data.copy(),
            timestamp=self.timestamp
        )
    
    def with_data(self, data: Dict[str, Any]) -> "RuleEngineMessage":
        """Create a copy with new data"""
        msg = self.copy()
        msg.data = data
        return msg
    
    def with_metadata(self, metadata: Dict[str, Any]) -> "RuleEngineMessage":
        """Create a copy with additional metadata"""
        msg = self.copy()
        msg.metadata.update(metadata)
        return msg
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": str(self.id),
            "message_type": self.message_type.value,
            "originator_id": str(self.originator_id) if self.originator_id else None,
            "originator_type": self.originator_type,
            "metadata": self.metadata,
            "data": self.data,
            "timestamp": self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RuleEngineMessage":
        """Create from dictionary"""
        return cls(
            id=UUID(data["id"]) if data.get("id") else uuid4(),
            message_type=MessageType(data.get("message_type", MessageType.POST_TELEMETRY.value)),
            originator_id=UUID(data["originator_id"]) if data.get("originator_id") else None,
            originator_type=data.get("originator_type", "DEVICE"),
            metadata=data.get("metadata", {}),
            data=data.get("data", {}),
            timestamp=datetime.fromisoformat(data["timestamp"]) if data.get("timestamp") else datetime.utcnow()
        )
    
    @classmethod
    def create_telemetry_message(
        cls,
        device_id: UUID,
        telemetry: Dict[str, Any]
    ) -> "RuleEngineMessage":
        """Create a telemetry message"""
        return cls(
            message_type=MessageType.POST_TELEMETRY,
            originator_id=device_id,
            originator_type="DEVICE",
            data=telemetry,
            metadata={"device_id": str(device_id), "ts": datetime.utcnow().timestamp() * 1000}
        )
    
    @classmethod
    def create_attributes_message(
        cls,
        device_id: UUID,
        attributes: Dict[str, Any],
        scope: str = "CLIENT_SCOPE"
    ) -> "RuleEngineMessage":
        """Create an attributes message"""
        return cls(
            message_type=MessageType.POST_ATTRIBUTES,
            originator_id=device_id,
            originator_type="DEVICE",
            data=attributes,
            metadata={"device_id": str(device_id), "scope": scope}
        )
    
    @classmethod
    def create_event_message(
        cls,
        device_id: UUID,
        event_type: MessageType,
        event_data: Dict[str, Any]
    ) -> "RuleEngineMessage":
        """Create a device event message"""
        return cls(
            message_type=event_type,
            originator_id=device_id,
            originator_type="DEVICE",
            data=event_data,
            metadata={"device_id": str(device_id)}
        )


@dataclass
class NodeExecutionResult:
    """Result of node execution"""
    message: RuleEngineMessage
    relation_type: str = "Success"  # Success, Failure, True, False, etc.
    error: Optional[str] = None
    
    @classmethod
    def success(cls, message: RuleEngineMessage) -> "NodeExecutionResult":
        return cls(message=message, relation_type="Success")
    
    @classmethod
    def failure(cls, message: RuleEngineMessage, error: str = None) -> "NodeExecutionResult":
        return cls(message=message, relation_type="Failure", error=error)
    
    @classmethod
    def true_result(cls, message: RuleEngineMessage) -> "NodeExecutionResult":
        return cls(message=message, relation_type="True")
    
    @classmethod
    def false_result(cls, message: RuleEngineMessage) -> "NodeExecutionResult":
        return cls(message=message, relation_type="False")
