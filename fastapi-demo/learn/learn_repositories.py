from uuid import uuid4

from app.repositories.task_repository import (
    TaskRepository
)


repository = TaskRepository()

task_id = uuid4()

repository.save({
    "id": task_id,
    "title": "Learn Repository"
})

print(repository.find_by_id(task_id))
print(repository.find_all())

print(repository.delete(task_id))
print(repository.find_by_id(task_id))