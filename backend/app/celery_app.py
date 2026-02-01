"""
Celery Application Configuration
"""

from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "iot_platform",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.telemetry_tasks",
        "app.tasks.alarm_tasks",
        "app.tasks.notification_tasks",
        "app.tasks.rule_engine_tasks"
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=240,  # 4 minutes
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    # Beat schedule for periodic tasks
    beat_schedule={
        "check-device-inactivity": {
            "task": "app.tasks.telemetry_tasks.check_device_inactivity",
            "schedule": 60.0,  # Every minute
        },
        "cleanup-old-telemetry": {
            "task": "app.tasks.telemetry_tasks.cleanup_old_telemetry",
            "schedule": 3600.0,  # Every hour
        },
        "process-pending-alarms": {
            "task": "app.tasks.alarm_tasks.process_pending_alarms",
            "schedule": 30.0,  # Every 30 seconds
        }
    }
)
