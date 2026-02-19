"""Configuracao do Celery para tarefas assincronas."""

from celery import Celery
from celery.schedules import crontab

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "adspilot",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="America/Sao_Paulo",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

# Tarefas agendadas (Celery Beat)
celery_app.conf.beat_schedule = {
    "sync-all-metrics-every-6h": {
        "task": "app.workers.sync_metrics.sync_all_metrics_task",
        "schedule": crontab(minute=0, hour="*/6"),
    },
}

# Auto-discover tasks nos modulos de workers
celery_app.autodiscover_tasks(["app.workers"])
