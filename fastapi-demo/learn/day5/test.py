from uuid import uuid4

from app.core.exceptions import TaskNotFoundError
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


repository = TaskRepository()
task_service = TaskService(repository)

try:
    task_service.get_task(uuid4())

except TaskNotFoundError as exc:
    print("捕获到业务异常")
    print(str(exc))

print("程序继续执行")