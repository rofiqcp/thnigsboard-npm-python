"""
Seed script to populate the database with initial data.

Usage:
    python scripts/seed_data.py
"""

import asyncio
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import get_password_hash
from app.models import User, Customer, Device, Asset, RuleChain, Dashboard


async def seed_data():
    """Seed the database with initial data."""
    
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Create system admin
        sysadmin = User(
            email="sysadmin@iot.local",
            hashed_password=get_password_hash("admin123"),
            first_name="System",
            last_name="Admin",
            role="SYS_ADMIN",
            is_active=True,
            is_superuser=True,
        )
        session.add(sysadmin)
        
        # Create demo tenant admin
        tenant_admin = User(
            email="admin@demo.local",
            hashed_password=get_password_hash("demo123"),
            first_name="Demo",
            last_name="Admin",
            role="TENANT_ADMIN",
            is_active=True,
        )
        session.add(tenant_admin)
        
        # Create demo customer
        customer = Customer(
            title="Demo Customer",
            email="customer@demo.local",
            phone="+1234567890",
            country="USA",
            city="New York",
            address="123 Demo Street",
        )
        session.add(customer)
        await session.flush()
        
        # Create customer user
        customer_user = User(
            email="user@demo.local",
            hashed_password=get_password_hash("user123"),
            first_name="Demo",
            last_name="User",
            role="CUSTOMER_USER",
            customer_id=customer.id,
            is_active=True,
        )
        session.add(customer_user)
        
        # Create demo devices
        devices = [
            Device(
                name="Temperature Sensor 1",
                type="SENSOR",
                label="Office Temperature",
                device_profile_type="temperature_sensor",
                transport_type="MQTT",
                customer_id=customer.id,
            ),
            Device(
                name="Humidity Sensor 1",
                type="SENSOR",
                label="Office Humidity",
                device_profile_type="humidity_sensor",
                transport_type="MQTT",
                customer_id=customer.id,
            ),
            Device(
                name="Smart Thermostat",
                type="DEVICE",
                label="Main Thermostat",
                device_profile_type="thermostat",
                transport_type="HTTP",
                customer_id=customer.id,
            ),
            Device(
                name="Gateway 1",
                type="GATEWAY",
                label="Edge Gateway",
                device_profile_type="gateway",
                transport_type="MQTT",
                customer_id=customer.id,
            ),
        ]
        for device in devices:
            session.add(device)
        
        # Create demo assets
        assets = [
            Asset(
                name="Office Building",
                type="BUILDING",
                label="Main Office",
                customer_id=customer.id,
            ),
            Asset(
                name="Floor 1",
                type="FLOOR",
                label="First Floor",
                customer_id=customer.id,
            ),
            Asset(
                name="Server Room",
                type="ROOM",
                label="Main Server Room",
                customer_id=customer.id,
            ),
        ]
        for asset in assets:
            session.add(asset)
        
        # Create default rule chain
        rule_chain = RuleChain(
            name="Root Rule Chain",
            type="CORE",
            is_root=True,
            first_rule_node_id=None,
            configuration={
                "description": "Default root rule chain for processing device messages"
            },
        )
        session.add(rule_chain)
        
        # Create demo dashboard
        dashboard = Dashboard(
            title="Demo Dashboard",
            configuration={
                "widgets": [
                    {
                        "id": "widget1",
                        "type": "timeseries",
                        "title": "Temperature",
                        "config": {"keys": ["temperature"]}
                    },
                    {
                        "id": "widget2",
                        "type": "gauge",
                        "title": "Humidity",
                        "config": {"min": 0, "max": 100, "unit": "%"}
                    },
                ]
            },
            customer_id=customer.id,
        )
        session.add(dashboard)
        
        await session.commit()
        
        print("✅ Database seeded successfully!")
        print("\nDefault accounts:")
        print("  System Admin: sysadmin@iot.local / admin123")
        print("  Tenant Admin: admin@demo.local / demo123")
        print("  Customer User: user@demo.local / user123")


if __name__ == "__main__":
    asyncio.run(seed_data())
