"""
API v1 Router
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    tenants,
    users,
    customers,
    devices,
    assets,
    alarms,
    telemetry,
    relations,
    dashboards,
    rule_chains,
    websocket
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(tenants.router, prefix="/tenants", tags=["Tenants"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(customers.router, prefix="/customers", tags=["Customers"])
api_router.include_router(devices.router, prefix="/devices", tags=["Devices"])
api_router.include_router(assets.router, prefix="/assets", tags=["Assets"])
api_router.include_router(alarms.router, prefix="/alarms", tags=["Alarms"])
api_router.include_router(telemetry.router, prefix="/plugins/telemetry", tags=["Telemetry"])
api_router.include_router(relations.router, prefix="/relations", tags=["Relations"])
api_router.include_router(dashboards.router, prefix="/dashboards", tags=["Dashboards"])
api_router.include_router(rule_chains.router, prefix="/ruleChains", tags=["Rule Chains"])
api_router.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])
