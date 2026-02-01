"""
MQTT Client for Device Communication
"""

import asyncio
import logging
import json
from typing import Dict, Any, Callable, Optional
from uuid import UUID

import paho.mqtt.client as mqtt
from paho.mqtt.client import MQTTMessage

from app.core.config import settings

logger = logging.getLogger(__name__)


class MQTTClient:
    """
    MQTT Client for IoT device communication.
    
    Handles:
    - Device telemetry ingestion (v1/devices/me/telemetry)
    - Device attributes (v1/devices/me/attributes)
    - RPC requests (v1/devices/me/rpc/request/+)
    - Device provisioning
    """
    
    def __init__(self):
        self._client: Optional[mqtt.Client] = None
        self._connected = False
        self._message_handlers: Dict[str, Callable] = {}
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        
        # Topic patterns (ThingsBoard compatible)
        self.TELEMETRY_TOPIC = "v1/devices/me/telemetry"
        self.ATTRIBUTES_TOPIC = "v1/devices/me/attributes"
        self.ATTRIBUTES_REQUEST_TOPIC = "v1/devices/me/attributes/request/+"
        self.RPC_REQUEST_TOPIC = "v1/devices/me/rpc/request/+"
        self.RPC_RESPONSE_TOPIC = "v1/devices/me/rpc/response/"
        self.CLAIM_TOPIC = "v1/devices/me/claim"
        self.PROVISION_TOPIC = "v1/provision/request"
    
    async def connect(self):
        """Connect to MQTT broker"""
        try:
            self._loop = asyncio.get_event_loop()
            
            self._client = mqtt.Client(
                callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                client_id=f"iot-platform-{settings.PROJECT_NAME}"
            )
            
            # Set callbacks
            self._client.on_connect = self._on_connect
            self._client.on_disconnect = self._on_disconnect
            self._client.on_message = self._on_message
            
            # Set authentication if configured
            if settings.MQTT_USERNAME:
                self._client.username_pw_set(
                    settings.MQTT_USERNAME,
                    settings.MQTT_PASSWORD
                )
            
            # Connect to broker
            self._client.connect(
                settings.MQTT_HOST,
                settings.MQTT_PORT,
                keepalive=60
            )
            
            # Start loop in background
            self._client.loop_start()
            
            logger.info(f"MQTT client connecting to {settings.MQTT_HOST}:{settings.MQTT_PORT}")
            
        except Exception as e:
            logger.error(f"Failed to connect to MQTT broker: {e}")
    
    async def disconnect(self):
        """Disconnect from MQTT broker"""
        if self._client:
            self._client.loop_stop()
            self._client.disconnect()
            self._connected = False
            logger.info("MQTT client disconnected")
    
    def _on_connect(self, client, userdata, flags, rc, properties):
        """Callback when connected to broker"""
        if rc == 0:
            self._connected = True
            logger.info("Connected to MQTT broker")
            
            # Subscribe to device topics
            self._subscribe_to_topics()
        else:
            logger.error(f"Failed to connect to MQTT broker: {rc}")
    
    def _on_disconnect(self, client, userdata, flags, rc, properties):
        """Callback when disconnected from broker"""
        self._connected = False
        logger.warning(f"Disconnected from MQTT broker: {rc}")
    
    def _on_message(self, client, userdata, msg: MQTTMessage):
        """Callback when message received"""
        try:
            topic = msg.topic
            payload = msg.payload.decode('utf-8')
            
            logger.debug(f"MQTT message received: {topic} - {payload[:100]}")
            
            # Parse topic to get device token
            device_token = self._extract_device_token(topic, client)
            
            # Dispatch to appropriate handler
            if self._loop:
                asyncio.run_coroutine_threadsafe(
                    self._handle_message(topic, payload, device_token),
                    self._loop
                )
                
        except Exception as e:
            logger.error(f"Error handling MQTT message: {e}")
    
    def _subscribe_to_topics(self):
        """Subscribe to device topics"""
        topics = [
            (self.TELEMETRY_TOPIC, 1),
            (self.ATTRIBUTES_TOPIC, 1),
            (self.ATTRIBUTES_REQUEST_TOPIC, 1),
            (self.RPC_REQUEST_TOPIC, 1),
            (self.CLAIM_TOPIC, 1),
            (self.PROVISION_TOPIC, 1),
        ]
        
        for topic, qos in topics:
            self._client.subscribe(topic.replace("+", "#"), qos)
            logger.info(f"Subscribed to {topic}")
    
    def _extract_device_token(self, topic: str, client) -> Optional[str]:
        """Extract device token from MQTT username or topic"""
        # In ThingsBoard, device token is used as MQTT username
        # This would be extracted from the client context
        return None
    
    async def _handle_message(
        self,
        topic: str,
        payload: str,
        device_token: Optional[str]
    ):
        """Handle incoming MQTT message"""
        try:
            data = json.loads(payload)
            
            if "telemetry" in topic.lower() or topic == self.TELEMETRY_TOPIC:
                await self._handle_telemetry(device_token, data)
            elif "attributes" in topic.lower():
                if "request" in topic:
                    await self._handle_attributes_request(device_token, topic, data)
                else:
                    await self._handle_attributes(device_token, data)
            elif "rpc" in topic.lower():
                if "request" in topic:
                    await self._handle_rpc_request(device_token, topic, data)
            elif "provision" in topic.lower():
                await self._handle_provision(data)
            elif "claim" in topic.lower():
                await self._handle_claim(device_token, data)
                
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON payload: {e}")
        except Exception as e:
            logger.error(f"Error handling message: {e}")
    
    async def _handle_telemetry(self, device_token: str, data: Dict[str, Any]):
        """Handle device telemetry"""
        logger.info(f"Telemetry from {device_token}: {data}")
        
        # Get device by token and process through rule engine
        # This would integrate with DeviceService and RuleEngine
        from app.core.database import async_session_maker
        from app.services.device_service import device_service
        from app.rule_engine.engine import rule_engine
        
        async with async_session_maker() as db:
            # Get device by access token
            device = await device_service.get_by_access_token(db, device_token)
            if device:
                # Process through rule engine
                await rule_engine.process_telemetry(
                    db, device.tenant_id, device.id, data
                )
    
    async def _handle_attributes(self, device_token: str, data: Dict[str, Any]):
        """Handle device attributes update"""
        logger.info(f"Attributes from {device_token}: {data}")
        
        from app.core.database import async_session_maker
        from app.services.device_service import device_service
        from app.services.telemetry_service import telemetry_service
        
        async with async_session_maker() as db:
            device = await device_service.get_by_access_token(db, device_token)
            if device:
                await telemetry_service.save_attributes(
                    db, device.id, "DEVICE", "CLIENT_SCOPE", data
                )
    
    async def _handle_attributes_request(
        self,
        device_token: str,
        topic: str,
        data: Dict[str, Any]
    ):
        """Handle device attributes request"""
        logger.info(f"Attributes request from {device_token}")
        
        # Extract request ID from topic
        request_id = topic.split("/")[-1]
        
        from app.core.database import async_session_maker
        from app.services.device_service import device_service
        from app.services.telemetry_service import telemetry_service
        
        async with async_session_maker() as db:
            device = await device_service.get_by_access_token(db, device_token)
            if device:
                keys = data.get("clientKeys", []) + data.get("sharedKeys", [])
                attributes = await telemetry_service.get_attributes(
                    db, device.id, "DEVICE", None, keys
                )
                
                # Send response
                response_topic = f"v1/devices/me/attributes/response/{request_id}"
                self.publish(response_topic, json.dumps(attributes))
    
    async def _handle_rpc_request(
        self,
        device_token: str,
        topic: str,
        data: Dict[str, Any]
    ):
        """Handle RPC request from device"""
        logger.info(f"RPC request from {device_token}: {data}")
        
        # Extract request ID from topic
        request_id = topic.split("/")[-1]
        
        # Process RPC - this would be handled by the platform
        method = data.get("method")
        params = data.get("params", {})
        
        # For now, just acknowledge
        response = {"result": "ok"}
        response_topic = f"{self.RPC_RESPONSE_TOPIC}{request_id}"
        self.publish(response_topic, json.dumps(response))
    
    async def _handle_provision(self, data: Dict[str, Any]):
        """Handle device provisioning request"""
        logger.info(f"Provision request: {data}")
        
        # Device provisioning logic
        device_name = data.get("deviceName")
        provision_key = data.get("provisionDeviceKey")
        provision_secret = data.get("provisionDeviceSecret")
        
        # Validate and create device
        # This would integrate with DeviceService
    
    async def _handle_claim(self, device_token: str, data: Dict[str, Any]):
        """Handle device claiming"""
        logger.info(f"Claim request from {device_token}")
        
        # Device claiming logic
    
    def publish(
        self,
        topic: str,
        payload: str,
        qos: int = 1,
        retain: bool = False
    ):
        """Publish message to topic"""
        if self._connected and self._client:
            self._client.publish(topic, payload, qos, retain)
            logger.debug(f"Published to {topic}")
    
    def send_rpc_request(
        self,
        device_token: str,
        request_id: int,
        method: str,
        params: Dict[str, Any]
    ):
        """Send RPC request to device"""
        topic = f"v1/devices/{device_token}/rpc/request/{request_id}"
        payload = json.dumps({"method": method, "params": params})
        self.publish(topic, payload)
    
    def send_attributes_update(
        self,
        device_token: str,
        attributes: Dict[str, Any]
    ):
        """Send shared attributes update to device"""
        topic = f"v1/devices/{device_token}/attributes"
        self.publish(topic, json.dumps(attributes))
    
    @property
    def is_connected(self) -> bool:
        """Check if connected to broker"""
        return self._connected


# Global MQTT client instance
mqtt_client = MQTTClient()
