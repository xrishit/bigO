from celery import Celery
import os

celery_app = Celery(
    "worker",
    broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"),
    backend=os.getenv("CELERY_BACKEND_URL", "redis://localhost:6379/0")
)

celery_app.conf.task_routes = {
    "worker.tasks.analyze_code_task": "main-queue"
}
