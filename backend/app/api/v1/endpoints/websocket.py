"""
WebSocket Endpoints for Real-time Communication
"""

import json
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from uuid import UUID

from app.core.security import verify_token


router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections"""
    
    def __init__(self):
        # Device subscriptions: {device_id: {websocket1, websocket2, ...}}
        self.device_subscriptions: Dict[str, Set[WebSocket]] = {}
        # Alarm subscriptions: {user_id: {websocket1, websocket2, ...}}
        self.alarm_subscriptions: Dict[str, Set[WebSocket]] = {}
        # All active connections
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
    
    async def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        # Remove from all device subscriptions
        for device_id in list(self.device_subscriptions.keys()):
            self.device_subscriptions[device_id].discard(websocket)
            if not self.device_subscriptions[device_id]:
                del self.device_subscriptions[device_id]
        # Remove from alarm subscriptions
        for user_id in list(self.alarm_subscriptions.keys()):
            self.alarm_subscriptions[user_id].discard(websocket)
            if not self.alarm_subscriptions[user_id]:
                del self.alarm_subscriptions[user_id]
    
    def subscribe_device(self, websocket: WebSocket, device_id: str):
        if device_id not in self.device_subscriptions:
            self.device_subscriptions[device_id] = set()
        self.device_subscriptions[device_id].add(websocket)
    
    def unsubscribe_device(self, websocket: WebSocket, device_id: str):
        if device_id in self.device_subscriptions:
            self.device_subscriptions[device_id].discard(websocket)
            if not self.device_subscriptions[device_id]:
                del self.device_subscriptions[device_id]
    
    def subscribe_alarms(self, websocket: WebSocket, user_id: str):
        if user_id not in self.alarm_subscriptions:
            self.alarm_subscriptions[user_id] = set()
        self.alarm_subscriptions[user_id].add(websocket)
    
    async def broadcast_telemetry(self, device_id: str, data: dict):
        """Broadcast telemetry data to all subscribers of a device"""
        if device_id in self.device_subscriptions:
            message = {
                "type": "telemetry",
                "deviceId": device_id,
                "data": data
            }
            disconnected = set()
            for websocket in self.device_subscriptions[device_id]:
                try:
                    await websocket.send_json(message)
                except Exception:
                    disconnected.add(websocket)
            # Clean up disconnected websockets
            for ws in disconnected:
                await self.disconnect(ws)
    
    async def broadcast_alarm(self, alarm: dict, user_ids: list = None):
        """Broadcast alarm to subscribers"""
        message = {
            "type": "alarm",
            "data": alarm
        }
        disconnected = set()
        
        if user_ids:
            for user_id in user_ids:
                if user_id in self.alarm_subscriptions:
                    for websocket in self.alarm_subscriptions[user_id]:
                        try:
                            await websocket.send_json(message)
                        except Exception:
                            disconnected.add(websocket)
        else:
            # Broadcast to all
            for websocket in self.active_connections:
                try:
                    await websocket.send_json(message)
                except Exception:
                    disconnected.add(websocket)
        
        for ws in disconnected:
            await self.disconnect(ws)
    
    async def send_to_user(self, user_id: str, message: dict):
        """Send message to a specific user's connections"""
        if user_id in self.alarm_subscriptions:
            disconnected = set()
            for websocket in self.alarm_subscriptions[user_id]:
                try:
                    await websocket.send_json(message)
                except Exception:
                    disconnected.add(websocket)
            for ws in disconnected:
                await self.disconnect(ws)


# Global connection manager
manager = ConnectionManager()


@router.websocket("/telemetry")
async def telemetry_websocket(
    websocket: WebSocket,
    token: str = Query(None)
):
    """
    WebSocket endpoint for real-time telemetry updates.
    
    Subscribe to device telemetry:
    {"cmd": "subscribe", "deviceIds": ["device-id-1", "device-id-2"]}
    
    Unsubscribe:
    {"cmd": "unsubscribe", "deviceIds": ["device-id-1"]}
    """
    # Verify token
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return
    
    try:
        payload = verify_token(token)
    except Exception:
        await websocket.close(code=4001, reason="Invalid token")
        return
    
    await manager.connect(websocket)
    
    try:
        while True:
            data = await websocket.receive_json()
            cmd = data.get("cmd")
            
            if cmd == "subscribe":
                device_ids = data.get("deviceIds", [])
                for device_id in device_ids:
                    manager.subscribe_device(websocket, device_id)
                await websocket.send_json({
                    "type": "subscribed",
                    "deviceIds": device_ids
                })
            
            elif cmd == "unsubscribe":
                device_ids = data.get("deviceIds", [])
                for device_id in device_ids:
                    manager.unsubscribe_device(websocket, device_id)
                await websocket.send_json({
                    "type": "unsubscribed",
                    "deviceIds": device_ids
                })
            
            elif cmd == "ping":
                await websocket.send_json({"type": "pong"})
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket)


@router.websocket("/alarms")
async def alarms_websocket(
    websocket: WebSocket,
    token: str = Query(None)
):
    """
    WebSocket endpoint for real-time alarm updates.
    """
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return
    
    try:
        payload = verify_token(token)
        user_id = payload.get("sub")
    except Exception:
        await websocket.close(code=4001, reason="Invalid token")
        return
    
    await manager.connect(websocket)
    manager.subscribe_alarms(websocket, user_id)
    
    try:
        while True:
            data = await websocket.receive_json()
            cmd = data.get("cmd")
            
            if cmd == "ping":
                await websocket.send_json({"type": "pong"})
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket)


# Export manager for use in other modules
def get_ws_manager() -> ConnectionManager:
    return manager
