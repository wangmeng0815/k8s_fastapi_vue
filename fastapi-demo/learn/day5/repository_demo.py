from uuid import uuid4

from app.repositories.task_repository import TaskRepository


repository_a = TaskRepository()
repository_b = TaskRepository()

task_id = uuid4()

repository_a.save({
    "id": task_id,
    "title": "Learn Python"
})

assert len(repository_a.find_all()) == 1
assert len(repository_b.find_all()) == 0

assert repository_a is not repository_b

print("Repository isolation passed")