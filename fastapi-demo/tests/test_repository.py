
from uuid import uuid4

from app.repositories.task_repository import TaskRepository

# pytest 看到测试函数的参数名，就会去 conftest.py 里找同名 fixture。

def test_save_and_find_task(repository):
    task_id = uuid4()

    task = {
        "id": task_id,
        "title": "Learn pytest"
    }

    repository.save(task)

    found_task = repository.find_by_id(task_id)

    assert found_task == task


def test_find_missing_task(repository):
    found_task = repository.find_by_id(uuid4())

    assert found_task is None


def test_delete_task(repository):
    task_id = uuid4()

    repository.save({
        "id": task_id,
        "title": "Learn Repository"
    })

    deleted = repository.delete(task_id)

    assert deleted is True
    assert repository.find_by_id(task_id) is None


def test_repository_instance_isolation():
    repository_a = TaskRepository()
    repository_b = TaskRepository()

    repository_a.save({
        "id": uuid4(),
        "title": "Learn isolation"
    })

    assert len(repository_a.find_all()) == 1
    assert len(repository_b.find_all()) == 0