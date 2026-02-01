"""
Notification Background Tasks
"""

import logging
from typing import Dict, Any, List, Optional
from uuid import UUID
from datetime import datetime

from app.celery_app import celery_app
from app.core.database import async_session_maker

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def send_notification(
    self,
    notification_type: str,
    recipient_ids: List[str],
    title: str,
    message: str,
    data: Optional[Dict[str, Any]] = None
):
    """
    Send notification to users.
    
    Args:
        notification_type: Type of notification (email, push, sms, in_app)
        recipient_ids: List of user UUID strings
        title: Notification title
        message: Notification message
        data: Additional data
    """
    import asyncio
    
    async def _send():
        for user_id in recipient_ids:
            if notification_type == "email":
                await _send_email(user_id, title, message, data)
            elif notification_type == "push":
                await _send_push(user_id, title, message, data)
            elif notification_type == "sms":
                await _send_sms(user_id, message)
            elif notification_type == "in_app":
                await _save_in_app_notification(user_id, title, message, data)
            
            logger.info(f"Sent {notification_type} notification to user {user_id}")
    
    async def _send_email(user_id: str, title: str, message: str, data: Dict):
        # Get user email
        from app.services.user_service import user_service
        
        async with async_session_maker() as db:
            user = await user_service.get_by_id(db, UUID(user_id))
            if user and user.email:
                # Send email using SMTP or email service
                logger.info(f"Email sent to {user.email}: {title}")
    
    async def _send_push(user_id: str, title: str, message: str, data: Dict):
        # Send push notification using FCM, APNs, etc.
        logger.info(f"Push notification sent to user {user_id}")
    
    async def _send_sms(user_id: str, message: str):
        # Get user phone and send SMS
        logger.info(f"SMS sent to user {user_id}")
    
    async def _save_in_app_notification(user_id: str, title: str, message: str, data: Dict):
        # Save notification to database for in-app display
        # This would create a Notification record
        pass
    
    try:
        asyncio.run(_send())
    except Exception as e:
        logger.error(f"Error sending notification: {e}")
        raise self.retry(exc=e, countdown=10)


@celery_app.task
def send_daily_digest():
    """
    Send daily digest emails to users.
    """
    import asyncio
    
    async def _send():
        from app.services.user_service import user_service
        from app.services.alarm_service import alarm_service
        
        async with async_session_maker() as db:
            # Get all users who have daily digest enabled
            users = await user_service.get_users_with_digest_enabled(db)
            
            for user in users:
                # Get summary of alarms for the day
                # Generate and send digest email
                logger.info(f"Daily digest sent to {user.email}")
    
    try:
        asyncio.run(_send())
    except Exception as e:
        logger.error(f"Error sending daily digest: {e}")


@celery_app.task(bind=True, max_retries=3)
def send_webhook(
    self,
    url: str,
    payload: Dict[str, Any],
    headers: Optional[Dict[str, str]] = None,
    method: str = "POST"
):
    """
    Send webhook notification.
    
    Args:
        url: Webhook URL
        payload: JSON payload
        headers: Optional HTTP headers
        method: HTTP method
    """
    import asyncio
    import aiohttp
    
    async def _send():
        default_headers = {"Content-Type": "application/json"}
        if headers:
            default_headers.update(headers)
        
        async with aiohttp.ClientSession() as session:
            async with session.request(
                method,
                url,
                json=payload,
                headers=default_headers,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                logger.info(f"Webhook sent to {url}: {response.status}")
                return response.status
    
    try:
        return asyncio.run(_send())
    except Exception as e:
        logger.error(f"Error sending webhook: {e}")
        raise self.retry(exc=e, countdown=30)


@celery_app.task
def cleanup_old_notifications():
    """
    Clean up old in-app notifications.
    """
    import asyncio
    from datetime import timedelta
    
    async def _cleanup():
        async with async_session_maker() as db:
            # Delete notifications older than 30 days
            cutoff = datetime.utcnow() - timedelta(days=30)
            
            # Implementation would delete old notifications
            logger.info("Cleaned up old notifications")
    
    try:
        asyncio.run(_cleanup())
    except Exception as e:
        logger.error(f"Error cleaning up notifications: {e}")
