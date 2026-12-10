from app.repositories.task_repository import (
    TaskRepository
)

from app.services.task_service import TaskService
from app.schemas.task import TaskCreate, TaskUpdate

repository = TaskRepository()

task_service = TaskService(repository)

created_task = task_service.create_task(
    TaskCreate(title="Learn Service")
)

task_id = created_task["id"]

print(created_task)

updated_task = task_service.update_task(
    task_id,
    TaskUpdate(priority=5)
)

print(updated_task)

task_service.update_task_status(
    task_id,
    "running"
)

print(task_service.get_stats())