"""
Alarm Service
"""

from typing import List, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alarm import Alarm, AlarmSeverity, AlarmStatus
from app.schemas.alarm import AlarmCreate, AlarmUpdate, AlarmQuery
from app.services.base_service import BaseService


class AlarmService(BaseService[Alarm]):
    """Service for alarm operations"""
    
    def __init__(self):
        super().__init__(Alarm)
    
    async def create_alarm(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        alarm_in: AlarmCreate,
        customer_id: Optional[UUID] = None
    ) -> Alarm:
        """Create new alarm"""
        alarm = Alarm(
            tenant_id=tenant_id,
            customer_id=customer_id,
            **alarm_in.model_dump()
        )
        db.add(alarm)
        await db.flush()
        await db.refresh(alarm)
        return alarm
    
    async def update_alarm(
        self,
        db: AsyncSession,
        alarm_id: UUID,
        alarm_in: AlarmUpdate
    ) -> Optional[Alarm]:
        """Update alarm"""
        alarm = await self.get_by_id(db, alarm_id)
        if alarm:
            update_data = alarm_in.model_dump(exclude_unset=True)
            for key, value in update_data.items():
                setattr(alarm, key, value)
            await db.flush()
            await db.refresh(alarm)
        return alarm
    
    async def acknowledge_alarm(
        self,
        db: AsyncSession,
        alarm_id: UUID,
        user_id: Optional[UUID] = None
    ) -> Optional[Alarm]:
        """Acknowledge alarm"""
        alarm = await self.get_by_id(db, alarm_id)
        if alarm:
            alarm.acknowledge(user_id)
            await db.flush()
            await db.refresh(alarm)
        return alarm
    
    async def clear_alarm(
        self,
        db: AsyncSession,
        alarm_id: UUID
    ) -> Optional[Alarm]:
        """Clear alarm"""
        alarm = await self.get_by_id(db, alarm_id)
        if alarm:
            alarm.clear()
            await db.flush()
            await db.refresh(alarm)
        return alarm
    
    async def get_alarms_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        query: AlarmQuery
    ) -> tuple[List[Alarm], int]:
        """Get paginated list of alarms by tenant with filters"""
        base_query = select(Alarm).where(Alarm.tenant_id == tenant_id)
        count_query = select(func.count()).select_from(Alarm).where(Alarm.tenant_id == tenant_id)
        
        # Apply filters
        filters = []
        
        if query.status_list:
            filters.append(Alarm.status.in_(query.status_list))
        
        if query.severity_list:
            filters.append(Alarm.severity.in_(query.severity_list))
        
        if query.type_list:
            filters.append(Alarm.type.in_(query.type_list))
        
        if query.start_time:
            filters.append(Alarm.start_ts >= query.start_time)
        
        if query.end_time:
            filters.append(Alarm.start_ts <= query.end_time)
        
        if query.text_search:
            filters.append(Alarm.type.ilike(f"%{query.text_search}%"))
        
        if filters:
            base_query = base_query.where(and_(*filters))
            count_query = count_query.where(and_(*filters))
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        base_query = base_query.order_by(Alarm.start_ts.desc())
        base_query = base_query.offset(query.page * query.page_size).limit(query.page_size)
        result = await db.execute(base_query)
        alarms = list(result.scalars().all())
        
        return alarms, total
    
    async def get_alarms_by_originator(
        self,
        db: AsyncSession,
        originator_id: UUID,
        originator_type: str,
        page: int = 0,
        page_size: int = 20,
        status_list: Optional[List[AlarmStatus]] = None
    ) -> tuple[List[Alarm], int]:
        """Get alarms by originator entity"""
        query = select(Alarm).where(
            Alarm.originator_id == originator_id,
            Alarm.originator_type == originator_type
        )
        count_query = select(func.count()).select_from(Alarm).where(
            Alarm.originator_id == originator_id,
            Alarm.originator_type == originator_type
        )
        
        if status_list:
            query = query.where(Alarm.status.in_(status_list))
            count_query = count_query.where(Alarm.status.in_(status_list))
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Get page data
        query = query.order_by(Alarm.start_ts.desc())
        query = query.offset(page * page_size).limit(page_size)
        result = await db.execute(query)
        alarms = list(result.scalars().all())
        
        return alarms, total
    
    async def get_active_alarms_count(
        self,
        db: AsyncSession,
        tenant_id: UUID
    ) -> dict:
        """Get count of active alarms by severity"""
        result = await db.execute(
            select(Alarm.severity, func.count())
            .where(
                Alarm.tenant_id == tenant_id,
                Alarm.status.in_([AlarmStatus.ACTIVE_UNACK, AlarmStatus.ACTIVE_ACK])
            )
            .group_by(Alarm.severity)
        )
        
        counts = {severity.value: 0 for severity in AlarmSeverity}
        for row in result:
            counts[row[0].value] = row[1]
        
        return counts
    
    async def find_existing_alarm(
        self,
        db: AsyncSession,
        originator_id: UUID,
        originator_type: str,
        alarm_type: str
    ) -> Optional[Alarm]:
        """Find existing active alarm of same type for originator"""
        result = await db.execute(
            select(Alarm).where(
                Alarm.originator_id == originator_id,
                Alarm.originator_type == originator_type,
                Alarm.type == alarm_type,
                Alarm.status.in_([AlarmStatus.ACTIVE_UNACK, AlarmStatus.ACTIVE_ACK])
            )
        )
        return result.scalar_one_or_none()


# Create singleton instance
alarm_service = AlarmService()
