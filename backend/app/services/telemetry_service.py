"""
Telemetry Service
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, func, delete, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.timeseries import TsKvEntry, TsKvLatest, AttributeKvEntry, AttributeScope
from app.schemas.telemetry import TelemetryRequest, TelemetryQuery, AttributeRequest


class TelemetryService:
    """Service for telemetry operations"""
    
    async def save_telemetry(
        self,
        db: AsyncSession,
        entity_id: UUID,
        telemetry: TelemetryRequest
    ) -> List[TsKvEntry]:
        """Save telemetry data"""
        ts = datetime.utcfromtimestamp(telemetry.ts / 1000) if telemetry.ts else datetime.utcnow()
        entries = []
        
        for key, value in telemetry.values.items():
            # Create time series entry
            entry = TsKvEntry.create(entity_id, key, value, ts)
            db.add(entry)
            entries.append(entry)
            
            # Update latest value
            await self._update_latest(db, entity_id, key, value, ts)
        
        await db.flush()
        return entries
    
    async def _update_latest(
        self,
        db: AsyncSession,
        entity_id: UUID,
        key: str,
        value: Any,
        ts: datetime
    ):
        """Update latest telemetry value"""
        # Check if exists
        result = await db.execute(
            select(TsKvLatest).where(
                TsKvLatest.entity_id == entity_id,
                TsKvLatest.key == key
            )
        )
        latest = result.scalar_one_or_none()
        
        if latest:
            # Update if newer
            if ts >= latest.ts:
                latest.ts = ts
                latest.bool_v = None
                latest.str_v = None
                latest.long_v = None
                latest.dbl_v = None
                latest.json_v = None
                
                if isinstance(value, bool):
                    latest.bool_v = value
                elif isinstance(value, int):
                    latest.long_v = value
                elif isinstance(value, float):
                    latest.dbl_v = value
                elif isinstance(value, dict):
                    latest.json_v = value
                else:
                    latest.str_v = str(value)
        else:
            # Create new latest entry
            latest = TsKvLatest(entity_id=entity_id, key=key, ts=ts)
            if isinstance(value, bool):
                latest.bool_v = value
            elif isinstance(value, int):
                latest.long_v = value
            elif isinstance(value, float):
                latest.dbl_v = value
            elif isinstance(value, dict):
                latest.json_v = value
            else:
                latest.str_v = str(value)
            db.add(latest)
    
    async def get_latest_telemetry(
        self,
        db: AsyncSession,
        entity_id: UUID,
        keys: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Get latest telemetry values"""
        query = select(TsKvLatest).where(TsKvLatest.entity_id == entity_id)
        
        if keys:
            query = query.where(TsKvLatest.key.in_(keys))
        
        result = await db.execute(query)
        entries = result.scalars().all()
        
        return {entry.key: {"ts": entry.ts, "value": entry.value} for entry in entries}
    
    async def get_timeseries(
        self,
        db: AsyncSession,
        entity_id: UUID,
        query: TelemetryQuery
    ) -> Dict[str, List[Dict]]:
        """Get time series data"""
        base_query = select(TsKvEntry).where(
            TsKvEntry.entity_id == entity_id,
            TsKvEntry.key.in_(query.keys)
        )
        
        if query.start_ts:
            base_query = base_query.where(TsKvEntry.ts >= query.start_ts)
        
        if query.end_ts:
            base_query = base_query.where(TsKvEntry.ts <= query.end_ts)
        
        # Order
        if query.order_by == "ASC":
            base_query = base_query.order_by(TsKvEntry.ts.asc())
        else:
            base_query = base_query.order_by(TsKvEntry.ts.desc())
        
        # Limit
        base_query = base_query.limit(query.limit)
        
        result = await db.execute(base_query)
        entries = result.scalars().all()
        
        # Group by key
        data = {key: [] for key in query.keys}
        for entry in entries:
            data[entry.key].append({
                "ts": entry.ts,
                "value": entry.value
            })
        
        return data
    
    async def delete_telemetry(
        self,
        db: AsyncSession,
        entity_id: UUID,
        keys: List[str],
        start_ts: Optional[datetime] = None,
        end_ts: Optional[datetime] = None,
        delete_all: bool = False
    ) -> int:
        """Delete telemetry data"""
        filters = [
            TsKvEntry.entity_id == entity_id,
            TsKvEntry.key.in_(keys)
        ]
        
        if not delete_all:
            if start_ts:
                filters.append(TsKvEntry.ts >= start_ts)
            if end_ts:
                filters.append(TsKvEntry.ts <= end_ts)
        
        result = await db.execute(
            delete(TsKvEntry).where(and_(*filters))
        )
        
        if delete_all:
            # Also delete latest entries
            await db.execute(
                delete(TsKvLatest).where(
                    TsKvLatest.entity_id == entity_id,
                    TsKvLatest.key.in_(keys)
                )
            )
        
        await db.flush()
        return result.rowcount
    
    # Attributes
    async def save_attributes(
        self,
        db: AsyncSession,
        entity_id: UUID,
        entity_type: str,
        scope: str,
        attributes: Dict[str, Any]
    ) -> List[AttributeKvEntry]:
        """Save attributes"""
        entries = []
        
        for key, value in attributes.items():
            # Check if exists
            result = await db.execute(
                select(AttributeKvEntry).where(
                    AttributeKvEntry.entity_id == entity_id,
                    AttributeKvEntry.entity_type == entity_type,
                    AttributeKvEntry.attribute_type == scope,
                    AttributeKvEntry.attribute_key == key
                )
            )
            entry = result.scalar_one_or_none()
            
            if entry:
                # Update
                entry.last_update_ts = datetime.utcnow()
                entry.bool_v = None
                entry.str_v = None
                entry.long_v = None
                entry.dbl_v = None
                entry.json_v = None
                
                if isinstance(value, bool):
                    entry.bool_v = value
                elif isinstance(value, int):
                    entry.long_v = value
                elif isinstance(value, float):
                    entry.dbl_v = value
                elif isinstance(value, dict):
                    entry.json_v = value
                else:
                    entry.str_v = str(value)
            else:
                # Create new
                entry = AttributeKvEntry(
                    entity_id=entity_id,
                    entity_type=entity_type,
                    attribute_type=scope,
                    attribute_key=key,
                    last_update_ts=datetime.utcnow()
                )
                if isinstance(value, bool):
                    entry.bool_v = value
                elif isinstance(value, int):
                    entry.long_v = value
                elif isinstance(value, float):
                    entry.dbl_v = value
                elif isinstance(value, dict):
                    entry.json_v = value
                else:
                    entry.str_v = str(value)
                db.add(entry)
            
            entries.append(entry)
        
        await db.flush()
        return entries
    
    async def get_attributes(
        self,
        db: AsyncSession,
        entity_id: UUID,
        entity_type: str,
        scope: Optional[str] = None,
        keys: Optional[List[str]] = None
    ) -> Dict[str, List[Dict]]:
        """Get attributes"""
        query = select(AttributeKvEntry).where(
            AttributeKvEntry.entity_id == entity_id,
            AttributeKvEntry.entity_type == entity_type
        )
        
        if scope:
            query = query.where(AttributeKvEntry.attribute_type == scope)
        
        if keys:
            query = query.where(AttributeKvEntry.attribute_key.in_(keys))
        
        result = await db.execute(query)
        entries = result.scalars().all()
        
        # Group by scope
        data = {}
        for entry in entries:
            if entry.attribute_type not in data:
                data[entry.attribute_type] = []
            data[entry.attribute_type].append({
                "key": entry.attribute_key,
                "value": entry.value,
                "last_update_ts": entry.last_update_ts
            })
        
        return data
    
    async def delete_attributes(
        self,
        db: AsyncSession,
        entity_id: UUID,
        entity_type: str,
        scope: str,
        keys: List[str]
    ) -> int:
        """Delete attributes"""
        result = await db.execute(
            delete(AttributeKvEntry).where(
                AttributeKvEntry.entity_id == entity_id,
                AttributeKvEntry.entity_type == entity_type,
                AttributeKvEntry.attribute_type == scope,
                AttributeKvEntry.attribute_key.in_(keys)
            )
        )
        await db.flush()
        return result.rowcount


# Create singleton instance
telemetry_service = TelemetryService()
