"""
Telemetry Background Tasks
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from uuid import UUID

from app.celery_app import celery_app
from app.core.database import async_session_maker, timescale_session_maker

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def process_telemetry_batch(
    self,
    device_id: str,
    telemetry_list: List[Dict[str, Any]]
):
    """
    Process a batch of telemetry data asynchronously.
    
    Args:
        device_id: Device UUID string
        telemetry_list: List of telemetry entries with ts and values
    """
    import asyncio
    
    async def _process():
        from app.services.telemetry_service import telemetry_service
        from app.services.device_service import device_service
        from app.rule_engine.engine import rule_engine
        from app.schemas.telemetry import TelemetryRequest
        
        async with async_session_maker() as db:
            async with timescale_session_maker() as ts_db:
                device = await device_service.get_by_id(db, UUID(device_id))
                if not device:
                    logger.warning(f"Device not found: {device_id}")
                    return
                
                for entry in telemetry_list:
                    ts = entry.get("ts", int(datetime.utcnow().timestamp() * 1000))
                    values = entry.get("values", {})
                    
                    # Save telemetry
                    request = TelemetryRequest(values=values, ts=ts)
                    await telemetry_service.save_telemetry(ts_db, device.id, request)
                    
                    # Process through rule engine
                    await rule_engine.process_telemetry(
                        db, device.tenant_id, device.id, values
                    )
                
                logger.info(f"Processed {len(telemetry_list)} telemetry entries for device {device_id}")
    
    try:
        asyncio.run(_process())
    except Exception as e:
        logger.error(f"Error processing telemetry batch: {e}")
        raise self.retry(exc=e, countdown=5)


@celery_app.task
def check_device_inactivity():
    """
    Check for inactive devices and trigger inactivity events.
    Runs periodically via Celery Beat.
    """
    import asyncio
    
    async def _check():
        from app.services.device_service import device_service
        from app.rule_engine.engine import rule_engine
        
        async with async_session_maker() as db:
            # Get devices with inactivity timeout
            inactive_devices = await device_service.get_inactive_devices(
                db, inactivity_timeout_seconds=300  # 5 minutes
            )
            
            for device in inactive_devices:
                logger.info(f"Device {device.id} is inactive")
                
                # Process inactivity event through rule engine
                await rule_engine.process_device_event(
                    db,
                    device.tenant_id,
                    device.id,
                    "inactivity",
                    {"lastActivityTime": device.last_activity_time.isoformat() if device.last_activity_time else None}
                )
    
    try:
        asyncio.run(_check())
    except Exception as e:
        logger.error(f"Error checking device inactivity: {e}")


@celery_app.task
def cleanup_old_telemetry():
    """
    Clean up old telemetry data based on retention policy.
    Runs periodically via Celery Beat.
    """
    import asyncio
    
    async def _cleanup():
        from app.services.telemetry_service import telemetry_service
        
        async with timescale_session_maker() as db:
            # Default retention: 90 days
            retention_days = 90
            cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
            
            deleted_count = await telemetry_service.delete_old_telemetry(
                db, cutoff_date
            )
            
            logger.info(f"Cleaned up {deleted_count} old telemetry entries")
    
    try:
        asyncio.run(_cleanup())
    except Exception as e:
        logger.error(f"Error cleaning up telemetry: {e}")


@celery_app.task
def aggregate_telemetry(
    device_id: str,
    key: str,
    start_ts: int,
    end_ts: int,
    aggregation: str = "AVG"
):
    """
    Aggregate telemetry data for a specific time range.
    
    Args:
        device_id: Device UUID string
        key: Telemetry key
        start_ts: Start timestamp in milliseconds
        end_ts: End timestamp in milliseconds
        aggregation: Aggregation type (AVG, MIN, MAX, SUM, COUNT)
    """
    import asyncio
    
    async def _aggregate():
        from app.services.telemetry_service import telemetry_service
        from app.schemas.telemetry import TelemetryQuery
        
        async with timescale_session_maker() as db:
            query = TelemetryQuery(
                keys=[key],
                start_ts=datetime.utcfromtimestamp(start_ts / 1000),
                end_ts=datetime.utcfromtimestamp(end_ts / 1000),
                agg=aggregation,
                limit=1
            )
            
            result = await telemetry_service.get_timeseries(
                db, UUID(device_id), query
            )
            
            return result
    
    try:
        return asyncio.run(_aggregate())
    except Exception as e:
        logger.error(f"Error aggregating telemetry: {e}")
        return None
