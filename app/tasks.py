from celery import Celery
from app.config import settings
import time

# Инициализация Celery
celery_app = Celery(
    "worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# Оптимизация конфигурации
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

# Фоновая задача
@celery_app.task(name="send_task_notification")
def send_task_notification_task(task_id: int, title: str):
    """Имитация отправки уведомления о создании задачи"""
    print(f"--- НАЧАЛО ФОНОВОЙ ЗАДАЧИ ---")
    print(f"Отправка уведомления: Задача '{title}' (ID: {task_id}) успешно создана!")
    
    # Имитация долгой работы (например, отправка письма)
    time.sleep(5) 
    
    print(f"--- КОНЕЦ ФОНОВОЙ ЗАДАЧИ: Уведомление для задачи {task_id} отправлено ---")
    return {"status": "success", "task_id": task_id}