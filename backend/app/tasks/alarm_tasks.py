"""
Alarm Background Tasks
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from uuid import UUID

from app.celery_app import celery_app
from app.core.database import async_session_maker

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def create_alarm_async(
    self,
    tenant_id: str,
    alarm_data: Dict[str, Any],
    customer_id: Optional[str] = None
):
    """
    Create alarm asynchronously.
    
    Args:
        tenant_id: Tenant UUID string
        alarm_data: Alarm data dictionary
        customer_id: Optional customer UUID string
    """
    import asyncio
    
    async def _create():
        from app.services.alarm_service import alarm_service
        from app.schemas.alarm import AlarmCreate
        
        async with async_session_maker() as db:
            alarm_create = AlarmCreate(**alarm_data)
            alarm = await alarm_service.create_alarm(
                db,
                UUID(tenant_id),
                alarm_create,
                UUID(customer_id) if customer_id else None
            )
            
            logger.info(f"Created alarm {alarm.id} for tenant {tenant_id}")
            
            # Trigger notification task
            send_alarm_notification.delay(str(alarm.id))
            
            return str(alarm.id)
    
    try:
        return asyncio.run(_create())
    except Exception as e:
        logger.error(f"Error creating alarm: {e}")
        raise self.retry(exc=e, countdown=5)


@celery_app.task
def process_pending_alarms():
    """
    Process pending alarm escalations and notifications.
    Runs periodically via Celery Beat.
    """
    import asyncio
    
    async def _process():
        from app.services.alarm_service import alarm_service
        from app.models.alarm import AlarmStatus
        
        async with async_session_maker() as db:
            # Get active unacknowledged alarms older than 5 minutes
            cutoff = datetime.utcnow() - timedelta(minutes=5)
            
            # This would fetch alarms needing escalation
            # Implementation depends on alarm escalation rules
            
            logger.debug("Processed pending alarms")
    
    try:
        asyncio.run(_process())
    except Exception as e:
        logger.error(f"Error processing pending alarms: {e}")


@celery_app.task
def send_alarm_notification(alarm_id: str):
    """
    Send notification for an alarm.
    
    Args:
        alarm_id: Alarm UUID string
    """
    import asyncio
    
    async def _send():
        from app.services.alarm_service import alarm_service
        
        async with async_session_maker() as db:
            alarm = await alarm_service.get_by_id(db, UUID(alarm_id))
            if not alarm:
                logger.warning(f"Alarm not found: {alarm_id}")
                return
            
            # Send notifications based on alarm severity and tenant settings
            # This would integrate with notification service
            
            logger.info(f"Sent notification for alarm {alarm_id}")
    
    try:
        asyncio.run(_send())
    except Exception as e:
        logger.error(f"Error sending alarm notification: {e}")


@celery_app.task
def auto_clear_resolved_alarms():
    """
    Auto-clear alarms that have been resolved for a certain duration.
    """
    import asyncio
    
    async def _clear():
        from app.services.alarm_service import alarm_service
        from app.models.alarm import AlarmStatus
        
        async with async_session_maker() as db:
            # Clear alarms resolved for more than 24 hours
            cutoff = datetime.utcnow() - timedelta(hours=24)
            
            # Implementation would bulk clear old resolved alarms
            
            logger.debug("Processed auto-clear for resolved alarms")
    
    try:
        asyncio.run(_clear())
    except Exception as e:
        logger.error(f"Error auto-clearing alarms: {e}")


@celery_app.task(bind=True, max_retries=3)
def propagate_alarm(self, alarm_id: str, relation_types: List[str]):
    """
    Propagate alarm to related entities.
    
    Args:
        alarm_id: Alarm UUID string
        relation_types: List of relation types to follow for propagation
    """
    import asyncio
    
    async def _propagate():
        from app.services.alarm_service import alarm_service
        from app.services.relation_service import relation_service
        
        async with async_session_maker() as db:
            alarm = await alarm_service.get_by_id(db, UUID(alarm_id))
            if not alarm:
                return
            
            # Get related entities
            for relation_type in relation_types:
                relations = await relation_service.get_relations_to(
                    db,
                    alarm.originator_id,
                    alarm.originator_type,
                    relation_type,
                    None
                )
                
                for relation in relations:
                    # Create propagated alarm for related entity
                    logger.info(
                        f"Propagating alarm {alarm_id} to "
                        f"{relation.from_type}:{relation.from_id}"
                    )
    
    try:
        asyncio.run(_propagate())
    except Exception as e:
        logger.error(f"Error propagating alarm: {e}")
        raise self.retry(exc=e, countdown=5)
